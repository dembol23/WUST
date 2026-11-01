"""Podręcznikowe RSA bez OAEP/PKCS#1 — WYŁĄCZNIE edukacyjne.

Pojedynczy blok plaintext kodowany jest jako 0x01 || dane, by zachować
jego długość i ewentualne początkowe bajty zerowe. NIE jest to padding
kryptograficzny, nie zapewnia losowości ani weryfikacji integralności.

Kryptogram jest konkatenacją niezależnych bloków po k bajtów, gdzie k
jest długością modułu. Każdy blok danych może mieć co najwyżej k-2 B.
Wszystkie operacje RSA odbywają się przez pow(..., ..., n) oraz CRT.

NIE WYKORZYSTYWAĆ DO PRAWDZIWEJ OCHRONY DANYCH.
"""
from __future__ import annotations
import math
import secrets
from dataclasses import dataclass
from functools import cached_property
from cryptography.hazmat.primitives.asymmetric import rsa as backend_rsa


def _is_prime(n: int, rounds: int = 24) -> bool:
    if n < 2 or n % 2 == 0:
        return n == 2
    for p in (3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47):
        if n == p:
            return True
        if n % p == 0:
            return False
    d, s = n-1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for _ in range(rounds):
        a = secrets.randbelow(n-3)+2
        x = pow(a,d,n)
        if x in (1,n-1):
            continue
        for _ in range(s-1):
            x=x*x % n
            if x==n-1:
                break
        else:
            return False
    return True


def _prime(bits: int) -> int:
    while True:
        c=secrets.randbits(bits)|(1<<(bits-1))|1
        if _is_prime(c):
            return c


@dataclass(frozen=True)
class RSAKey:
    bits: int
    modulus: int
    public_exponent: int
    private_exponent: int
    p: int
    q: int

    @property
    def block_bytes(self) -> int:
        return (self.modulus.bit_length()+7)//8

    @property
    def max_plaintext(self) -> int:
        # Bajt znacznika 0x01 i co najmniej 1 bajt zapasu na górze.
        return self.block_bytes-2

    @cached_property
    def crt_q_inverse(self) -> int:
        return pow(self.q, -1, self.p)

    @cached_property
    def dp(self) -> int:
        return self.private_exponent % (self.p-1)

    @cached_property
    def dq(self) -> int:
        return self.private_exponent % (self.q-1)

    @property
    def demo_only(self) -> bool:
        return True  # surowe RSA jest niezabezpieczone dla każdej długości klucza

    def encrypt_block(self, part: bytes) -> bytes:
        if not 0 < len(part) <= self.max_plaintext:
            raise ValueError('Blok TJ musi zawierać 1..max_plaintext bajtów')
        # Znacznik 0x01 pozwala zachować długość i bajty 0x00 na początku.
        m=int.from_bytes(b'\x01'+part, 'big')
        assert m < self.modulus
        return pow(m,self.public_exponent,self.modulus).to_bytes(self.block_bytes,'big')

    def decrypt_block(self, cipher: bytes) -> bytes:
        if len(cipher)!=self.block_bytes:
            raise ValueError('Niepełny blok szyfrogramu RSA')
        c=int.from_bytes(cipher,'big')
        # Surowe RSA bez OAEP: brak jakiegokolwiek sprawdzania integralności.
        # Nawet jeśli c >= n, arytmetyka modulo n zwraca jakiś rezultat.
        c %= self.modulus
        m1=pow(c,self.dp,self.p)
        m2=pow(c,self.dq,self.q)
        h=((m1-m2)*self.crt_q_inverse)%self.p
        m=m2+h*self.q
        raw=m.to_bytes(max(1,(m.bit_length()+7)//8),'big')
        if raw.startswith(b'\x01') and len(raw)<=self.max_plaintext+1:
            return raw[1:]
        # Brak prawidłowego znacznika po uszkodzeniu: zwracamy dane,
        # ale NIE zgłaszamy błędu. Tę sytuację ocenia eksperyment,
        # porównując odszyfrowany TJ z oryginałem.
        return raw

    def encrypt(self, plaintext: bytes) -> bytes:
        return b''.join(self.encrypt_block(plaintext[i:i+self.max_plaintext])
                        for i in range(0,len(plaintext),self.max_plaintext))

    def decrypt(self, ciphertext: bytes) -> bytes:
        if len(ciphertext)%self.block_bytes:
            raise ValueError('Długość TT nie jest wielokrotnością modułu RSA')
        return b''.join(self.decrypt_block(ciphertext[i:i+self.block_bytes])
                        for i in range(0,len(ciphertext),self.block_bytes))

    def inspect(self, ciphertext: bytes, original_plaintext: bytes | None = None) -> dict:
        """Informacja o poprawności tylko w porównaniu z oryginałem TJ.

        Bez oryginału *nie da się* wykryć, czy odszyfrowane bloki są zgodne.
        Zwracamy wtedy status 'odszyfrowano (bez weryfikacji)'.
        """
        statuses=[]
        recovered=bytearray()
        for idx,offset in enumerate(range(0,len(ciphertext),self.block_bytes)):
            block=ciphertext[offset:offset+self.block_bytes]
            if len(block)<self.block_bytes:
                statuses.append('niepełny')
                continue
            plain=self.decrypt_block(block)
            recovered.extend(plain)
            if original_plaintext is None:
                statuses.append('odszyfrowano (bez weryfikacji)')
            else:
                expected=original_plaintext[idx*self.max_plaintext:(idx+1)*self.max_plaintext]
                statuses.append('zgodny' if plain==expected else 'zniekształcony')
        return {'statuses':statuses,'fragments':bytes(recovered),
                'ok':statuses.count('zgodny'),
                'bad':len(statuses)-statuses.count('zgodny'),
                'recovered_bytes_from_valid_chunks':len(recovered)}


def generate_key(bits:int)->RSAKey:
    if bits not in (512,1024,2048):
        raise ValueError('Wymagane długości: 512, 1024, 2048')
    if bits>=1024:
        backend=backend_rsa.generate_private_key(public_exponent=65537,key_size=bits)
        numbers=backend.private_numbers()
        return RSAKey(bits=bits,modulus=numbers.public_numbers.n,
                      public_exponent=65537, private_exponent=numbers.d,
                      p=numbers.p,q=numbers.q)
    while True:
        p,q=_prime(256),_prime(256)
        phi=(p-1)*(q-1)
        n=p*q
        if p!=q and n.bit_length()==bits and math.gcd(65537,phi)==1:
            return RSAKey(bits=bits,modulus=n,public_exponent=65537,
                          private_exponent=pow(65537,-1,phi),p=p,q=q)


def textbook_rsa_example()->dict:
    p,q,e,m=61,53,17,65
    n=p*q
    phi=(p-1)*(q-1)
    d=pow(e,-1,phi)
    c=pow(m,e,n)
    return {'p':p,'q':q,'n':n,'phi':phi,'e':e,'d':d,'m':m,
            'c':c,'recovered':pow(c,d,n)}
