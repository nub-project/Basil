import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path

from src.basil import __version__

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


class BuildTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        subprocess.run([sys.executable, ROOT / "tools" / "build.py"], check=True, timeout=60)

    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        shutil.copy(DIST / "basil.pyz", self.directory)

    def run_outside(self, *command):
        # With PYTHONPATH the sources could stand in for what the archive lacks.
        env = {name: value for name, value in os.environ.items() if name != "PYTHONPATH"}
        return subprocess.run(
            command,
            capture_output=True,
            encoding="utf-8",
            cwd=self.directory,
            env=env,
            timeout=30,
        )

    def basil(self, *args):
        return self.run_outside(sys.executable, "basil.pyz", *args)

    def program(self, source, name="програма.basil"):
        (self.directory / name).write_text(source, encoding="utf-8")
        return name

    def test_example(self):
        example = ROOT / "test" / "run" / "greeting_function.basil"
        shutil.copy(example, self.directory)
        result = self.basil(example.name)
        expected = example.with_suffix(".expected").read_text(encoding="utf-8")
        self.assertEqual((result.returncode, result.stdout, result.stderr), (0, expected, ""))

    def test_exit_code_and_traceback(self):
        result = self.basil(self.program("ДРУКУЙ(1 / 0)\n"))
        self.assertEqual(result.returncode, 1)
        self.assertIn("Ділення на нуль", result.stderr)
        self.assertNotIn("Traceback (most recent call last)", result.stderr)
        self.assertEqual(self.basil("--невідомо").returncode, 2)

    def test_test_blocks(self):
        source = 'ТЕСТ "два" ТОДІ\n    ПЕРЕКОНАЙСЯ 2\nКІНЕЦЬ\n'
        result = self.basil("test", self.program(source, "a.test.basil"))
        self.assertEqual(
            (result.returncode, result.stdout), (0, "PASS два\n1 пройдено, 0 провалено\n")
        )

    def test_unix_archives(self):
        for target in ("linux", "macos"):
            name = f"basil-v{__version__}-{target}"
            with self.subTest(target), tarfile.open(DIST / f"{name}.tar.gz") as archive:
                modes = {member.name: member.mode for member in archive}
                self.assertEqual(
                    modes,
                    {
                        f"{name}/basil.pyz": 0o755,
                        f"{name}/README.md": 0o644,
                        f"{name}/LICENSE": 0o644,
                    },
                )

    def test_windows_archive(self):
        name = f"basil-v{__version__}-windows"
        with zipfile.ZipFile(DIST / f"{name}.zip") as archive:
            self.assertEqual(
                sorted(archive.namelist()),
                [f"{name}/{file}" for file in ("LICENSE", "README.md", "basil.cmd", "basil.pyz")],
            )
            archive.extractall(self.directory)
        if os.name != "nt":
            return
        program = self.program('ДРУКУЙ("їжак")\n1 / 0\n', "їжак і кіт.basil")
        result = self.run_outside(self.directory / name / "basil.cmd", program)
        self.assertEqual((result.returncode, result.stdout), (1, "їжак\n"), result.stderr)


if __name__ == "__main__":
    unittest.main()
