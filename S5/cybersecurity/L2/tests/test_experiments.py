from pathlib import Path

from lab3.config import LabConfig
from lab3.core.stats import entropy, distinct_blocks
from lab3.experiments.entropy_lab import run_entropy_lab
from lab3.experiments.errors_lab import run_errors_lab
from lab3.experiments.identify_lab import analyze_hex, run_identification
from lab3.experiments.modes_lab import run_modes_lab
from lab3.experiments.parallel_lab import run_parallel_lab


def test_entropy_and_blocks():
    assert entropy(b"A" * 100) == 0.0
    assert entropy(b"AB" * 100) == 1.0
    assert distinct_blocks(b"ABABCD", 2) == (2, 3)


def test_repeatable_inputs_and_ecb_repetitions():
    config = LabConfig(seed=42, key_trials=2, reference_trials=2)
    a = run_entropy_lab(config)
    b = run_entropy_lab(config)
    assert a["rows"] == b["rows"]
    first = a["rows"][0]
    assert first["plain_kind"] == "jednorodny"
    assert first["h_ecb"] < first["h_cbc"]
    assert a["bit_change"]["bits_changed_percent"] > 35


def test_modes_periodic():
    out = run_modes_lab(LabConfig())
    ecb = next(r for r in out["rows"] if r["text_kind"] == "abcd" and r["mode"] == "ECB")
    cbc = next(r for r in out["rows"] if r["text_kind"] == "abcd" and r["mode"] == "CBC")
    assert ecb["distinct"] < cbc["distinct"]
    assert {r["mode"] for r in out["varied_rows"]} == {"ECB", "CBC", "CFB", "OFB"}


def test_errors_flip_and_byte_misalignment():
    result = run_errors_lab(LabConfig())
    flip = {r["mode"]: r for r in result["rows"] if r["kind"] == "bit"}
    assert flip["OFB"]["changed_bytes"] == 1
    assert flip["ECB"]["changed_bytes"] <= 16
    assert flip["CBC"]["changed_bytes"] > 16
    bad = [r for r in result["rows"] if r["kind"] == "insert_byte"]
    assert {r["mode"] for r in bad if r["status"] == "ODRZUCONE"} == {"ECB", "CBC"}


def test_identification_preserves_invalid_hex():
    path = Path(__file__).parents[1] / "examples" / "kryptogramy.txt"
    results = run_identification(path)
    assert results["a"]["candidates"][1]["period"] == 1
    assert results["b"]["candidates"][1]["period"] == 2
    assert "error" in results["c"]
    assert "error" in analyze_hex("abc")


def test_cbc_parallel_decrypt():
    assert run_parallel_lab(LabConfig())["cbc_decryption_matches"]


def test_histogram_groups_cover_required_inputs_and_modes():
    """Raport porównuje ten sam TJ z odpowiednimi szyfrogramami."""
    from lab3.config import LabConfig
    from lab3.experiments.entropy_lab import run_entropy_lab
    from lab3.experiments.modes_lab import run_modes_lab

    config = LabConfig(key_trials=2, reference_trials=2)
    ent = run_entropy_lab(config)
    assert set(ent["histogram_groups"]) == {"jednorodny", "sredni", "zroznicowany"}
    for chunks in ent["histogram_groups"].values():
        assert len(chunks) == 5
        assert set(chunks) == {
            "Tekst jawny (TJ)", "AES-128 ECB", "AES-128 CBC",
            "DES-56 ECB", "DES-56 CBC",
        }
    modes = run_modes_lab(config)
    assert set(modes["histogram_groups"]) == {"okresowy", "zroznicowany"}
    for chunks in modes["histogram_groups"].values():
        assert len(chunks) == 5
        for mode in ("ECB", "CBC", "OFB", "CFB"):
            assert f"TT: AES-{mode}" in chunks


def test_key_profiles_hold_same_iv_and_plaintext():
    from lab3.core.crypto import CipherSpec, encrypt
    from lab3.core.data import test_inputs

    cfg = LabConfig(key_trials=2, reference_trials=2)
    ent = run_entropy_lab(cfg)
    profiles = ent["key_profiles"]
    assert {entry["kind"] for entry in profiles} == {
        "zerowy", "okresowy", "losowy", "jeden_bit"
    }
    assert len(ent["key_profile_histograms"]) == 2
    assert next(x for x in profiles if x["kind"] == "zerowy")["bits_vs_zero_percent"] == 0
    one_bit = next(x for x in profiles if x["kind"] == "jeden_bit")
    assert bytes.fromhex(one_bit["key_hex"]) == b"\x01" + bytes(15)

    source = test_inputs(cfg.text_length, cfg.seed)["zroznicowany"]
    shared_iv = bytes.fromhex(ent["key_profile_iv"])
    for entry in profiles:
        cipher = encrypt(source, CipherSpec("AES", bytes.fromhex(entry["key_hex"]), shared_iv), "CBC")
        assert abs(entropy(cipher) - entry["h_cipher"]) < 1e-12


def test_block_map_uses_actual_ciphertext():
    mod = run_modes_lab(LabConfig())
    blocks = mod["block_visual_data"]
    assert set(blocks) == {"ECB", "CBC", "CFB", "OFB"}
    assert all(len(values) == 12 for values in blocks.values())
    assert len(set(blocks["ECB"])) == 1
    assert len(set(blocks["CBC"])) == 12
    assert mod["plain_preview"] == [b"abcd".hex() * 4] * 3


def test_error_masks_are_byte_accurate_and_mode_specific():
    results = run_errors_lab(LabConfig())
    masks = results["damage_masks"]
    assert all(len(mask) == results["plain_len"] for mask in masks.values())
    assert sum(masks["OFB"]) == 1
    assert sum(masks["CBC"][4*16:5*16]) == 1
    assert sum(masks["CFB"][3*16:4*16]) == 1
    assert sum(masks["CFB"][4*16:5*16]) > 1
    for mode, ex in results["examples"].items():
        assert ex["byte_mask_excerpt"] == masks[mode][3*16:5*16]
        assert ex["changed_bytes"] == sum(masks[mode])


def test_report_generates_eight_real_figures(tmp_path):
    from lab3.report.markdown import create_report
    cfg = LabConfig(key_trials=2, reference_trials=2)
    path = create_report(
        tmp_path, cfg, run_entropy_lab(cfg), run_modes_lab(cfg),
        run_errors_lab(cfg),
        run_identification(Path(__file__).parents[1] / "examples" / "kryptogramy.txt"),
        run_parallel_lab(cfg),
    )
    content = path.read_text(encoding="utf-8")
    for name in (
        "histogramy_1_1_jednorodny", "histogramy_1_1_sredni",
        "histogramy_1_1_zroznicowany", "histogramy_1_2_klucze",
        "histogramy_2_3_okresowy", "histogramy_2_3_zroznicowany",
        "bloki_2_4", "bledy_2_8_bajty",
    ):
        image = tmp_path / "figury" / f"{name}.png"
        assert image.is_file() and image.stat().st_size > 4000
        assert f"figury/{name}.png" in content
    assert content.count("**Obserwacja dla tego TJ:**") == 3
    assert "**Osobny test wartości klucza AES-128:**" in content
    assert "PRZED:" in content and "PO:" in content
