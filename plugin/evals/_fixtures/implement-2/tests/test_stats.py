import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(stats.mean([4, 1, 1]), 2)

    def test_mean_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])


class MedianTest(unittest.TestCase):
    def test_median_odd(self):
        self.assertEqual(stats.median([3, 1, 2]), 2)

    def test_median_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.median([])
