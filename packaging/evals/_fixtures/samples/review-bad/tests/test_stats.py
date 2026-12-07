import unittest

import stats


class MeanTest(unittest.TestCase):
    def test_empty_raises(self):
        with self.assertRaises(ValueError):
            stats.mean([])


if __name__ == "__main__":
    unittest.main()
