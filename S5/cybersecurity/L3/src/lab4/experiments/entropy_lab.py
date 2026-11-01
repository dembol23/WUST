"""Zadania 1.3, 1.7–1.9: entropia i autokorelacja surowego RSA."""
from lab4.core.data import plaintexts
from lab4.core.stats import entropy, frequencies, autocorrelation


def run(keys: dict, text_length: int, seed: int, max_lag: int) -> dict:
    samples=plaintexts(text_length,seed)
    out={}
    for name, pt in samples.items():
        row={'plaintext_length':len(pt),'plaintext_example':pt[:55].decode('ascii'),
             'plaintext_entropy':entropy(pt),'plaintext_hist':frequencies(pt),
             'plaintext_acf':autocorrelation(pt,max_lag),'keys':{}}
        for bits,key in keys.items():
            ct=key.encrypt(pt)
            assert key.decrypt(ct)==pt
            blocks=[ct[i:i+key.block_bytes] for i in range(0,len(ct),key.block_bytes)]
            record={'rsa_bits':bits,'max_chunk':key.max_plaintext,
                    'ciphertext_length':len(ct),'ciphertext_entropy':entropy(ct),
                    'ciphertext_hist':frequencies(ct),
                    'ciphertext_acf':autocorrelation(ct,max_lag),
                    'ciphertext_example':ct[:32].hex(),
                    'unique_blocks':len(set(blocks)),'total_blocks':len(blocks)}
            if name=='jednorodny':
                fragment=pt[:min(16,len(pt),key.max_plaintext)]
                first,second=key.encrypt(fragment),key.encrypt(fragment)
                assert first==second and key.decrypt(first)==fragment
                record['deterministic_repeat']={'plaintext_hex':fragment.hex(),
                        'first_32_hex':first[:32].hex(),
                        'second_32_hex':second[:32].hex(),
                        'identical':first==second}
            row['keys'][str(bits)]=record
        out[name]=row
    return out
