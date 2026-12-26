"""The words of the language, as approved in docs/SPEC.md."""

KEYWORDS = frozenset(
    (
        "ЗМІННА",
        "ЯКЩО",
        "А_ЯКЩО",
        "ІНАКШЕ",
        "ТОДІ",
        "КІНЕЦЬ",
        "ДЛЯ",
        "ДО",
        "КРОК",
        "СЕРЕД",
        "ПОКИ",
        "ПЕРЕРВИ",
        "ДАЛІ",
        "ФУНКЦІЯ",
        "ПОВЕРНИ",
        "ТА",
        "АБО",
        "НЕ",
        "ПРАВДА",
        "НЕПРАВДА",
        "НІЧОГО",
        "ПІДКЛЮЧИ",
        "ПЕРЕКОНАЙСЯ",
    )
)

# Built-in functions by their name, each run by BuiltInFunction.execute_<value>.
FUNCTIONS = {
    "ДРУКУЙ": "print",
    "ЗАПИТАЙ": "input",
    "ЦІЛЕ": "int",
    "ДІЙСНЕ": "float",
    "РЯДОК": "str",
    "ДОВЖИНА": "len",
    "ДОДАЙ": "append",
    "ВИЛУЧИ": "pop",
    "РОЗШИР": "extend",
    "ЧИ_ЧИСЛО": "is_number",
    "ЧИ_РЯДОК": "is_string",
    "ЧИ_СПИСОК": "is_list",
    "ЧИ_ФУНКЦІЯ": "is_function",
    "ВИПАДКОВЕ": "random",
}

PI = "ПІ"

# A keyword only in test files.
TEST = "ТЕСТ"
TEST_SUFFIX = ".test.basil"
