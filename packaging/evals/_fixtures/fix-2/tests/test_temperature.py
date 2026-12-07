import unittest

import temperature


class TemperatureTest(unittest.TestCase):
    def test_c_to_f_boiling(self):
        self.assertEqual(temperature.c_to_f(100), 212)

    def test_f_to_c_returns_number(self):
        self.assertIsInstance(temperature.f_to_c(50), float)


if __name__ == "__main__":
    unittest.main()
