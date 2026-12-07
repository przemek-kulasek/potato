import unittest

import count


class CountTest(unittest.TestCase):
    def test_words(self):
        self.assertEqual(count.count_words("a b c\nd e\n"), 5)

    def test_lines(self):
        self.assertEqual(count.count_lines("a b c\nd e\n"), 2)

    def test_empty(self):
        self.assertEqual(count.count_words(""), 0)
        self.assertEqual(count.count_lines(""), 0)


if __name__ == "__main__":
    unittest.main()
