import unittest

import words


class WordsTest(unittest.TestCase):
    def test_two_words(self):
        self.assertEqual(words.word_count("hello world"), 2)


if __name__ == "__main__":
    unittest.main()
