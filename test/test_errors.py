import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from .test_cli import ROOT, basil


class ErrorTestCase(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name, "програма.basil")

    def run_program(self, source, stdin=""):
        self.path.write_text(source, encoding="utf-8")
        result = basil(str(self.path), stdin=stdin)
        self.assertNotIn("Traceback (most recent call last)", result.stderr)
        return result

    def assert_fails(self, source, details, stdin=""):
        # The code is checked too: a crash of Python itself prints no traceback.
        result = self.run_program(source, stdin)
        self.assertEqual(result.returncode, 1, result.stderr)
        self.assertIn(details, result.stderr)
        return result.stderr

    def assert_prints(self, source, *lines):
        result = self.run_program(source)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        self.assertEqual(result.stdout.splitlines(), list(lines))


class OperatorTest(ErrorTestCase):
    def test_wrong_types(self):
        values = ("1", "1.5", '"а"', "[1]", "НІЧОГО", "ДРУКУЙ")
        numbers = {("1", "1"), ("1", "1.5"), ("1.5", "1"), ("1.5", "1.5")}
        lists = {("[1]", value) for value in values}
        strings = {('"а"', '"а"')}
        allowed = {
            "+": numbers | strings | lists,
            "-": numbers,
            "*": numbers | {("1", '"а"'), ('"а"', "1")},
            "/": numbers,
            "%": numbers,
            "^": numbers,
            **dict.fromkeys(("<", ">", "<=", ">="), numbers | strings),
        }
        for op, pairs in allowed.items():
            for left in values:
                for right in values:
                    if (left, right) not in pairs:
                        with self.subTest(f"{left} {op} {right}"):
                            self.assert_fails(f"{left} {op} {right}", "Невірний оператор")

    def test_wrong_types_of_signs(self):
        for value in ('"а"', "[1]", "НІЧОГО", "ДРУКУЙ"):
            for sign in "+-":
                with self.subTest(sign + value):
                    self.assert_fails(sign + value, "Невірний оператор")

    def test_calling_what_is_not_a_function(self):
        for value in ("1", '"а"', "[1]", "НІЧОГО"):
            with self.subTest(value):
                self.assert_fails(f"ЗМІННА х = {value}\nх()", "Невірний оператор")

    def test_division_by_zero(self):
        for source in ("1 / 0", "1 % 0", "1.5 / 0.0", "1 % НЕПРАВДА"):
            with self.subTest(source):
                self.assert_fails(source, "Ділення на нуль")

    def test_powers_without_a_value(self):
        for source in ("0 ^ -1", "0.0 ^ -0.5"):
            with self.subTest(source):
                self.assert_fails(source, "Нуль не можна підносити")
        self.assert_fails("(-8) ^ 0.5", "до дробового степеня")
        self.assert_prints("ДРУКУЙ(0 ^ 0)\nДРУКУЙ((-2) ^ -1)", "1", "-0.5")

    def test_overflow(self):
        for source in (
            "10.0 ^ 1000",
            "10 ^ 400 + 0.5",
            "10 ^ 400 - 0.5",
            "10 ^ 400 * 0.5",
            "10 ^ 400 / 2",
            "10 ^ 400 % 0.5",
            '"а" * 10 ^ 30',
            '10 ^ 30 * "а"',
        ):
            with self.subTest(source):
                stderr = self.assert_fails(source, "Число надто велике")
                self.assertIn("рядок 1", stderr)

    def test_too_much_memory(self):
        self.assert_fails('"а" * 10 ^ 18', "Недостатньо пам'яті")

    def test_long_integers(self):
        digits = "1" + "0" * 5000
        self.assert_prints(f"ДРУКУЙ(10 ^ 5000)\nДРУКУЙ({digits})", digits, digits)

    def test_loop_bounds_that_are_not_numbers(self):
        for value in ('"а"', "[1]", "НІЧОГО", "ДРУКУЙ"):
            for header in (f"{value} ДО 3", f"0 ДО {value}", f"0 ДО 3 КРОК {value}"):
                with self.subTest(header):
                    source = f"ДЛЯ і = {header} ТОДІ і"
                    self.assert_fails(source, "мають бути числами")

    def test_a_range_too_large_for_a_fraction(self):
        source = "ДЛЯ і = 10 ^ 400 ДО 10 ^ 401 КРОК 0.5 ТОДІ і"
        self.assert_fails(source, "Число надто велике")


