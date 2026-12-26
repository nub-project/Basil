import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest import mock

from src.basil.interpreter import Interpreter, parse
from src.basil.words import FUNCTIONS, KEYWORDS, PI

SPEC_KEYWORDS = (
    "ЗМІННА ЯКЩО А_ЯКЩО ІНАКШЕ ТОДІ КІНЕЦЬ ДЛЯ ДО КРОК СЕРЕД ПОКИ ПЕРЕРВИ ДАЛІ "
    "ФУНКЦІЯ ПОВЕРНИ ТА АБО НЕ ПРАВДА НЕПРАВДА НІЧОГО ПІДКЛЮЧИ ПЕРЕКОНАЙСЯ"
).split()
SPEC_BUILTINS = (
    "ДРУКУЙ ЗАПИТАЙ ЦІЛЕ ДІЙСНЕ РЯДОК ДОВЖИНА ДОДАЙ ВИЛУЧИ РОЗШИР ЧИ_ЧИСЛО ЧИ_РЯДОК "
    "ЧИ_СПИСОК ЧИ_ФУНКЦІЯ ВИПАДКОВЕ ПІ"
).split()
OLD_WORDS = (
    "ІНАКШЕ_ЯКЩО ЗУПИНИТИ ПРОДОВЖИТИ ПОВЕРНУТИ ТАКОЖ БРЕХНЯ НІЩО ДРУК ВВІД ОТРИМАТИ "
    "ЗАПУСК ДРУК_РЕЗУЛЬТАТУ ЧИ_МАСИВ ДОДАТИ ВИЛУЧИТИ РОЗШИРИТИ ВВІД_ЧИСЛА"
).split()


def run(source, stdin="", path="<тест>"):
    output = io.StringIO()
    with redirect_stdout(output), mock.patch("sys.stdin", io.StringIO(stdin)):
        error = Interpreter().run_source(path, source)
    return output.getvalue(), error


class WordsTestCase(unittest.TestCase):
    def assert_prints(self, source, *lines, stdin=""):
        output, error = run(source, stdin)
        self.assertIsNone(error, error and error.as_string())
        self.assertEqual(output.splitlines(), list(lines))

    def assert_fails(self, source, details):
        error = run(source)[1]
        self.assertIsNotNone(error, source)
        self.assertIn(details, error.details)


class KeywordTest(WordsTestCase):
    def test_the_table_is_the_one_from_the_specification(self):
        self.assertEqual(KEYWORDS, set(SPEC_KEYWORDS))
        self.assertEqual({*FUNCTIONS, PI}, set(SPEC_BUILTINS))

    def test_keywords_are_reserved(self):
        for word in SPEC_KEYWORDS:
            with self.subTest(word):
                self.assertIsNotNone(parse("<тест>", f"ЗМІННА {word} = 1")[1])

    def test_conditions(self):
        source = """
ДЛЯ х = 0 ДО 3 ТОДІ
    ЯКЩО х == 0 ТОДІ
        ДРУКУЙ("перший")
    А_ЯКЩО х == 1 ТОДІ
        ДРУКУЙ("другий")
    ІНАКШЕ
        ДРУКУЙ("інший")
    КІНЕЦЬ
КІНЕЦЬ
"""
        self.assert_prints(source, "перший", "другий", "інший")

    def test_loops(self):
        source = """
ДЛЯ і = 0 ДО 10 КРОК 2 ТОДІ
    ЯКЩО і == 2 ТОДІ ДАЛІ
    ЯКЩО і == 6 ТОДІ ПЕРЕРВИ
    ДРУКУЙ(і)
КІНЕЦЬ
ЗМІННА х = 2
ПОКИ х ТОДІ
    ДРУКУЙ(х)
    ЗМІННА х = х - 1
КІНЕЦЬ
"""
        self.assert_prints(source, "0", "4", "2", "1")

    def test_functions(self):
        source = "ФУНКЦІЯ ф(а)\n ПОВЕРНИ а\n ДРУКУЙ(0)\nКІНЕЦЬ\nДРУКУЙ(ф(3))"
        self.assert_prints(source, "3")

    def assert_truth(self, condition, expected):
        self.assert_prints(
            f'ЯКЩО {condition} ТОДІ ДРУКУЙ("так") ІНАКШЕ ДРУКУЙ("ні")',
            "так" if expected else "ні",
        )

    def test_logic(self):
        self.assert_prints("ДРУКУЙ(1 ТА 0)\nДРУКУЙ(0 АБО 1)", "0", "1")
        self.assert_truth("НЕ 0", True)
        self.assert_truth("НЕ 1", False)

    def test_constants(self):
        for word, expected in (("ПРАВДА", True), ("НЕПРАВДА", False), ("НІЧОГО", False)):
            with self.subTest(word):
                self.assert_truth(word, expected)

    def test_test_is_an_ordinary_name(self):
        self.assert_prints("ЗМІННА ТЕСТ = 1\nДРУКУЙ(ТЕСТ)", "1")

    def test_old_words_are_gone(self):
        for word in OLD_WORDS:
            with self.subTest(word):
                self.assert_fails(word, f"'{word}' не було визначено")


