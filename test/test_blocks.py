import tempfile
import unittest
from pathlib import Path

from test.test_cli import basil

PASSING = """\
ЗМІННА лічильник = 0

ФУНКЦІЯ збільш()
    лічильник = лічильник + 1
КІНЕЦЬ

ТЕСТ "додає числа" ТОДІ
    ПЕРЕКОНАЙСЯ 2 + 2 == 4
КІНЕЦЬ

ТЕСТ "тести не ділять стан" ТОДІ
    збільш()
    ПЕРЕКОНАЙСЯ лічильник == 1
КІНЕЦЬ

ТЕСТ "і цей теж" ТОДІ
    збільш()
    ПЕРЕКОНАЙСЯ лічильник == 1
КІНЕЦЬ
"""


class BlocksTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name) / "тека з пробілом"
        self.folder.mkdir()

    def write(self, name, source):
        path = self.folder / name
        path.parent.mkdir(exist_ok=True)
        path.write_text(source, encoding="utf-8")
        return str(path)

    def run_tests(self, *args, **kwargs):
        return basil("test", *args, cwd=self.folder, **kwargs)

    def assert_output(self, result, code, *lines):
        self.assertEqual(
            (result.returncode, result.stdout.splitlines()),
            (code, list(lines)),
            result.stderr,
        )
        self.assertNotIn("Traceback", result.stderr)

    def test_every_test_passes_in_its_own_process(self):
        self.write("а.test.basil", PASSING)
        self.assert_output(
            self.run_tests(),
            0,
            "PASS додає числа",
            "PASS тести не ділять стан",
            "PASS і цей теж",
            "3 пройдено, 0 провалено",
        )

    def test_failures_explain_themselves(self):
        self.write(
            "а.test.basil",
            'ТЕСТ "рівність" ТОДІ\n'
            '    ПЕРЕКОНАЙСЯ "а\\nб" == [1, ПРАВДА]\n'
            "КІНЕЦЬ\n"
            'ТЕСТ "з повідомленням" ТОДІ ПЕРЕКОНАЙСЯ 1 == 2, "мало"\n'
            'ТЕСТ "умова" ТОДІ ПЕРЕКОНАЙСЯ 1 > 2\n'
            'ТЕСТ "помилка" ТОДІ\n'
            "    1 / 0\n"
            "КІНЕЦЬ\n"
            'ТЕСТ "далі працює" ТОДІ ПЕРЕКОНАЙСЯ ПРАВДА\n',
        )
        self.assert_output(
            self.run_tests(),
            1,
            "FAIL рівність: рядок 2: Перевірка не пройшла: "
            'ліворуч "а\\nб", праворуч [1, ПРАВДА]',
            "FAIL з повідомленням: рядок 4: Перевірка не пройшла: мало "
            "(ліворуч 1, праворуч 2)",
            "FAIL умова: рядок 5: Перевірка не пройшла",
            "FAIL помилка: рядок 7: Ділення на нуль",
            "PASS далі працює",
            "1 пройдено, 4 провалено",
        )

    def test_each_side_is_evaluated_once(self):
        self.write(
            "а.test.basil",
            "ФУНКЦІЯ раз(х)\n    ДРУКУЙ(х)\n    ПОВЕРНИ х\nКІНЕЦЬ\n"
            'ТЕСТ "а" ТОДІ ПЕРЕКОНАЙСЯ раз(1) == раз(2)\n',
        )
        self.assert_output(
            self.run_tests(),
            1,
            "1",
            "2",
            "FAIL а: рядок 5: Перевірка не пройшла: ліворуч 1, праворуч 2",
            "0 пройдено, 1 провалено",
        )

    def test_error_in_an_imported_file(self):
        self.write("мод.basil", "ФУНКЦІЯ перевір(х)\n    ПЕРЕКОНАЙСЯ х == 1\nКІНЕЦЬ\n")
        self.write(
            "а.test.basil", 'ПІДКЛЮЧИ "мод.basil"\nТЕСТ "а" ТОДІ перевір(2)\n'
        )
        self.assert_output(
            self.run_tests(),
            1,
            "FAIL а: мод.basil, рядок 2: Перевірка не пройшла: ліворуч 2, праворуч 1",
            "0 пройдено, 1 провалено",
        )

    def test_paths_and_filter(self):
        self.write("а.test.basil", 'ТЕСТ "перший" ТОДІ ДРУКУЙ(1)\n')
        nested = self.write("тека/б.test.basil", 'ТЕСТ "другий" ТОДІ ДРУКУЙ(2)\n')
        self.write("звичайний.basil", 'ДРУКУЙ("ні")\n')
        both = ["1", "PASS перший", "2", "PASS другий", "2 пройдено, 0 провалено"]
        second = ["2", "PASS другий", "1 пройдено, 0 провалено"]
        self.assert_output(self.run_tests(), 0, *both)
        self.assert_output(self.run_tests(nested), 0, *second)
        self.assert_output(self.run_tests("тека"), 0, *second)
        self.assert_output(self.run_tests("--filter", "руг"), 0, *second)
        self.assert_output(
            self.run_tests("--filter", "нема"), 0, "0 пройдено, 0 провалено"
        )

    def test_no_tests_is_not_an_error(self):
        self.assert_output(self.run_tests(), 0, "0 пройдено, 0 провалено")

    def test_wrong_calls(self):
        self.write("звичайний.basil", "")
        for args in (["--filter"], ["--нема"], ["нема"], ["звичайний.basil"]):
            with self.subTest(args=args):
                result = self.run_tests(*args)
                self.assert_output(result, 2)
                self.assertIn("спробуйте basil --help", result.stderr)

    def test_broken_file_does_not_stop_the_others(self):
        self.write("а.test.basil", 'ТЕСТ "а" ТОДІ\n')
        self.write("б.test.basil", 'ТЕСТ "б" ТОДІ ДРУКУЙ(1)\n')
        result = self.run_tests()
        self.assert_output(
            result,
            1,
            f"FAIL .{Path('/')}а.test.basil: файл має синтаксичну помилку",
            "1",
            "PASS б",
            "1 пройдено, 1 провалено",
        )
        self.assertIn("не закрито", result.stderr)

    def test_block_rules(self):
        cases = {
            'ЯКЩО ПРАВДА ТОДІ\nТЕСТ "а" ТОДІ ДРУКУЙ(1)\nКІНЕЦЬ\n': "верхньому рівні",
            'ТЕСТ "а" ТОДІ ДРУКУЙ(1)\nТЕСТ "а" ТОДІ ДРУКУЙ(1)\n': "уже є",
            "ТЕСТ а ТОДІ ДРУКУЙ(1)\n": "назва тесту в лапках",
            "ЗМІННА ТЕСТ = 1\n": "Очікується ім'я",
            'ТЕСТ "а" ТОДІ ПОВЕРНИ 1\n': "лише у функції",
        }
        for source, message in cases.items():
            with self.subTest(source=source):
                result = basil("--check", self.write("а.test.basil", source))
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)

    def test_word_is_an_ordinary_name_elsewhere(self):
        path = self.write("а.basil", "ЗМІННА ТЕСТ = 1\nДРУКУЙ(ТЕСТ)\n")
        self.assert_output(basil(path), 0, "1")

    def test_a_test_file_is_not_run_directly(self):
        path = self.write("а.test.basil", 'ДРУКУЙ("ні")\n')
        result = basil(path)
        self.assert_output(result, 2)
        self.assertIn("basil test", result.stderr)

    def test_a_test_file_is_not_imported(self):
        self.write("а.test.basil", 'ДРУКУЙ("ні")\n')
        for source, kwargs in (
            (self.write("б.basil", 'ПІДКЛЮЧИ "а.test.basil"\n'), {}),
            (None, {"stdin": 'ПІДКЛЮЧИ "а.test.basil"\n', "cwd": self.folder}),
        ):
            with self.subTest(source=source):
                result = basil(*filter(None, [source]), **kwargs)
                self.assertNotIn("ні\n", result.stdout)
                self.assertIn("Тестовий файл не можна підключати", result.stderr)

    def test_format_keeps_blocks(self):
        path = self.write("а.test.basil", 'ТЕСТ   "а"  ТОДІ\nПЕРЕКОНАЙСЯ 1\nКІНЕЦЬ\n')
        self.assertEqual(basil("format", path).returncode, 0)
        self.assertEqual(
            Path(path).read_text(encoding="utf-8"),
            'ТЕСТ "а" ТОДІ\n    ПЕРЕКОНАЙСЯ 1\nКІНЕЦЬ\n',
        )


if __name__ == "__main__":
    unittest.main()
