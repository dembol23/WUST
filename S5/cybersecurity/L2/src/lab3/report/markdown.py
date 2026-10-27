"""Szablon raportu: tylko wyniki istotne dla poleceń z laboratorium."""
from __future__ import annotations

from datetime import date
from pathlib import Path

from lab3.config import LabConfig
from lab3.experiments.entropy_lab import classical_example
from lab3.report.plots import byte_histograms, block_repetition_map, error_byte_map


def _table(columns: list[str], rows: list[list[object]]) -> str:
    """Proste tabelki Markdown (wartości liczbowe przeliczone wcześniej)."""
    def cell(x):
        return str(x).replace("|", "\\|").replace("\n", " ")
    return "\n".join([
        "| " + " | ".join(columns) + " |",
        "| " + " | ".join("---" for _ in columns) + " |",
        *("| " + " | ".join(cell(v) for v in row) + " |" for row in rows),
    ])


def _f(n: float, decimals: int = 3) -> str:
    return f"{(0.0 if n == 0.0 else n):.{decimals}f}"


def _error_summary(data: dict) -> list[list[object]]:
    # Minimalna główna tabela: reprezentatywne działania dla 4 obowiązkowych trybów.
    primary = {"bit", "insert_byte", "delete_byte", "insert_block", "delete_block"}
    rows = []
    for item in data["rows"]:
        if item["kind"] not in primary:
            continue
        rows.append([
            item["mode"], item["description"], item["status"],
            item["damaged"] if item["status"] == "ODSZYFROWANO" else "nie dotyczy",
            item["details"],
        ])
    return rows


def _input_finding(rows: list[dict], kind: str) -> str:
    """Wniosek na podstawie pomiarów danego rodzaju TJ; bez wartości na sztywno."""
    aes = next(row for row in rows if row["algorithm"] == "AES" and row["plain_kind"] == kind)
    des = next(row for row in rows if row["algorithm"] == "DES" and row["plain_kind"] == kind)
    return (
        f"**Obserwacja dla tego TJ:** H(TJ) = {_f(aes['h_plain'])} bit/bajt. "
        f"Dla AES: H(ECB) = {_f(aes['h_ecb'])}, H(CBC) = {_f(aes['h_cbc'])}, "
        f"różne bloki ECB: {aes['ecb_blocks']}. "
        f"Dla DES: H(ECB) = {_f(des['h_ecb'])}, H(CBC) = {_f(des['h_cbc'])}, "
        f"różne bloki ECB: {des['ecb_blocks']}. "
        "Powtarzalność bloków jest odrębną informacją od rozkładu pojedynczych bajtów."
    )


def _damage_excerpt(ex: dict) -> str:
    """Dwie linie bajtów i znaczniki zmian; obejmują bloki 4 i 5."""
    before = ex["before_hex"].split()
    after = ex["after_hex"].split()
    mask = ex["byte_mask_excerpt"]
    if len(before) != len(after) or len(mask) != len(before):
        raise ValueError("Niezgodna długość próbek do prezentacji uszkodzeń")
    return "\n".join([
        "PRZED: " + " ".join(before),
        "PO:    " + " ".join(after),
        "        " + " ".join("^^" if x else "  " for x in mask),
    ])


