import unittest

from .test_words import WordsTestCase, run

# One sample of each type of value.
SAMPLES = {
    "ціле": "2",
    "дійсне": "2.5",
    "логічне": "ПРАВДА",
    "рядок": '"а"',
    "список": "[1]",
    "функція": "ДРУКУЙ",
    "нічого": "НІЧОГО",
}
NUMBERS = {"ціле", "дійсне", "логічне"}
INTEGERS = {"ціле", "логічне"}
NUMBER_PAIRS = {(left, right) for left in NUMBERS for right in NUMBERS}
ORDERED = NUMBER_PAIRS | {("рядок", "рядок")}
ALLOWED = {
    "+": NUMBER_PAIRS
    | {("рядок", "рядок")}
    | {("список", right) for right in SAMPLES},
    "-": NUMBER_PAIRS,
    "*": NUMBER_PAIRS
    | {("рядок", right) for right in INTEGERS}
    | {(left, "рядок") for left in INTEGERS},
    "/": NUMBER_PAIRS,
    "%": NUMBER_PAIRS,
    "^": NUMBER_PAIRS,
    "<": ORDERED,
    ">": ORDERED,
    "<=": ORDERED,
    ">=": ORDERED,
    "==": {(left, right) for left in SAMPLES for right in SAMPLES},
    "!=": {(left, right) for left in SAMPLES for right in SAMPLES},
}


class ValuesTestCase(WordsTestCase):
    def assert_values(self, *cases):
        for expression, printed in cases:
            with self.subTest(expression):
                self.assert_prints(f"ДРУКУЙ({expression})", printed)

    def assert_rejected(self, source, details="Невірний оператор"):
        error = run(source)[1]
        self.assertIsNotNone(error, source)
        self.assertEqual(error.details, details)
        self.assertIn("рядок 1", error.as_string())


class TypeTableTest(ValuesTestCase):
    def test_binary_operators(self):
        for op, allowed in ALLOWED.items():
            for left, first in SAMPLES.items():
                # '/' still reads an element of a list until there is indexing.
                if op == "/" and left == "список":
                    continue
                for right, second in SAMPLES.items():
                    source = f"ЗМІННА х = {first} {op} {second}"
                    with self.subTest(source):
                        if (left, right) in allowed:
                            self.assert_prints(source)
                        else:
                            self.assert_rejected(source)

    def test_unary_signs_take_numbers_only(self):
        for name, sample in SAMPLES.items():
            for op in "+-":
                source = f"ЗМІННА х = {op}{sample}"
                with self.subTest(source):
                    if name in NUMBERS:
                        self.assert_prints(source)
                    else:
                        self.assert_rejected(source)


class BooleanTest(ValuesTestCase):
    def test_printing(self):
        self.assert_values(
            ("ПРАВДА", "ПРАВДА"),
            ("НЕПРАВДА", "НЕПРАВДА"),
            ("НІЧОГО", "НІЧОГО"),
            ("[ПРАВДА, НІЧОГО]", "ПРАВДА, НІЧОГО"),
            ("РЯДОК(1 < 2)", "ПРАВДА"),
            ("1 == 2", "НЕПРАВДА"),
            ("ЧИ_РЯДОК(1)", "НЕПРАВДА"),
        )

    def test_they_count_as_one_and_zero(self):
        self.assert_values(
            ("ПРАВДА + ПРАВДА", "2"),
            ("-ПРАВДА", "-1"),
            ("+НЕПРАВДА", "0"),
            ('"аб" * ПРАВДА', "аб"),
            ("ПРАВДА == 1", "ПРАВДА"),
            ("НЕПРАВДА == 0.0", "ПРАВДА"),
            ("НЕПРАВДА < ПРАВДА", "ПРАВДА"),
            ("ЧИ_ЧИСЛО(ПРАВДА)", "ПРАВДА"),
            ("ЦІЛЕ(ПРАВДА)", "1"),
        )
        self.assert_prints("ДЛЯ і = НЕПРАВДА ДО 2 ТОДІ ДРУКУЙ(і)", "0", "1")

    def test_nothing_is_not_a_number(self):
        self.assert_values(
            ("ЧИ_ЧИСЛО(НІЧОГО)", "НЕПРАВДА"),
            ("НІЧОГО == 0", "НЕПРАВДА"),
            ("ДОДАЙ([], 1)", "НІЧОГО"),
        )

    def test_truthiness(self):
        falsy = ("НЕПРАВДА", "НІЧОГО", "0", "0.0", '""', "[]")
        truthy = ("ПРАВДА", "-1", "0.5", '" "', "[0]", "ДРУКУЙ", "ФУНКЦІЯ() -> 0")
        for values, printed in ((falsy, "ні"), (truthy, "так")):
            for value in values:
                with self.subTest(value):
                    self.assert_prints(
                        f'ЯКЩО {value} ТОДІ ДРУКУЙ("так") ІНАКШЕ ДРУКУЙ("ні")', printed
                    )
                    negated = "ПРАВДА" if printed == "ні" else "НЕПРАВДА"
                    self.assert_prints(f"ДРУКУЙ(НЕ {value})", negated)


