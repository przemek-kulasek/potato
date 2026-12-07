import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(stats.mean([4, 1, 1]), 2)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])
