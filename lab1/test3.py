import unittest
from test2 import count_vowels


class TestVowels(unittest.TestCase):

    def test_moloko(self):
        self.assertEqual(count_vowels("молоко"), 3)

    def test_empty(self):
        self.assertEqual(count_vowels(""), 0)

    def test_numbers(self):
        self.assertEqual(count_vowels("12345"), 0)

    def test_ukrainian(self):
        self.assertEqual(count_vowels("Україна"), 4)


if __name__ == "__main__":
    unittest.main()