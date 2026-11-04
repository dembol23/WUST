import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lab5 import masked_recovery, byte_entropy, keyspace_table, generate_demo_number

class Lab5Tests(unittest.TestCase):
    def test_aes_8_bits(self):
        x = masked_recovery(128, 8, 'middle', 'AES')
        self.assertTrue(x['zgodny_klucz'])
        self.assertEqual(x['mozliwosci'], 256)
    def test_camellia_8_bits(self):
        self.assertTrue(masked_recovery(128, 8, 'start', 'Camellia')['zgodny_klucz'])
    def test_entropy(self):
        self.assertAlmostEqual(byte_entropy(b'AAAA'), 0)
        self.assertAlmostEqual(byte_entropy(bytes([0,1,2,3])), 2)
    def test_space(self):
        self.assertEqual(next(x for x in keyspace_table() if x['bity'] == 128)['mozliwosci'], str(2**128))
    def test_index_factorization(self):
        x = generate_demo_number('284317')
        self.assertFalse(x['testowe_dane'])
        self.assertEqual(x['indeks'], '284317')

if __name__ == '__main__':
    unittest.main()