class BuiltinTest(WordsTestCase):
    def test_any_of_them_can_be_redeclared(self):
        for name in SPEC_BUILTINS:
            with self.subTest(name):
                self.assert_prints(f"ЗМІННА {name} = 5\nЗМІННА х = 1 / ({name} - 4)")
        self.assert_prints("ЗМІННА ПІ = 5\nДРУКУЙ(ПІ)", "5")
        self.assert_prints("ДРУКУЙ(ДОВЖИНА([]))", "0")

    def test_print_and_input(self):
        self.assert_prints('ДРУКУЙ("так " + ЗАПИТАЙ())', "так ні", stdin="ні\n")

    def test_numbers(self):
        self.assert_prints(
            'ДРУКУЙ(ЦІЛЕ("-7") + 1)\nДРУКУЙ(ЦІЛЕ(2.9))\nДРУКУЙ(ЦІЛЕ(5))\n'
            'ДРУКУЙ(ДІЙСНЕ("2.5"))\nДРУКУЙ(ДІЙСНЕ(2))',
            "-6",
            "2",
            "5",
            "2.5",
            "2.0",
        )

    def test_not_a_number(self):
        for argument in ('"а"', '""', "[]", "НІЧОГО", "ДРУКУЙ"):
            for name in ("ЦІЛЕ", "ДІЙСНЕ"):
                with self.subTest(name=name, argument=argument):
                    self.assert_fails(f"{name}({argument})", "не є числом")
        self.assert_fails('ЦІЛЕ("1.5")', "не є числом")
        self.assert_fails('ЦІЛЕ(ДІЙСНЕ("inf"))', "не є числом")

    def test_string(self):
        self.assert_prints('ДРУКУЙ(РЯДОК(12) + "!")\nДРУКУЙ(РЯДОК("а"))', "12!", "а")

    def test_length(self):
        self.assert_prints(
            'ДРУКУЙ(ДОВЖИНА("мова"))\nДРУКУЙ(ДОВЖИНА([1, 2]))', "4", "2"
        )
        self.assert_fails("ДОВЖИНА(1)", "списком або рядком")

    def test_list_functions(self):
        source = """
ЗМІННА а = [1, 2]
ДОДАЙ(а, 3)
ДРУКУЙ(ВИЛУЧИ(а, 0))
РОЗШИР(а, [4])
ДРУКУЙ(а)
"""
        self.assert_prints(source, "1", "2, 3, 4")
        for source in ("ДОДАЙ(1, 2)", "ВИЛУЧИ(1, 0)", "РОЗШИР([], 1)"):
            with self.subTest(source):
                self.assert_fails(source, "має бути списком")
        self.assert_fails("ВИЛУЧИ([], 0)", "за межі")

    def test_type_checks(self):
        values = ("1", '"а"', "[]", "ДРУКУЙ")
        names = ("ЧИ_ЧИСЛО", "ЧИ_РЯДОК", "ЧИ_СПИСОК", "ЧИ_ФУНКЦІЯ")
        for index, name in enumerate(names):
            with self.subTest(name):
                source = "\n".join(
                    f'ЯКЩО {name}({value}) ТОДІ ДРУКУЙ("так") ІНАКШЕ ДРУКУЙ("ні")'
                    for value in values
                )
                expected = ("так" if i == index else "ні" for i in range(len(values)))
                self.assert_prints(source, *expected)

    def test_random_includes_both_bounds(self):
        source = "ДЛЯ і = 0 ДО 100 ТОДІ ДРУКУЙ(ВИПАДКОВЕ(1, 2))"
        self.assertEqual(set(run(source)[0].split()), {"1", "2"})
        self.assert_prints("ДРУКУЙ(ВИПАДКОВЕ(-3, -3))", "-3")
        self.assert_fails("ВИПАДКОВЕ(2, 1)", "Нижня межа")
        for bounds in ("1.0, 2", '1, "2"'):
            with self.subTest(bounds):
                self.assert_fails(f"ВИПАДКОВЕ({bounds})", "цілими числами")

    def test_pi(self):
        self.assert_prints("ДРУКУЙ(ПІ)", "3.141592653589793")


class ImportTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)

    def write(self, name, source):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(source, encoding="utf-8")
        return str(path)

    def run_main(self, source):
        return run(source, path=self.write("головна.basil", source))

    def assert_prints(self, source, *lines):
        output, error = self.run_main(source)
        self.assertIsNone(error, error and error.as_string())
        self.assertEqual(output.splitlines(), list(lines))

    def test_names_are_shared(self):
        self.write("м.basil", "ЗМІННА х = 2\nФУНКЦІЯ ф() -> х + у")
        self.assert_prints('ЗМІННА у = 1\nПІДКЛЮЧИ "м.basil"\nДРУКУЙ(ф())', "3")

    def test_a_file_runs_once(self):
        self.write("м.basil", 'ДРУКУЙ("м")')
        self.assert_prints('ПІДКЛЮЧИ "м.basil"; ПІДКЛЮЧИ "./м.basil"', "м")

    def test_nested_paths_start_at_the_importing_file(self):
        self.write("тека/а.basil", 'ПІДКЛЮЧИ "б.basil"\nПІДКЛЮЧИ "../в.basil"')
        self.write("тека/б.basil", 'ДРУКУЙ("б")')
        self.write("в.basil", 'ДРУКУЙ("в")')
        self.write("г.basil", 'ДРУКУЙ("г")')
        self.assert_prints('ПІДКЛЮЧИ "тека/а.basil"\nПІДКЛЮЧИ "г.basil"', "б", "в", "г")

    def test_cycles_are_skipped(self):
        self.write("а.basil", 'ПІДКЛЮЧИ "б.basil"\nДРУКУЙ("а")')
        self.write("б.basil", 'ПІДКЛЮЧИ "а.basil"\nПІДКЛЮЧИ "головна.basil"\nДРУКУЙ("б")')
        self.write("сама.basil", 'ПІДКЛЮЧИ "сама.basil"\nДРУКУЙ("сама")')
        self.assert_prints(
            'ПІДКЛЮЧИ "а.basil"\nПІДКЛЮЧИ "сама.basil"\nДРУКУЙ("головна")',
            "б",
            "а",
            "сама",
            "головна",
        )

    def test_missing_file(self):
        error = self.run_main('ПІДКЛЮЧИ "нема.basil"')[1]
        self.assertIn("нема.basil: не вдалося відкрити файл", error.details)
        self.assertEqual((error.pos_start.ln, error.pos_start.col), (0, 9))

    def test_file_that_is_not_utf8(self):
        (self.folder / "м.basil").write_bytes("ДРУКУЙ(1)".encode("cp1251"))
        error = self.run_main('ПІДКЛЮЧИ "м.basil"')[1]
        self.assertIn("не в кодуванні UTF-8", error.details)

    def test_errors_name_the_imported_file(self):
        for source in ("1\n)", "1\n1 / 0"):
            with self.subTest(source):
                self.write("м.basil", source)
                message = self.run_main('ПІДКЛЮЧИ "м.basil"')[1].as_string()
                self.assertIn("м.basil, рядок 2", message)

    def test_a_broken_file_can_be_imported_again(self):
        path = self.write("м.basil", ")")
        interpreter = Interpreter()
        main = str(self.folder / "головна.basil")
        self.assertIsNotNone(interpreter.run_source(main, 'ПІДКЛЮЧИ "м.basil"'))
        Path(path).write_text("ЗМІННА х = 1", encoding="utf-8")
        self.assertIsNone(interpreter.run_source(main, 'ПІДКЛЮЧИ "м.basil"\nх'))

    def test_only_at_the_top_level(self):
        for source in (
            'ЯКЩО 1 ТОДІ ПІДКЛЮЧИ "м.basil"',
            'ЯКЩО 1 ТОДІ\n ПІДКЛЮЧИ "м.basil"\nКІНЕЦЬ',
            'ЯКЩО 0 ТОДІ 1 ІНАКШЕ ПІДКЛЮЧИ "м.basil"',
            'ПОКИ 0 ТОДІ ПІДКЛЮЧИ "м.basil"',
            'ДЛЯ і = 0 ДО 1 ТОДІ\n ПІДКЛЮЧИ "м.basil"\nКІНЕЦЬ',
            'ФУНКЦІЯ ф()\n ПІДКЛЮЧИ "м.basil"\nКІНЕЦЬ',
        ):
            with self.subTest(source):
                error = parse("<тест>", source)[1]
                self.assertIn("лише на верхньому рівні", error.details)

    def test_the_path_is_a_string_literal(self):
        for source in ("ПІДКЛЮЧИ", "ПІДКЛЮЧИ шлях", 'ПІДКЛЮЧИ ("м.basil")'):
            with self.subTest(source):
                error = parse("<тест>", source)[1]
                self.assertIn("Очікується шлях у лапках", error.details)


if __name__ == "__main__":
    unittest.main()
