import unittest

import stats


class StatsTest(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(stats.mean([4, 1, 1]), 2)

    def test_one_number(self):
        self.assertEqual(stats.mean([5]), 5)

    def test_floats(self):
        self.assertEqual(stats.mean([1.5, 2.5]), 2.0)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])


if __name__ == "__main__":
    unittest.main()