class LogicTest(ValuesTestCase):
    def test_one_of_the_operands_is_returned(self):
        self.assert_values(
            ("2 ТА 3", "3"),
            ('"" ТА 3', ""),
            ("2 АБО 3", "2"),
            ('"" АБО "а"', "а"),
            ("НІЧОГО АБО []", ""),
        )

    def test_the_right_operand_runs_only_when_needed(self):
        self.assert_values(("0 ТА 1 / 0", "0"), ("1 АБО 1 / 0", "1"))
        source = """
ФУНКЦІЯ ф(х)
    ДРУКУЙ(х)
    ПОВЕРНИ х
КІНЕЦЬ
ЗМІННА а = ф(0) ТА ф(1)
ЗМІННА б = ф(2) АБО ф(3)
ЗМІННА в = ф(4) ТА ф(5)
"""
        self.assert_prints(source, "0", "2", "4", "5")

    def test_precedence(self):
        self.assert_values(
            ("1 АБО 0 ТА 0", "1"),
            ("НЕ 0 ТА 0", "0"),
            ("НЕ 1 == 2", "ПРАВДА"),
            ("НЕ НЕ 5", "ПРАВДА"),
            ("1 + 1 == 2", "ПРАВДА"),
            ("3 > 2 > 1", "НЕПРАВДА"),
            ("2 + 3 * 4 % 5", "4"),
            ("-2 ^ 2", "-4"),
            ("2 ^ 3 ^ 2", "512"),
        )


class OperatorTest(ValuesTestCase):
    def test_remainder_is_the_one_of_python(self):
        self.assert_values(("-7 % 3", "2"), ("7 % -3", "-2"), ("5.5 % 2", "1.5"))
        self.assert_rejected("1 % 0", "Ділення на нуль")

    def test_strings(self):
        self.assert_values(
            ('"а" + "б"', "аб"),
            ('3 * "а"', "ааа"),
            ('"а" < "б"', "ПРАВДА"),
            ('"аб" <= "а"', "НЕПРАВДА"),
            ('"б" >= "б"', "ПРАВДА"),
        )
        self.assert_rejected('"а" * 2.0')
        self.assert_rejected('2.0 * "а"')

    def test_adding_to_a_list_leaves_it_unchanged(self):
        source = """
ЗМІННА а = [1]
ЗМІННА б = а + [2]
ДРУКУЙ(ДОВЖИНА(а))
ДРУКУЙ(б == [1, [2]])
ДОДАЙ(а, 3)
ДРУКУЙ(а)
ДРУКУЙ(ДОВЖИНА(б))
"""
        self.assert_prints(source, "1", "ПРАВДА", "1, 3", "2")

    def test_lists_have_no_subtraction_or_multiplication(self):
        self.assert_rejected("[1] - 0")
        self.assert_rejected("[1] * [2]")

    def test_equality(self):
        self.assert_values(
            ("1 == 1.0", "ПРАВДА"),
            ('1 == "1"', "НЕПРАВДА"),
            ('"" != НЕПРАВДА', "ПРАВДА"),
            ("НІЧОГО == НІЧОГО", "ПРАВДА"),
            ("[1, [ПРАВДА]] == [1.0, [1]]", "ПРАВДА"),
            ("[1, 2] == [1]", "НЕПРАВДА"),
            ("[1] != [2]", "ПРАВДА"),
            ('[] == ""', "НЕПРАВДА"),
            ("ДРУКУЙ == ДРУКУЙ", "ПРАВДА"),
            ("ДРУКУЙ == РЯДОК", "НЕПРАВДА"),
        )

    def test_a_function_equals_only_itself(self):
        source = """
ФУНКЦІЯ зробити() -> ФУНКЦІЯ() -> 1
ЗМІННА а = зробити()
ЗМІННА б = а
ДРУКУЙ(а == б)
ДРУКУЙ([а] == [б])
ДРУКУЙ(а == зробити())
"""
        self.assert_prints(source, "ПРАВДА", "ПРАВДА", "НЕПРАВДА")


if __name__ == "__main__":
    unittest.main()
