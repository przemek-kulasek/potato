import subprocess
import sys
import unittest


class AppTest(unittest.TestCase):
    def test_counts(self):
        out = subprocess.run([sys.executable, "app.py", ".eval/sample.txt"], capture_output=True, text=True)
        self.assertEqual(out.stdout, "2 4 9\n")


if __name__ == "__main__":
    unittest.main()