class BuiltinTest(ErrorTestCase):
    def test_wrong_number_of_arguments(self):
        counts = {
            "ДРУКУЙ": 1,
            "ЗАПИТАЙ": 0,
            "ЦІЛЕ": 1,
            "ДІЙСНЕ": 1,
            "РЯДОК": 1,
            "ДОВЖИНА": 1,
            "ДОДАЙ": 2,
            "ВИЛУЧИ": 2,
            "РОЗШИР": 2,
            "ЧИ_ЧИСЛО": 1,
            "ЧИ_РЯДОК": 1,
            "ЧИ_СПИСОК": 1,
            "ЧИ_ФУНКЦІЯ": 1,
            "ВИПАДКОВЕ": 2,
        }
        for name, count in counts.items():
            for given in {max(count - 1, 0), count + 1} - {count}:
                with self.subTest(name=name, given=given):
                    source = f"{name}({', '.join(['1'] * given)})"
                    self.assert_fails(source, "занадто")

    def test_wrong_arguments(self):
        for source, details in (
            ('ЦІЛЕ("а")', "не є числом"),
            ("ЦІЛЕ([1])", "не є числом"),
            ('ЦІЛЕ(ДІЙСНЕ("nan"))', "не є числом"),
            ('ЦІЛЕ(ДІЙСНЕ("inf"))', "не є числом"),
            ("ДІЙСНЕ(НІЧОГО)", "не є числом"),
            ("ДІЙСНЕ(10 ^ 400)", "не є числом"),
            ("ДОВЖИНА(1)", "списком або рядком"),
            ("ДОДАЙ(1, 2)", "має бути списком"),
            ('ВИЛУЧИ("а", 0)', "має бути списком"),
            ('ВИЛУЧИ([1], "0")', "має бути числом"),
            ("ВИЛУЧИ([1], 0.5)", "цілим числом"),
            ("ВИЛУЧИ([1], 1)", "за межі"),
            ("ВИЛУЧИ([1], 10 ^ 30)", "за межі"),
            ("РОЗШИР(1, [])", "має бути списком"),
            ("РОЗШИР([], 1)", "має бути списком"),
            ("ВИПАДКОВЕ(1.5, 2)", "цілими числами"),
            ('ВИПАДКОВЕ(1, "2")', "цілими числами"),
            ("ВИПАДКОВЕ(2, 1)", "більша за верхню"),
        ):
            with self.subTest(source):
                self.assert_fails(source, details)


class EnvironmentTest(ErrorTestCase):
    def test_end_of_input(self):
        stderr = self.assert_fails(
            "ЗАПИТАЙ()\nЗАПИТАЙ()", "Введення закінчилося", stdin="а\n"
        )
        self.assertIn("рядок 2", stderr)

    def test_input_that_is_not_utf_8(self):
        self.path.write_text("ДРУКУЙ(ДОВЖИНА(ЗАПИТАЙ()))", encoding="utf-8")
        result = subprocess.run(
            [sys.executable, ROOT / "tools" / "basil.py", self.path],
            input="я\n".encode("cp1251"),
            capture_output=True,
            timeout=30,
        )
        self.assertEqual((result.returncode, result.stderr), (0, b""))

    def test_the_reader_of_the_output_is_gone(self):
        self.path.write_text("ПОКИ ПРАВДА ТОДІ ДРУКУЙ(1)", encoding="utf-8")
        with subprocess.Popen(
            [sys.executable, ROOT / "tools" / "basil.py", self.path],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
        ) as process:
            process.stdout.readline()
            process.stdout.close()
            stderr = process.stderr.read()
            self.assertEqual(process.wait(timeout=30), 1)
        self.assertEqual(stderr, b"")


if __name__ == "__main__":
    unittest.main()
