import pytest
from lab4.core.rsa import generate_key, textbook_rsa_example
from lab4.core.stats import entropy, autocorrelation
from lab4.core.symmetric import generate_key as aes_key, encrypt, decrypt
from lab4.core.data import plaintexts
from lab4.experiments.damage_lab import modified_ciphertext

@pytest.fixture(scope='module',params=[512,1024,2048])
def key(request):
    return generate_key(request.param)

def test_toy_example():
    example=textbook_rsa_example()
    assert example['n']==3233 and example['d']==2753 and example['c']==2790 and example['recovered']==65

def test_rsa_roundtrip(key):
    data=b'\x00\x00' + b'abcd\x00'*150 + b'\x00'
    cipher=key.encrypt(data)
    assert key.decrypt(cipher)==data
    assert len(cipher)%key.block_bytes==0
    assert key.max_plaintext==key.block_bytes-2

def test_rsa_deterministic(key):
    assert key.encrypt(b'AAAA')==key.encrypt(b'AAAA')
    assert key.encrypt(b'A'*key.max_plaintext*3)==key.encrypt(b'A'*key.max_plaintext*3)

def test_rsa_corruptions(key):
    plain=b'x'*key.max_plaintext*7
    cipher=key.encrypt(plain)
    broken=modified_ciphertext(cipher,key.block_bytes,'flip_one')
    # Brak OAEP: matematyczna operacja RSA nie odrzuca bloku o prawidłowej długości.
    output=key.decrypt(broken)
    assert output!=plain
    removed_one=modified_ciphertext(cipher,key.block_bytes,'remove_one')
    with pytest.raises(ValueError,match='wielokrotnością'):
        key.decrypt(removed_one)
    removed_block=modified_ciphertext(cipher,key.block_bytes,'remove_block')
    assert key.decrypt(removed_block)==plain[:2*key.max_plaintext]+plain[3*key.max_plaintext:]

def test_empty(key):
    assert key.encrypt(b'')==key.decrypt(b'')==b''

def test_entropy():
    assert entropy(b'AAAA')==0
    assert abs(entropy(b'ABAB')-1)<1e-8
    assert autocorrelation(b'AAAA'*100,16)==[None]*16

def test_data():
    samples=plaintexts(1200,42)
    assert all(len(x)==1200 for x in samples.values())
    assert samples['średnio zróżnicowany'].startswith(b'abcd testabcd test')

def test_symmetric():
    key=aes_key()
    nonce,cipher=encrypt(b'abcdef',key)
    assert decrypt(nonce,cipher,key)==b'abcdef'
    corrupted=bytearray(cipher)
    corrupted[-1]^=1
    with pytest.raises(Exception):
        decrypt(nonce,bytes(corrupted),key)
