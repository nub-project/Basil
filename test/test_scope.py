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


if __name__ == "__main__":
    unittest.main()
