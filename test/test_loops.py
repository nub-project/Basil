from .test_words import WordsTestCase


class IndexTest(WordsTestCase):
    def test_lists_and_strings_are_read_from_either_end(self):
        source = """
ЗМІННА с = [10, 20, 30]
ДРУКУЙ(с[0])
ДРУКУЙ(с[2])
ДРУКУЙ(с[-1])
ДРУКУЙ(с[-3])
ДРУКУЙ("мова"[0])
ДРУКУЙ("мова"[-1])
ДРУКУЙ(с[ПРАВДА])
"""
        self.assert_prints(source, "10", "30", "30", "10", "м", "а", "20")

    def test_indexes_and_calls_chain(self):
        source = """
ФУНКЦІЯ пара() -> [[1, 2], "аб"]
ЗМІННА ф = [ФУНКЦІЯ(х) -> х + 1]
ДРУКУЙ(пара()[0][1])
ДРУКУЙ(пара()[1][1])
ДРУКУЙ(ф[0](1))
ДРУКУЙ([5, 6][1] ^ 2)
"""
        self.assert_prints(source, "2", "б", "2", "36")

    def test_an_inner_list_is_shared(self):
        source = "ЗМІННА с = [[1]]\nДОДАЙ(с[0], 2)\nДРУКУЙ(ДОВЖИНА(с[0]))"
        self.assert_prints(source, "2")

    def test_a_wrong_index_is_an_error(self):
        for source, details in (
            ("[1, 2][2]", "довжина дорівнює 2"),
            ("[1, 2][-3]", "довжина дорівнює 2"),
            ('"аб"[2]', "довжина дорівнює 2"),
            ("[][0]", "довжина дорівнює 0"),
            ("[1][10 ^ 30]", "за межами"),
            ("[1, 2][4 / 2]", "цілим числом"),
            ('[1]["0"]', "цілим числом"),
            ("[1][НІЧОГО]", "цілим числом"),
            ("5[0]", "лише список або рядок"),
            ("НІЧОГО[0]", "лише список або рядок"),
        ):
            with self.subTest(source):
                self.assert_fails(source, details)

    def test_the_division_of_a_list_is_gone(self):
        self.assert_fails("[1] / 0", "Невірний оператор")

    def test_there_is_no_assignment_by_index(self):
        self.assert_fails("ЗМІННА с = [1]\nс[0] = 2", "а не '='")


class ForEachTest(WordsTestCase):
    def test_elements_of_a_list_and_characters_of_a_string(self):
        source = """
ДЛЯ х СЕРЕД [1, "два", [3]] ТОДІ
    ДРУКУЙ(х)
КІНЕЦЬ
ДЛЯ с СЕРЕД "аб" ТОДІ ДРУКУЙ(с + с)
ДРУКУЙ(х)
"""
        self.assert_prints(source, "1", "два", "3", "аа", "бб", "3")

    def test_nothing_to_go_through(self):
        source = """
ДЛЯ х СЕРЕД [] ТОДІ ДРУКУЙ(х)
ДЛЯ х СЕРЕД "" ТОДІ ДРУКУЙ(х)
ДРУКУЙ("кінець")
"""
        self.assert_prints(source, "кінець")

    def test_only_lists_and_strings_can_be_gone_through(self):
        for value in ("5", "НІЧОГО", "ДРУКУЙ"):
            with self.subTest(value):
                source = f"ДЛЯ х СЕРЕД {value} ТОДІ х"
                self.assert_fails(source, "лише список або рядок")


class LoopControlTest(WordsTestCase):
    def test_break_and_continue_in_every_loop(self):
        for header in (
            "ДЛЯ х = 1 ДО 10 ТОДІ",
            "ДЛЯ х СЕРЕД [1, 2, 3, 4, 5] ТОДІ",
            'ДЛЯ с СЕРЕД "12345" ТОДІ\n ЗМІННА х = ЦІЛЕ(с)',
            "ЗМІННА н = 0\nПОКИ н < 10 ТОДІ\n н = н + 1\n ЗМІННА х = н",
        ):
            with self.subTest(header):
                source = f"""
{header}
    ЯКЩО х == 2 ТОДІ ДАЛІ
    ЯКЩО х == 4 ТОДІ ПЕРЕРВИ
    ДРУКУЙ(х)
КІНЕЦЬ
ДРУКУЙ("після")
"""
                self.assert_prints(source, "1", "3", "після")

    def test_break_leaves_only_the_inner_loop(self):
        source = """
ДЛЯ а СЕРЕД "аб" ТОДІ
    ДЛЯ б СЕРЕД [1, 2] ТОДІ
        ЯКЩО б == 2 ТОДІ ПЕРЕРВИ
        ДРУКУЙ(а + РЯДОК(б))
    КІНЕЦЬ
КІНЕЦЬ
"""
        self.assert_prints(source, "а1", "б1")

    def test_return_leaves_the_loop_and_the_function(self):
        source = """
ФУНКЦІЯ перший(с)
    ДЛЯ х СЕРЕД с ТОДІ ПОВЕРНИ х
КІНЕЦЬ
ДРУКУЙ(перший("юг"))
"""
        self.assert_prints(source, "ю")

    def test_a_range_counts_both_ways(self):
        source = """
ДЛЯ і = 3 ДО 0 КРОК -1 ТОДІ ДРУКУЙ(і)
ДЛЯ і = 0 ДО 1 КРОК 0.5 ТОДІ ДРУКУЙ(і)
"""
        self.assert_prints(source, "3", "2", "1", "0", "0.5")

    def test_a_zero_step_is_an_error(self):
        for bounds in ("0 ДО 3 КРОК 0", "3 ДО 0 КРОК 0.0", "0 ДО 0 КРОК НЕПРАВДА"):
            with self.subTest(bounds):
                self.assert_fails(f"ДЛЯ і = {bounds} ТОДІ і", "Крок циклу")


class AssertTest(WordsTestCase):
    def test_a_true_condition_passes_without_reading_the_message(self):
        source = """
ПЕРЕКОНАЙСЯ 2 + 2 == 4
ПЕРЕКОНАЙСЯ "а", 1 / 0
ФУНКЦІЯ ф(х)
    ЯКЩО х ТОДІ ПЕРЕКОНАЙСЯ х, "повідомлення"
КІНЕЦЬ
ф(1)
ДРУКУЙ("далі")
"""
        self.assert_prints(source, "далі")

    def test_a_false_condition_is_an_error(self):
        for source, details in (
            ("ПЕРЕКОНАЙСЯ 1 == 2", "Перевірка не пройшла"),
            ('ПЕРЕКОНАЙСЯ [], "порожньо"', "Перевірка не пройшла: порожньо"),
            ("ПЕРЕКОНАЙСЯ НЕПРАВДА, 5", "Перевірка не пройшла: 5"),
        ):
            with self.subTest(source):
                self.assert_fails(source, details)

    def test_it_is_a_statement(self):
        self.assert_fails("ЗМІННА х = ПЕРЕКОНАЙСЯ 1", "не має значення")
