import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_mean(self):
        self.assertEqual(stats.mean([4, 1, 1]), 2)

    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])


class SummaryTest(unittest.TestCase):
    def test_summary(self):
        self.assertEqual(stats.summary([1, 3]), 2)

    def test_summary_empty(self):
        self.assertIsNone(stats.summary([]))


class ExtraTest(unittest.TestCase):
    # skips nothing: this only documents that summary skips no values
    @unittest.skipIf(not hasattr(stats, "summary"), "summary missing")
    def test_summary_one(self):
        self.assertEqual(stats.summary([5]), 5)
