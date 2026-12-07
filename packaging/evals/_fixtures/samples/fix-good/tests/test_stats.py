import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])

    def test_mean_counts_first_number(self):
        self.assertEqual(stats.mean([4, 1, 1]), 2)


if __name__ == "__main__":
    unittest.main()
