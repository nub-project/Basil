from src.basil.interpreter import parse

from .test_cli import basil
from .test_words import WordsTestCase, run


class LexicalScopeTest(WordsTestCase):
    def test_a_function_does_not_see_the_locals_of_its_caller(self):
        source = """
ЗМІННА х = "зовнішня"
ФУНКЦІЯ читай() -> х
ФУНКЦІЯ виклич(ф)
    ЗМІННА х = "викликача"
    ПОВЕРНИ ф()
КІНЕЦЬ
ДРУКУЙ(виклич(читай))
"""
        self.assert_prints(source, "зовнішня")

    def test_a_name_known_only_to_the_caller_is_undefined(self):
        source = """
ФУНКЦІЯ читай() -> х
ФУНКЦІЯ виклич()
    ЗМІННА х = 1
    ПОВЕРНИ читай()
КІНЕЦЬ
виклич()
"""
        self.assert_fails(source, "'х' не було визначено")

    def test_an_error_in_a_closure_shows_the_chain_of_calls(self):
        source = """
ФУНКЦІЯ фабрика() -> ФУНКЦІЯ() -> 1 / 0
ЗМІННА ф = фабрика()
ФУНКЦІЯ виклич() -> ф()
виклич()
"""
        report = run(source)[1].as_string()
        self.assertIn("у <програма>", report)
        self.assertIn("у виклич", report)
        self.assertIn("у <анонімний>", report)


class ClosureTest(WordsTestCase):
    def test_a_closure_keeps_its_state(self):
        source = """
ФУНКЦІЯ лічильник()
    ЗМІННА н = [0]
    ФУНКЦІЯ крок()
        ДОДАЙ(н, 1)
        ПОВЕРНИ ДОВЖИНА(н) - 1
    КІНЕЦЬ
    ПОВЕРНИ крок
КІНЕЦЬ
ЗМІННА перший = лічильник()
ЗМІННА другий = лічильник()
ДРУКУЙ(перший())
ДРУКУЙ(перший())
ДРУКУЙ(другий())
"""
        self.assert_prints(source, "1", "2", "1")

    def test_a_closure_holds_the_variable_and_not_a_copy(self):
        source = """
ЗМІННА х = 1
ФУНКЦІЯ читай() -> х
ЗМІННА х = 2
ДРУКУЙ(читай())
ДЛЯ і = 0 ДО 3 ТОДІ
    ЯКЩО і == 0 ТОДІ ЗМІННА перша = ФУНКЦІЯ() -> і
КІНЕЦЬ
ДРУКУЙ(перша())
"""
        self.assert_prints(source, "2", "2")


class DeclarationTest(WordsTestCase):
    def test_a_function_declares_its_own_variables(self):
        source = """
ЗМІННА х = 1
ЗМІННА і = 1
ФУНКЦІЯ г() -> 1
ФУНКЦІЯ ф()
    ЗМІННА х = х + 1
    ДЛЯ і = 0 ДО 9 ТОДІ НІЧОГО
    ФУНКЦІЯ г() -> 2
    ДРУКУЙ(х)
КІНЕЦЬ
ф()
ДРУКУЙ(х)
ДРУКУЙ(і)
ДРУКУЙ(г())
"""
        self.assert_prints(source, "2", "1", "1", "1")

    def test_conditions_and_loops_open_no_scope(self):
        source = """
ЯКЩО ПРАВДА ТОДІ
    ЗМІННА а = 1
КІНЕЦЬ
ДЛЯ і = 0 ДО 1 ТОДІ
    ЗМІННА б = 2
КІНЕЦЬ
ЗМІННА далі = ПРАВДА
ПОКИ далі ТОДІ
    ЗМІННА в = 3
    ЗМІННА далі = НЕПРАВДА
КІНЕЦЬ
ДРУКУЙ([а, б, в, і])
"""
        self.assert_prints(source, "1, 2, 3, 0")


class AssignmentTest(WordsTestCase):
    def test_a_function_changes_an_outer_variable(self):
        source = """
ЗМІННА х = 1
ФУНКЦІЯ ф()
    ФУНКЦІЯ г()
        х = х + 1
    КІНЕЦЬ
    г()
    г()
КІНЕЦЬ
ф()
ДРУКУЙ(х)
"""
        self.assert_prints(source, "3")

    def test_the_nearest_variable_is_changed(self):
        source = """
ЗМІННА х = 1
ФУНКЦІЯ ф(х)
    х = х + 1
    ПОВЕРНИ х
КІНЕЦЬ
ДРУКУЙ(ф(5))
ДРУКУЙ(х)
ЯКЩО х ТОДІ х = 2
ДРУКУЙ(х)
"""
        self.assert_prints(source, "6", "1", "2")

    def test_a_closure_changes_its_variable(self):
        source = """
ФУНКЦІЯ лічильник()
    ЗМІННА н = 0
    ФУНКЦІЯ крок()
        н = н + 1
        ПОВЕРНИ н
    КІНЕЦЬ
    ПОВЕРНИ крок
КІНЕЦЬ
ЗМІННА перший = лічильник()
ЗМІННА другий = лічильник()
ДРУКУЙ(перший())
ДРУКУЙ(перший())
ДРУКУЙ(другий())
"""
        self.assert_prints(source, "1", "2", "1")

    def test_an_undeclared_name_cannot_be_assigned(self):
        for source in ("х = 1", "ФУНКЦІЯ ф()\n х = 1\nКІНЕЦЬ\nф()"):
            with self.subTest(source):
                self.assert_fails(source, "'х' не оголошено")

    def test_a_built_in_is_shadowed_only_by_a_declaration(self):
        self.assert_fails("ДРУКУЙ = 5", "'ДРУКУЙ' не оголошено")
        self.assert_fails("ПІ = 3", "'ПІ' не оголошено")
        self.assert_prints("ЗМІННА ПІ = 3\nПІ = 4\nДРУКУЙ(ПІ)", "4")

    def test_declaration_and_assignment_are_not_expressions(self):
        for source in (
            "ДРУКУЙ(ЗМІННА х = 1)",
            "ДРУКУЙ(х = 1)",
            "ЗМІННА а = ЗМІННА б = 1",
            "а = б = 1",
            "(х = 1)",
            "ФУНКЦІЯ() -> х = 1",
        ):
            with self.subTest(source):
                self.assertIsNotNone(parse("<тест>", source)[1])

    def test_the_interactive_mode_prints_neither(self):
        result = basil(stdin="ЗМІННА х = 1\nх = 5\nх\n")
        self.assertEqual(result.stderr, "")
        self.assertEqual(result.stdout.count("5"), 1)
        self.assertNotIn("1", result.stdout)


if __name__ == "__main__":
    unittest.main()
