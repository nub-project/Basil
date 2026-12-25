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
