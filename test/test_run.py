import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class RunTest(unittest.TestCase):
    def test_programs(self):
        programs = sorted((ROOT / "test" / "run").glob("*.basil"))
        self.assertTrue(programs)
        for program in programs:
            with self.subTest(program.name):
                stdin = program.with_suffix(".stdin")
                result = subprocess.run(
                    [sys.executable, ROOT / "tools" / "basil.py", program],
                    input=stdin.read_text(encoding="utf-8") if stdin.exists() else "",
                    capture_output=True,
                    encoding="utf-8",
                    timeout=30,
                )
                expected = program.with_suffix(".expected").read_text(encoding="utf-8")
                self.assertEqual((result.returncode, result.stderr), (0, ""))
                self.assertEqual(result.stdout, expected)
