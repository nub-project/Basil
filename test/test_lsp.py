import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from src.basil.lsp import BUILTIN_HELP, KEYWORD_HELP
from src.basil.words import FUNCTIONS, KEYWORDS, PI, TEST

ROOT = Path(__file__).resolve().parent.parent

SOURCE = """ПІДКЛЮЧИ "геометрія.basil"

ЗМІННА ліміт = 3
ЗМІННА ліміт = 4

ФУНКЦІЯ лічильник(крок)
    ЗМІННА сума = 0
    ФУНКЦІЯ далі_()
        "🐍"; сума = сума + крок
        ПОВЕРНИ сума + ліміт
    КІНЕЦЬ
    ПОВЕРНИ далі_
КІНЕЦЬ

"🐍"; ДРУКУЙ(лічильник(1)() + площа(2) + квадрат(ПІ))
ЗМІННА подвоїти = ФУНКЦІЯ(а) -> а * 2
ДЛЯ і СЕРЕД [1] ТОДІ ДРУКУЙ(і + подвоїти(і))
ФУНКЦІЯ а(а) -> а
ЗМІННА крок = 1
"""

GEOMETRY = """# модуль
ПІДКЛЮЧИ "фігури.basil"
ФУНКЦІЯ площа(сторона) -> сторона * сторона
"""

SHAPES = """ПІДКЛЮЧИ "геометрія.basil"
"🐍"; ФУНКЦІЯ квадрат(х) -> х ^ 2
"""


def frame(message):
    body = json.dumps({"jsonrpc": "2.0", **message}).encode()
    return b"Content-Length: %d\r\n\r\n%s" % (len(body), body)


def serve(data):
    return subprocess.run(
        [sys.executable, ROOT / "tools" / "basil.py", "lsp"],
        input=data,
        capture_output=True,
        timeout=30,
    )


def talk(messages):
    result = serve(b"".join(map(frame, messages)))
    replies, data = [], result.stdout
    while data:
        header, _, data = data.partition(b"\r\n\r\n")
        length = int(header.split(b":")[1])
        replies.append(json.loads(data[:length]))
        data = data[length:]
    return result, replies


def place(source, needle, within=0):
    """The LSP position of a place inside the first `needle`."""
    before = source[: source.index(needle) + within]
    line = before.rpartition("\n")[2]
    return {
        "line": before.count("\n"),
        "character": len(line.encode("utf-16-le")) // 2,
    }


def span(source, needle, within, length):
    return {
        "start": place(source, needle, within),
        "end": place(source, needle, within + length),
    }


class ServerTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory(prefix="базилік з пробілом ")
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name).resolve()
        self.write("геометрія.basil", GEOMETRY)
        self.write("фігури.basil", SHAPES)
        self.uri = self.file_uri("програма.basil")

    def write(self, name, text):
        (self.directory / name).write_text(text, encoding="utf-8")

    def file_uri(self, name):
        return (self.directory / name).as_uri()

    def ask(self, source, *requests, changes=(), uri=None):
        """Open a document and return its diagnostics and the replies in order."""
        uri = uri or self.uri
        document = {"uri": uri, "text": source}
        messages = [
            {"id": 0, "method": "initialize", "params": {}},
            {"method": "initialized", "params": {}},
            {"method": "textDocument/didOpen", "params": {"textDocument": document}},
        ]
        for text in changes:
            params = {"textDocument": {"uri": uri}, "contentChanges": [{"text": text}]}
            messages.append({"method": "textDocument/didChange", "params": params})
        for number, (method, params) in enumerate(requests, 1):
            params = {"textDocument": {"uri": uri}, **params}
            messages.append({"id": number, "method": method, "params": params})
        messages += [{"id": 99, "method": "shutdown"}, {"method": "exit"}]
        result, replies = talk(messages)
        self.assertEqual((result.returncode, result.stderr), (0, b""))
        published = [r["params"]["diagnostics"] for r in replies if "method" in r]
        answered = {r["id"]: r for r in replies if "id" in r}
        return published, [answered[n] for n in range(1, len(requests) + 1)]

    def at(self, source, method, *positions, **options):
        requests = [(f"textDocument/{method}", {"position": p}) for p in positions]
        _, replies = self.ask(source, *requests, **options)
        return [reply["result"] for reply in replies]

    def assert_definitions(self, source, cases):
        """Each case is (needle, within) of a use and of the declaration."""
        found = self.at(source, "definition", *(place(source, *use) for use, _ in cases))
        for (use, target), result in zip(cases, found):
            with self.subTest(use=use):
                self.assertIsNotNone(result)
                self.assertEqual(result["uri"], self.uri)
                self.assertEqual(result["range"]["start"], place(source, *target))

    def test_capabilities(self):
        result, replies = talk([{"id": 0, "method": "initialize", "params": {}}])
        capabilities = replies[0]["result"]["capabilities"]
        for name in ("Formatting", "Symbol"):
            self.assertTrue(any(name in key for key in capabilities), name)
        self.assertTrue(capabilities["definitionProvider"])
        self.assertTrue(capabilities["hoverProvider"])
        # The input ended without `exit`.
        self.assertEqual(result.returncode, 1)

    def test_broken_framing(self):
        for data in (b"Content-Length: x\r\n\r\n", b"Content-Length: 1\r\n\r\n{"):
            result = serve(data)
            self.assertEqual(result.returncode, 1)
            self.assertNotIn(b"Traceback", result.stderr)

    def test_diagnostics_come_and_go(self):
        source = '"🐍"; ДРУКУЙ(1 1)\n'
        published, _ = self.ask(source, changes=['ДРУКУЙ("🐍")\n'])
        (found,) = published[0]
        self.assertTrue(found["message"].startswith("Невірний синтаксис: "))
        self.assertEqual(found["range"], span(source, "1)", 0, 1))
        self.assertEqual(published[1], [])

    def test_diagnostics_of_the_lexer_and_at_the_end(self):
        for source, needle, within in (
            ('"🐍"; @\n', "@", 0),
            ('"🐍"; ЗМІННА х =', "=", 1),
            ("ПОКИ ПРАВДА ТОДІ\n", "ПОКИ", 0),
        ):
            with self.subTest(source=source):
                published, _ = self.ask(source)
                self.assertEqual(
                    published[0][0]["range"]["start"], place(source, needle, within)
                )

    def test_test_blocks_are_checked_in_test_files_only(self):
        source = 'ТЕСТ "а" ТОДІ\n    ПЕРЕКОНАЙСЯ ПРАВДА\nКІНЕЦЬ\n'
        published, _ = self.ask(source, uri=self.file_uri("а.test.basil"))
        self.assertEqual(published, [[]])
        published, _ = self.ask(source)
        self.assertTrue(published[0])

    def test_program_is_not_run(self):
        published, _ = self.ask('ПЕРЕКОНАЙСЯ НЕПРАВДА\nДРУКУЙ("слід")\n')
        self.assertEqual(published, [[]])

    def test_definition(self):
        self.assert_definitions(
            SOURCE,
            [
                # A closure sees the variables and parameters around it.
                (("сума + крок", 0), ("сума = 0", 0)),
                (("+ крок", 2), ("(крок)", 1)),
                (("+ ліміт", 2), ("ліміт = 3", 0)),
                (("сума = сума", 0), ("сума = 0", 0)),
                (("ПОВЕРНИ далі_", 8), ("далі_()", 0)),
                (("лічильник(1)", 0), ("лічильник(крок)", 0)),
                (("лічильник(крок)", 0), ("лічильник(крок)", 0)),
                (("і + подвоїти", 0), ("і СЕРЕД", 0)),
                (("подвоїти(і)", 0), ("подвоїти =", 0)),
                (("а * 2", 0), ("(а) ->", 1)),
                (("а(а)", 0), ("а(а)", 0)),
                (("-> а\n", 3), ("а(а)", 2)),
            ],
        )

    def test_definition_of_a_local_of_a_test(self):
        source = 'ЗМІННА х = 1\nТЕСТ "а" ТОДІ\n    ЗМІННА х = 2\n    ДРУКУЙ(х)\nКІНЕЦЬ\n'
        self.uri = self.file_uri("а.test.basil")
        self.assert_definitions(source, [(("(х)", 1), ("х = 2", 0))])

    def test_definition_in_imported_files(self):
        found = self.at(
            SOURCE,
            "definition",
            place(SOURCE, "площа(2)"),
            place(SOURCE, "квадрат(ПІ)"),
            place(SOURCE, '"геометрія.basil"', 3),
        )
        self.assertEqual(
            found[0],
            {
                "uri": self.file_uri("геометрія.basil"),
                "range": span(GEOMETRY, "площа", 0, 5),
            },
        )
        self.assertEqual(
            found[1],
            {
                "uri": self.file_uri("фігури.basil"),
                "range": span(SHAPES, "квадрат", 0, 7),
            },
        )
        self.assertEqual(found[2]["uri"], self.file_uri("геометрія.basil"))
        self.assertEqual(found[2]["range"]["start"], {"line": 0, "character": 0})

    def test_nothing_to_define(self):
        source = 'ПІДКЛЮЧИ "немає.basil"\nДРУКУЙ(невідоме + "текст")\n'
        positions = [
            place(source, needle)
            for needle in ('"немає', "ДРУКУЙ", "невідоме", '"текст', " +")
        ]
        positions.append({"line": 40, "character": 0})
        self.assertEqual(self.at(source, "definition", *positions), [None] * 6)

    def test_definition_stays_after_a_syntax_error(self):
        source = 'ЗМІННА х = 1\n"🐍"; ДРУКУЙ(х)\n'
        (found,) = self.at(
            source, "definition", place(source, "(х)", 1), changes=[source + '("\n']
        )
        self.assertEqual(found["range"], span(source, "х = 1", 0, 1))

    def test_renamed_declaration_in_an_outdated_tree(self):
        source, renamed = "ФУНКЦІЯ а() -> 1\n", "ФУНКЦІЯ б( -> 1\n"
        for method in ("definition", "hover"):
            position = place(renamed, "б")
            found = self.at(source, method, position, changes=[renamed])
            self.assertEqual(found, [None], method)

    def test_hover(self):
        needles = ("лічильник(1)", "подвоїти(і)", "ДРУКУЙ", "ПОВЕРНИ", "ліміт = 3")
        positions = [place(SOURCE, needle) for needle in needles]
        found = self.at(SOURCE, "hover", *positions)
        values = [result and result["contents"]["value"] for result in found]
        self.assertEqual(values[0], "```basil\nФУНКЦІЯ лічильник(крок)\n```")
        self.assertEqual(values[1], "```basil\nФУНКЦІЯ подвоїти(а)\n```")
        self.assertIn("ДРУКУЙ(х)", values[2])
        self.assertIn("ПОВЕРНИ", values[3])
        self.assertIsNone(values[4])
        self.assertEqual(found[2]["range"], span(SOURCE, "ДРУКУЙ", 0, 6))

    def test_own_name_hides_the_builtin(self):
        source = "ЗМІННА ДРУКУЙ = 1\nДРУКУЙ\n"
        found = self.at(source, "hover", {"line": 1, "character": 0})
        self.assertEqual(found, [None])

    def test_every_word_has_help(self):
        self.assertEqual(set(KEYWORD_HELP), KEYWORDS | {TEST})
        self.assertEqual(set(BUILTIN_HELP), set(FUNCTIONS) | {PI})

    def test_symbols(self):
        _, (reply,) = self.ask(SOURCE, ("textDocument/documentSymbol", {}))
        found = reply["result"]
        self.assertEqual(
            [s["name"] for s in found],
            ["ліміт", "лічильник", "подвоїти", "а", "крок"],
        )
        (inner,) = found[1]["children"]
        self.assertEqual(inner["name"], "далі_")
        self.assertEqual(found[1]["range"]["start"], place(SOURCE, "ФУНКЦІЯ лічильник"))
        self.assertEqual(found[1]["range"]["end"], place(SOURCE, "КІНЕЦЬ\n\n", 6))
        self.assertEqual(
            found[1]["selectionRange"], span(SOURCE, "лічильник", 0, len("лічильник"))
        )

    def test_symbols_of_tests_while_the_text_is_broken(self):
        source = '"🐍"; ТЕСТ "" ТОДІ ПЕРЕКОНАЙСЯ ПРАВДА\n'
        _, (reply,) = self.ask(
            source,
            ("textDocument/documentSymbol", {}),
            changes=["(\n" + source],
            uri=self.file_uri("а.test.basil"),
        )
        (found,) = reply["result"]
        self.assertEqual(found["name"], "ТЕСТ")
        self.assertEqual(found["range"]["start"], place(source, "ТЕСТ"))
        self.assertEqual(found["range"]["end"], place(source, "ПРАВДА", 6))

    def test_formatting(self):
        self.write(".editorconfig", "[*.basil]\nindent_size = 2\n")
        request = ("textDocument/formatting", {})
        source = 'ЯКЩО ПРАВДА ТОДІ\r\n        ДРУКУЙ ( "🐍" )\r\nКІНЕЦЬ'
        _, (reply,) = self.ask(source, request)
        (edit,) = reply["result"]
        self.assertEqual(
            edit["newText"], 'ЯКЩО ПРАВДА ТОДІ\n  ДРУКУЙ("🐍")\nКІНЕЦЬ\n'
        )
        self.assertEqual(edit["range"]["end"], {"line": 2, "character": 6})
        for unchanged in (edit["newText"], "ДРУКУЙ(\n"):
            _, (reply,) = self.ask(unchanged, request)
            self.assertEqual(reply["result"], [])

    def test_untitled_document(self):
        source = 'ПІДКЛЮЧИ "геометрія.basil"\nДРУКУЙ(площа(1))\n'
        found = self.at(
            source, "definition", place(source, "площа"), uri="untitled:Untitled-1"
        )
        self.assertEqual(found, [None])

    def test_requests_that_cannot_be_answered(self):
        _, (unknown,) = self.ask("", ("textDocument/completion", {}))
        self.assertEqual(unknown["error"]["code"], -32601)
        result, replies = talk(
            [{"id": 1, "method": "textDocument/hover", "params": {}}]
        )
        self.assertEqual(replies[0]["error"]["code"], -32603)
        self.assertNotIn(b"Traceback", result.stderr)


if __name__ == "__main__":
    unittest.main()
