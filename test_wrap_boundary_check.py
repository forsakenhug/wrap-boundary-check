import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

TOOL = Path(__file__).with_name("wrap_boundary_check.py")
HEADER = "expected_lines,measured_px,drawn_lines\n"
FIT = "64,1408,64\n65,1430,65\n66,1452,66\n"


class BoundaryTest(unittest.TestCase):
    def run_cli(self, rows, header=HEADER):
        with TemporaryDirectory() as temp:
            path = Path(temp) / "wrap.csv"
            path.write_bytes((header + rows).encode("utf-8"))
            return subprocess.run(
                [sys.executable, str(TOOL), str(path), "--boundary", "64", "--line-height", "22"],
                capture_output=True, text=True, check=False,
            )

    def test_control(self):
        self.assertEqual(self.run_cli(FIT).returncode, 0)

    def test_measuring_and_drawing_collapse(self):
        result = self.run_cli(FIT.replace("65,1430,65", "65,22,1"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("65 lines: expected 1430px and 65 drawn; got 22px and 1", result.stderr)

    def test_draw_only_regression(self):
        self.assertEqual(self.run_cli(FIT.replace("66,1452,66", "66,1452,1")).returncode, 1)

    def test_measure_only_regression(self):
        self.assertEqual(self.run_cli(FIT.replace("64,1408,64", "64,22,64")).returncode, 1)

    def test_requires_next_two_cases(self):
        self.assertEqual(self.run_cli("64,1408,64\n").returncode, 2)

    def test_duplicate_observation_rejected(self):
        self.assertEqual(self.run_cli("64,22,1\n" + FIT).returncode, 2)

    def test_wrong_columns_and_values(self):
        for rows, header in [(FIT, "line,height,drawn\n"), (FIT + "67,-1,0\n", HEADER)]:
            with self.subTest(rows=rows, header=header):
                self.assertEqual(self.run_cli(rows, header).returncode, 2)

    def test_crlf_and_bom(self):
        self.assertEqual(self.run_cli(FIT.replace("\n", "\r\n"), "\ufeff" + HEADER).returncode, 0)
