import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])

    def test_single_zero(self):
        self.assertEqual(stats.mean([0]), 0)


if __name__ == "__main__":
    unittest.main()