def create_report(outdir: Path, config: LabConfig, ent: dict, modes: dict,
                  errors: dict, ids: dict, parallel: dict) -> Path:
    assets = outdir / "figury"
    assets.mkdir(parents=True, exist_ok=True)
    figure_names = {
        "jednorodny": "histogramy_1_1_jednorodny.png",
        "sredni": "histogramy_1_1_sredni.png",
        "zroznicowany": "histogramy_1_1_zroznicowany.png",
    }
    figure_titles = {
        "jednorodny": "1.1: tekst jednorodny — TJ / AES / DES",
        "sredni": "1.1: tekst średnio zróżnicowany — TJ / AES / DES",
        "zroznicowany": "1.1: tekst zróżnicowany — TJ / AES / DES",
    }
    for label, chunks in ent["histogram_groups"].items():
        byte_histograms(chunks, assets / figure_names[label], heading=figure_titles[label])
    byte_histograms(modes["histogram_groups"]["okresowy"],
                    assets / "histogramy_2_3_okresowy.png",
                    heading="2.3: tekst okresowy abcd — TJ i cztery tryby")
    byte_histograms(modes["histogram_groups"]["zroznicowany"],
                    assets / "histogramy_2_3_zroznicowany.png",
                    heading="2.3: tekst zróżnicowany — TJ i cztery tryby")

    byte_histograms(ent["key_profile_histograms"],
                    assets / "histogramy_1_2_klucze.png",
                    heading="1.2: AES-CBC — cztery rodzaje klucza, ten sam tekst i IV")
    block_repetition_map(modes["block_visual_data"], assets / "bloki_2_4.png")
    error_byte_map(errors["damage_masks"], assets / "bledy_2_8_bajty.png",
                   block_bytes=errors["block_size"])

    e = ent["rows"]
    ref = ent["random_reference"]
    k = ent["bit_change"]
    classical = classical_example()
    names = {"jednorodny": "jednorodny", "sredni": "średnio zróżnicowany", "zroznicowany": "zróżnicowany"}
    lines = [
        "# Laboratorium nr 3 — blokowe algorytmy szyfrowania",
        "",
        f"> Raport wygenerowany: {date.today().isoformat()}. Dane są wynikiem **nowego uruchomienia kodu**, a nie kopią wartości z poprzedniego sprawozdania.",
        "",
        "## Metodyka",
        "",
        "Badano wpływ struktury tekstu jawnego, algorytmu, klucza i trybu pracy na kryptogram, "
        "a następnie propagację uszkodzeń oraz możliwość równoległego przetwarzania.",
        f"Wykorzystano trzy teksty po {config.text_length} B (jednorodny, średnio zróżnicowany i zróżnicowany), "
        f"dane okresowe po {config.periodic_length} B oraz deterministyczne ziarno **{config.seed}**.",
        "Szyfry: AES-128/AES-192/AES-256 (blok 128 bitów) i DES (blok 64 bity, 56 bitów klucza efektywnego). "
        "DES realizuje równoważny wariant 3DES-EDE z trzema takimi samymi podkluczami. "
        "Biblioteka: `cryptography`. W ECB i CBC zastosowano PKCS#7 w testach statystycznych; "
        "w testach błędów użyto pełnych bloków **bez dopełnienia**. "
        "CFB ma segment równy pełnemu blokowi (CFB-128). IV ma długość bloku i w eksperymentach "
        "służy do odtwarzania wyników; nie jest tajny.",
        "",
        "**Przykłady TJ:** " + ", ".join(
            f"{names[label]}: `{data[:55].decode('ascii', errors='replace')}…`"
            for label, data in ent["inputs"].items()
        ) + ".",
        "",
        "**Metryki:** empiryczna entropia Shannona bajtów `H = -Σ p(x) log₂ p(x)` [bit/bajt], "
        "oraz liczba różnych pełnych bloków.",
        "Eksperymenty są dydaktyczne. Generator `random.Random` **nie nadaje się** do tworzenia prawdziwych kluczy. "
        "Wszystkie omawiane tryby bez osobnego MAC nie zapewniają integralności ani uwierzytelnienia.",
        "",
        "### Odtwarzalność eksperymentów",
        "",
        f"Uruchomienie: `lab3 --seed {config.seed} --text-length {config.text_length} "
        f"--periodic-length {config.periodic_length} --key-trials {config.key_trials} "
        f"--reference-trials {config.reference_trials} --output raport`. "
        "Skrypt zapisuje dane do `wyniki.json` i rysunki do folderu `figury/`. "
        "Wartości kluczy i IV w eksperymentach są odtwarzalne przy tym samym ziarnie.",
        "",
        "## 1. Algorytmy blokowe",
        "",
        "### 1.1 Entropia tekstu jawnego i tajnego",
        "",
        "**Zasada DES (część demonstracyjna):** DES działa na blokach 64-bitowych, "
        "wykonuje 16 rund sieci Feistela, w których prawa i lewa połowa bloku "
        "są łączone z podkluczami pochodzącymi z 56-bitowego klucza efektywnego. "
        "Odszyfrowanie przeprowadza te same rundy w odwrotnej kolejności podkluczy.",
        "",
        _table(["Algorytm", "TJ", "H(TJ)", "H(ECB)", "H(CBC)", "Unikalne bloki ECB"], [
            [r["algorithm"], names[r["plain_kind"]], _f(r["h_plain"]), _f(r["h_ecb"]),
             _f(r["h_cbc"]), r["ecb_blocks"]] for r in e
        ]),
        "",
        f"Punkt odniesienia: losowe bajty o długości {ref['length']} B "
        f"(`n={ref['n']}`): H = **{_f(ref['mean'])} ± {_f(ref['std'])}** bit/bajt.",
        "Dla skończonego tekstu entropia próbki losowej jest zwykle niższa od 8 bit/bajt.",
        "",
        "**Histogramy 1.1:** poniżej pokazano osobno każdy rodzaj TJ, "
        "a obok jego szyfrogramy z AES i DES w trybach ECB oraz CBC. "
        "W każdym panelu podano entropię empiryczną i liczbę bajtów; "
        "skale liczności (oś Y) są niezależne.",
        "",
        "**Tekst jednorodny:**",
        "",
        "![Histogramy: jednorodny TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_jednorodny.png)",
        "",
        _input_finding(e, "jednorodny"),
        "",
        "**Tekst średnio zróżnicowany:**",
        "",
        "![Histogramy: średnio zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_sredni.png)",
        "",
        _input_finding(e, "sredni"),
        "",
        "**Tekst zróżnicowany:**",
        "",
        "![Histogramy: zróżnicowany TJ oraz AES/DES ECB/CBC](figury/histogramy_1_1_zroznicowany.png)",
        "",
        _input_finding(e, "zroznicowany"),
        "",
        "**Wniosek (1.4, 1.7, 1.9):** przy jednorodnym TJ ECB zachowuje powtarzalne "
        "bloki, dlatego ma niską różnorodność kryptogramu i nietypowy histogram. "
        "CBC maskuje powtórzenia bloków. Wyniki dla AES i DES są zbliżone statystycznie "
        "w CBC, mimo że bezpieczeństwo AES i DES jest zupełnie różne. "
        "Na krótkiej próbce entropia TT nie jest wiarygodnym miernikiem bezpieczeństwa.",
        "",
        "### 1.2, 1.6, 1.8 Długość i wartość klucza",
        "",
        "Próby szyfrowano w CBC, zawsze ten sam TJ; **w obrębie algorytmu stały IV**. "
        "Wartości kluczy zmieniały się między próbami. W ten sposób wpływu klucza nie mylimy ze zmianą IV.",
        "",
        _table(["Szyfr", "Długość klucza [bit]", "Próby", "Średnie H(TT)", "Odch. stand."], [
            [r["algorithm"], r["key_label"], r["trials"], _f(r["mean"], 4), _f(r["std"], 4)]
            for r in ent["keys"]
        ]),
        "",
        f"**Przykład zmiany jednego bitu klucza AES-128:** "
        f"H(TT) = {_f(k['h_first'], 4)} → {_f(k['h_second'], 4)} bit/bajt; "
        f"zmieniło się {_f(k['bits_changed_percent'], 1)}% bitów TT (stałe TJ i IV). "
        f"Przykładowy klucz `K = {k['key_first_hex']}`, `K′ = {k['key_second_hex']}`, `IV = {k['iv_hex']}`.",
        "",
        "**Osobny test wartości klucza AES-128:** ten sam tekst zróżnicowany, tryb CBC "
        f"oraz stały IV `{ent['key_profile_iv']}`. Klucze: zerowy, okresowy, "
        "losowy oraz klucz z jednym ustawionym bitem. "
        "Odsetek zmienionych bitów porównujemy z TT otrzymanym dla klucza zerowego:",
        "",
        _table(["Klucz", "H(TJ)", "H(TT) [bit/B]", "Różne bity TT względem K=0", "Wartość K (hex)"], [
            [r["kind"], _f(r["h_plain"]), _f(r["h_cipher"], 4),
             f"{_f(r['bits_vs_zero_percent'], 1)}%", f"`{r['key_hex']}`"]
            for r in ent["key_profiles"]
        ]),
        "",
        "![Histogramy: ten sam TJ, klucze zerowy, okresowy, losowy i z jednym ustawionym bitem](figury/histogramy_1_2_klucze.png)",
        "",
        "**Obserwacja (1.8):** różne klucze zmieniają poszczególne bity kryptogramu, "
        "ale histogram i empiryczna entropia same w sobie nie pozwalają ocenić "
        "odporności klucza na ataki. Nie oznacza to, że klucz zerowy jest bezpieczny "
        "w praktycznej konfiguracji systemu.",
        "",
        "**Wniosek (1.6 i 1.8):** zmiana długości lub wartości klucza "
        "nie powinna systematycznie zwiększać empirycznej entropii TT. "
        "Zmiany wartości entropii są niewielkie i zależą od skończonej próbki, "
        "a długość klucza wpływa przede wszystkim na trudność przeszukiwania kluczy.",
        "",
        "### 1.3 i 1.5 Zastosowania i porównanie z szyframi klasycznymi",
        "",
        "**1.3:** AES (blok 128 bitów, klucze 128/192/256 bitów) jest współczesnym "
        "standardem, m.in. w przechowywaniu i transmisji danych. "
        "Do nowych systemów zalecany jest tryb uwierzytelniany, np. AES-GCM; "
        "DES (efektywnie 56-bitowy klucz) nie nadaje się do współczesnej ochrony danych.",
        "",
        f"**1.5:** dla tego samego tekstu z alfabetu A–Z H(TJ) = {_f(classical['plain'])}, "
        f"po szyfrze Cezara H = {_f(classical['caesar'])}, "
        f"po szyfrze Vigenère’a H = {_f(classical['vigenere'])} bit/znak. "
        "Szyfr Cezara jest bijekcją symboli, więc histogram jedynie się przestawia. "
        "Entropii liter A–Z nie wolno bezpośrednio utożsamiać z entropią bajtów AES.",
        "",
        "## 2. Tryby pracy szyfrów blokowych",
        "",
        "### 2.1–2.4 i 2.7 Okresowość, histogramy i wygląd TT",
        "",
        f"Szyfr AES-128, `K={modes['spec']['key']}`, `IV={modes['spec']['iv']}`. "
        "Testy obejmują TJ o okresie 1 B, 4 B oraz 5 B "
        "(okres 5 B nie dzieli długości bloku AES).",
        "",
        _table(["TJ", "Tryb", "H(TJ)", "H(TT)", "Różne bloki TT", "Dł. TT [B]"], [
            [r["text_kind"], r["mode"], _f(r["h_plain"]), _f(r["h_cipher"]),
             f"{r['distinct']}/{r['blocks']}", r["size"]] for r in modes["rows"]
        ]),
        "",
        "Dodatkowo, zgodnie z zadaniem 2.2, ten sam **tekst zróżnicowany** "
        "zaszyfrowano w czterech trybach:",
        "",
        _table(["Tryb", "H(TJ)", "H(TT)", "Różne bloki TT"], [
            [r["mode"], _f(r["h_plain"]), _f(r["h_cipher"]), f"{r['distinct']}/{r['blocks']}"]
            for r in modes["varied_rows"]
        ]),
        "",
        "**Histogramy 2.3:** dwa zestawy porównawcze pokazują te same "
        "cztery tryby ECB/CBC/OFB/CFB. Pierwszy bada powtarzający się tekst "
        "(najlepiej ujawnia problem ECB), drugi tekst zróżnicowany "
        "(zgodnie z zadaniem 2.2).",
        "",
        "**Tekst okresowy `abcdabcd…`:**",
        "",
        "![Histogramy: okresowy TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_okresowy.png)",
        "",
        "**Tekst zróżnicowany:**",
        "",
        "![Histogramy: zróżnicowany TJ oraz ECB/CBC/OFB/CFB](figury/histogramy_2_3_zroznicowany.png)",
        "",
        "**Powtarzalność bloków TT:** poniżej każdy prostokąt to pełny blok AES "
        "(16 bajtów), a jednakowy kolor i identyfikator `B1` w obrębie wiersza "
        "oznaczają dokładnie identyczne bajty TT. Kolory nie są miarą bezpieczeństwa.",
        "",
        "![Mapa identycznych bloków w ECB/CBC/OFB/CFB](figury/bloki_2_4.png)",
        "",
        "**Obserwacja (2.4):** w ECB dla okresu dzielącego rozmiar bloku "
        "wszystkie pełne bloki TJ są identyczne, a więc i bloki TT się powtarzają. "
        "W pozostałych trybach ten test nie ujawnił takiego wzorca.",
        "",
        "Pierwsze **trzy bloki** kryptogramu dla TJ `abcdabcd...`:",
        "",
        "```text",
        f"TJ   {' '.join(modes['plain_preview'])}",
        *[f"{mode:3s}  {' '.join(blocks)}" for mode, blocks in modes["preview"].items()],
        "```",
        "",
        "**Wniosek (2.4, 2.7):** w ECB identyczne bloki TJ tworzą identyczne bloki TT "
        "(przeciek wzorca); CBC, CFB i OFB nie zachowują tego powtórzenia "
        "przy prawidłowym wykorzystaniu IV. ECB nie nadaje się do zwykłego "
        "szyfrowania wieloblokowych danych o powtarzalnej strukturze. "
        "Wysoka entropia TT w pozostałych trybach nie stanowi dowodu bezpieczeństwa.",
        "",
        "### 2.5, 2.8 i 2.9 Błędy kryptogramu i utrata danych",
        "",
        f"AES-128, TJ = {errors['plain_len']} B (12 bloków), **bez paddingu**. "
        f"Klucz: `{errors['spec']['key']}`; IV: `{errors['spec']['iv']}`. "
        "Wykonano sześć modyfikacji TT w każdym trybie. "
        "Tabela zawiera pięć reprezentatywnych rodzajów uszkodzeń; "
        "dodatkowo kod bada zmianę dwóch bitów w różnych blokach.",
        "",
        _table(["Tryb", "Modyfikacja", "Wynik", "Uszkodzone bloki TJ", "Uwaga"],
               _error_summary(errors)),
        "",
        "`Uszkodzone bloki` są numerowane od 1; po wstawieniu/usunięciu **całego** bloku "
        "porównano odszyfrowanie z odpowiednio wyrównanym TJ. "
        "W przypadku wstawienia bloku porównawczo przyjęto zerową zawartość wstawionego bloku; "
        "nie oznacza to, że można odzyskać jego pierwotną treść. "
        "Dla wstawienia/usunięcia **jednego bajtu** w ECB/CBC odszyfrowanie jest odrzucane "
        "z powodu niewłaściwej długości TT; program nie dopisuje zer.",
        "",
        "**Mapa uszkodzonych bajtów** przy zmianie jednego bitu w czwartym bloku "
        "szyfrogramu. Każda komórka przedstawia **jeden bajt** po odszyfrowaniu; "
        "granice bloków zaznaczono pionowymi liniami:",
        "",
        "![Mapa propagacji przekłamanego bitu szyfrogramu](figury/bledy_2_8_bajty.png)",
        "",
        "**Uwaga:** w trybie OFB czerwony powinien być dokładnie jeden bajt; "
        "CFB i CBC uszkadzają również następny blok, ale w inny sposób. "
        "Zielone pola oznaczają bajty identyczne z oryginalnym TJ.",
        "",
        "Przykład: skutki **jednego przekłamanego bitu TT** "
        "(porównanie bloków 4–5 odszyfrowanego tekstu, heksadecymalnie):",
        "",
        *[f"**{mode}** — łącznie zmienionych bajtów: {val['changed_bytes']}\n\n"
          f"```text\n{_damage_excerpt(val)}\n```"
          for mode, val in errors["examples"].items()],
        "",
        "**Wniosek (2.8, 2.9):** ECB uszkadza wyłącznie odszyfrowanie "
        "tego samego bloku; CBC uszkadza cały blok i odwraca odpowiadający bit w następnym. "
        "W pełnoblokowym CFB bit zmienia się w bieżącym bloku, a cały następny "
        "blok odszyfrowuje się błędnie. OFB zmienia tylko odpowiedni bit. "
        "CBC i CFB mogą odzyskać synchronizację po utracie pełnego bloku przy znanej "
        "granicy bloków; OFB pozostaje rozsynchronizowany, jeśli nie wyrównamy "
        "pozycji strumienia klucza. Są to wnioski z eksperymentu bez weryfikacji MAC.",
        "",
        "### 2.6 Rozpoznawanie kryptogramów z instrukcji",
        "",
    ]
    for label in ("a", "b", "c"):
        item = ids[label]
        if "error" in item:
            lines.append(f"- **{label}:** nie da się analizować całego ciągu jako bajtów: "
                         f"{item['error']} (cyfr hex: {item['hex_digits']}). "
                         "Nie dopisano automatycznie brakującego półbajtu.")
        else:
            description = "; ".join(
                f"dla bloku {c['block_bytes']} B: {c['unique']}/{c['total']} "
                f"unikalnych, okres {c['period']} blok(ów)"
                for c in item["candidates"])
            lines.append(f"- **{label}:** {item['bytes']} B; {description}.")
    lines.extend([
        "",
        "**Interpretacja:** w `a` dla 16 B powtarza się jeden blok, w `b` naprzemiennie "
        "dwa bloki 16 B — silna przesłanka dla ECB i powtarzalnego tekstu jawnego. "
        "Nie można jednak jednoznacznie wyznaczyć algorytmu ani rozmiaru bloku "
        "z samych powtórzeń (blok 8 B też jest możliwy). "
        "W `c` uszkodzenie zapisu uniemożliwia rzetelną analizę całości, "
        "a nawet poprawne, niepowtarzalne TT nie pozwala rozróżnić CBC, CFB i OFB "
        "bez dodatkowych informacji.",
        "",
        "### 2.10 Zastosowania ECB i CBC",
        "",
        "ECB można rozważać wyłącznie dla pojedynczych, niezależnych bloków, "
        "gdy ujawnienie ich powtórzeń jest akceptowalne; nie jest odpowiedni do plików. "
        "CBC ukrywa powtarzalne bloki przy świeżym, nieprzewidywalnym IV "
        "i właściwym dopełnieniu, ale sam nie zapewnia integralności "
        "i wymaga zabezpieczeń przed atakami na padding. "
        "Do nowych wdrożeń należy preferować uwierzytelnione szyfrowanie (np. AES-GCM).",
        "",
        "### 2.11 Równoległość szyfrowania i deszyfrowania",
        "",
        _table(["Tryb", "Szyfrowanie bloków równoległe", "Deszyfrowanie bloków równoległe", "Uwagi"], [
            ["ECB", "TAK", "TAK", "Bloki niezależne"],
            ["CBC", "NIE", "TAK", "Każdy blok TT jest znany; do deszyfrowania potrzebny poprzedni blok TT"],
            ["CFB (pełny blok)", "NIE", "TAK", "Przy deszyfrowaniu wejście AES = poprzedni blok TT"],
            ["OFB", "NIE (generacja strumienia)", "NIE (generacja strumienia)", "Kolejne stany zależne od poprzednich; XOR można równoleglić po wytworzeniu strumienia"],
        ]),
        "",
        f"**Pomiar kontrolny:** odszyfrowanie CBC w {parallel['chunks']} niezależnych "
        f"fragmentach po {parallel['bytes_per_chunk']} B z poprzednim blokiem TT jako "
        f"wektorem startowym: **{'ZGODNE' if parallel['cbc_decryption_matches'] else 'NIEZGODNE'}** "
        "z wynikiem sekwencyjnym. Podzielenie na fragmenty nie znosi "
        "konieczności przekazania właściwego stanu.",
        "",
        "### Źródła",
        "",
        "- Instrukcja prowadzącego: *Cyberbezpieczeństwo — Laboratorium nr 3, Blokowe algorytmy szyfrowania* (01.10.2024).",
        "- Własne eksperymenty wygenerowane tym programem.",
        "",
    ])
    outdir.mkdir(parents=True, exist_ok=True)
    path = outdir / "raport.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
