"""Zad. 1.6: analizowanie uszkodzeń BEZ weryfikacji OAEP.

Zgodność badana jest z oryginałem (tylko dla celów pomiarowych).
Sam surowy RSA nie potrafi zgłosić, że poprawny rozmiarowo blok jest
zniekształcony.
"""
from lab4.core.data import file_data

MODIFICATIONS=[('zamiana 1 B','flip_one'),('usunięcie 1 B','remove_one'),
               ('usunięcie 32 B','remove_32'),('usunięcie 1 bloku RSA','remove_block')]


def modified_ciphertext(data:bytes,block_size:int,operation:str)->bytes:
    offset=2*block_size
    if operation=='flip_one':
        x=bytearray(data)
        x[offset+5]^=0x80
        return bytes(x)
    if operation=='remove_one':
        return data[:offset+5]+data[offset+6:]
    if operation=='remove_32':
        return data[:offset+5]+data[offset+37:]
    if operation=='remove_block':
        return data[:offset]+data[offset+block_size:]
    raise ValueError(operation)


def run(keys:dict,blocks:int=9)->dict:
    if blocks<5:
        raise ValueError('Zbyt mało bloków')
    result={}
    for bits,key in keys.items():
        plain=file_data(key.max_plaintext*blocks)
        ct=key.encrypt(plain)
        assert len(ct)==blocks*key.block_bytes
        cases=[]
        gap_begin=2*key.max_plaintext
        gap_end=3*key.max_plaintext
        restored=key.decrypt(modified_ciphertext(ct,key.block_bytes,'remove_block'))
        assert restored==plain[:gap_begin]+plain[gap_end:]
        preview={'left':restored[max(0,gap_begin-20):gap_begin].decode('ascii'),
                 'right':restored[gap_begin:gap_begin+20].decode('ascii'),
                 'lost_bytes':gap_end-gap_begin}
        for title,operation in MODIFICATIONS:
            damaged=modified_ciphertext(ct,key.block_bytes,operation)
            statuses=[]
            recovered=bytearray()
            for j in range(0,len(damaged),key.block_bytes):
                chunk=damaged[j:j+key.block_bytes]
                if len(chunk)!=key.block_bytes:
                    statuses.append('niepełny')
                    continue
                data=key.decrypt_block(chunk)
                recovered.extend(data)
                if operation=='remove_block':
                    # Po usunięciu trzeciego bloku należy przesunąć odniesienie o 1.
                    original_idx=j//key.block_bytes+(1 if j//key.block_bytes>=2 else 0)
                else:
                    original_idx=j//key.block_bytes
                expected=plain[original_idx*key.max_plaintext:(original_idx+1)*key.max_plaintext]
                statuses.append('zgodny' if data==expected else 'zniekształcony')
            full_length=len(damaged)%key.block_bytes==0
            if not full_length:
                whole='odrzucono (niepełna długość TT)'
            elif bytes(recovered)==plain:
                whole='zgodny TJ'
            else:
                whole='odszyfrowano, ale TJ niezgodny'
            cases.append({'modification':title,'op':operation,
                          'ciphertext_bytes':len(damaged),'result':whole,
                          'statuses':statuses,'valid_chunks':statuses.count('zgodny'),
                          'invalid_chunks':len(statuses)-statuses.count('zgodny'),
                          'recovered_bytes':len(recovered)})
        result[str(bits)]={'modulus_bytes':key.block_bytes,'max_plaintext':key.max_plaintext,
                           'blocks':blocks,'plaintext_length':len(plain),
                           'ciphertext_length':len(ct),'cases':cases,
                           'removed_block_preview':preview}
    return result
