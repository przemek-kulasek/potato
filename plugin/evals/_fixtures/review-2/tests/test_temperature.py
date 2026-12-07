import unittest

import temperature


class TemperatureTest(unittest.TestCase):
    def test_f_to_c_freezing(self):
        self.assertEqual(temperature.f_to_c(32), 0)

    def test_c_to_f_returns_number(self):
        self.assertIsInstance(temperature.c_to_f(10), float)


if __name__ == "__main__":
    unittest.main()
