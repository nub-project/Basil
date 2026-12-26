import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.basil import __version__

ROOT = Path(__file__).resolve().parent.parent


def basil(*args, stdin="", cwd=None):
    return subprocess.run(
        [sys.executable, ROOT / "tools" / "basil.py", *args],
        input=stdin,
        cwd=cwd,
        capture_output=True,
        encoding="utf-8",
        timeout=30,
    )


class CommandLineTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name) / "тека з пробілом"
        self.folder.mkdir()

    def program(self, source, name="програма.basil"):
        path = self.folder / name
        path.write_text(source, encoding="utf-8")
        return str(path)

    def assert_result(self, result, code, stdout="", stderr=""):
        self.assertEqual((result.returncode, result.stdout), (code, stdout), result.stderr)
        if stderr:
            self.assertIn(stderr, result.stderr)
        else:
            self.assertEqual(result.stderr, "")

    def test_runs_a_file_without_printing_its_value(self):
        self.assert_result(basil(self.program('ДРУКУЙ("привіт")\n5\n')), 0, "привіт\n")

    def test_runs_an_empty_program(self):
        self.assert_result(basil(self.program("\n\n")), 0)

    def test_import_from_the_folder_of_a_cyrillic_path(self):
        self.program('ДРУКУЙ("модуль")\n', "модуль.basil")
        main = self.program('ПІДКЛЮЧИ "модуль.basil"\n')
        self.assert_result(basil(main), 0, "модуль\n")

    def test_runtime_error(self):
        result = basil(self.program("ДРУКУЙ(1)\n1 / 0\n"))
        self.assert_result(result, 1, "1\n", "Ділення на нуль")
        self.assertIn("програма.basil, рядок 2", result.stderr)

    def test_syntax_error(self):
        path = self.program("ДРУКУЙ(\n")
        for args in ([path], ["--check", path]):
            with self.subTest(args=args):
                self.assert_result(basil(*args), 1, stderr="Невірний синтаксис")

    def test_check_does_not_run(self):
        self.assert_result(basil("--check", self.program('ДРУКУЙ("привіт")\n')), 0)

    def test_unreadable_files(self):
        missing = str(self.folder / "нема.basil")
        self.assert_result(basil(missing), 1, stderr=f"не вдалося відкрити файл: {missing}")
        binary = self.folder / "cp1251.basil"
        binary.write_bytes("ДРУКУЙ(1)".encode("cp1251"))
        self.assert_result(basil(str(binary)), 1, stderr="не в кодуванні UTF-8")

    def test_wrong_calls(self):
        for args in (["--нема"], ["--check"], ["a.basil", "b"]):
            with self.subTest(args=args):
                self.assert_result(basil(*args), 2, stderr="неправильний виклик")

    def test_version_and_help(self):
        self.assert_result(basil("--version"), 0, f"basil {__version__}\n")
        result = basil("--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn("--check", result.stdout)


class InteractiveTest(unittest.TestCase):
    def session(self, *lines, cwd=None):
        result = basil(stdin="".join(line + "\n" for line in lines), cwd=cwd)
        self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout.replace("БАЗА >> ", ""), result.stderr

    def test_echoes_values_of_expressions_only(self):
        stdout, stderr = self.session(
            "ЗМІННА х = 5",
            "х + 1",
            "х == 1",
            '"так"',
            "ДРУКУЙ(х)",
            'ЯКЩО х ТОДІ ДРУКУЙ("у")',
            "ДЛЯ і = 0 ДО 2 ТОДІ і",
            "ФУНКЦІЯ ф() -> 0",
            "ф()",
            "ДРУКУЙ(1); 2",
        )
        self.assertEqual(stdout, '6\nНЕПРАВДА\n"так"\n5\nу\n0\n1\n2\n\n')
        self.assertEqual(stderr, "")

    def test_an_error_keeps_the_session(self):
        stdout, stderr = self.session("1 / 0", "ДРУКУЙ(", "7")
        self.assertEqual(stdout, "7\n\n")
        self.assertIn("Ділення на нуль", stderr)
        self.assertIn("Невірний синтаксис", stderr)

    def test_a_break_outside_a_loop_is_rejected(self):
        stdout, stderr = self.session("ФУНКЦІЯ ф(); ПЕРЕРВИ; КІНЕЦЬ", "1")
        self.assertEqual(stdout, "1\n\n")
        self.assertIn("'ПЕРЕРВИ' можна писати лише в циклі", stderr)

    def test_blank_lines_and_comments(self):
        self.assertEqual(self.session("", "   ", "# коментар", "1"), ("1\n\n", ""))

    def test_commands(self):
        stdout, stderr = self.session("ВЕРСІЯ", "ДОПОМОГА", "ВИХІД", "1")
        self.assertTrue(stdout.startswith(f"basil {__version__}\n"))
        self.assertIn("ОЧИСТИТИ", stdout)
        self.assertNotIn("1\n", stdout)
        self.assertEqual(stderr, "")

    def test_end_of_input_inside_a_program_exits(self):
        self.assertEqual(self.session("ЗАПИТАЙ()"), ("\n", ""))

    def test_imports_from_the_current_folder(self):
        with tempfile.TemporaryDirectory() as folder:
            Path(folder, "модуль.basil").write_text('ДРУКУЙ("є")', encoding="utf-8")
            self.assertEqual(
                self.session('ПІДКЛЮЧИ "модуль.basil"', cwd=folder), ("є\n\n", "")
            )


if __name__ == "__main__":
    unittest.main()
