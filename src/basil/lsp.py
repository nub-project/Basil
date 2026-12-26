"""`basil lsp`: a language server over standard input and output. It never runs the program."""

import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

from . import __version__, nodes
from .editorconfig import options_for
from .formatter import format_source
from .interpreter import parse, read_source
from .lexer import TT_IDENTIFIER, TT_KEYWORD, TT_STRING, Lexer
from .nodes import (
    ForEachNode,
    ForNode,
    FuncDefNode,
    ImportNode,
    TestNode,
    VarAssignNode,
)
from .words import PI, TEST, TEST_SUFFIX

_SCOPES = (FuncDefNode, TestNode)
# SymbolKind of the protocol.
_FUNCTION, _VARIABLE = 12, 13

KEYWORD_HELP = {
    "ЗМІННА": "створює змінну в поточній області",
    "ЯКЩО": "виконує блок, якщо умова істинна",
    "А_ЯКЩО": "наступна умова після `ЯКЩО`",
    "ІНАКШЕ": "виконується, коли жодна умова не істинна",
    "ТОДІ": "відкриває тіло умови, циклу чи тесту",
    "КІНЕЦЬ": "закриває блок",
    "ДЛЯ": "цикл за межами чи за елементами",
    "ДО": "верхня межа циклу `ДЛЯ`, не входить",
    "КРОК": "крок циклу `ДЛЯ`, не нуль",
    "СЕРЕД": "перебирає елементи списку чи символи рядка",
    "ПОКИ": "цикл, поки умова істинна",
    "ПЕРЕРВИ": "виходить із циклу",
    "ДАЛІ": "переходить до наступного кроку циклу",
    "ФУНКЦІЯ": "оголошує функцію",
    "ПОВЕРНИ": "повертає значення з функції",
    "ТА": "логічне «і»: повертає один з операндів",
    "АБО": "логічне «або»: повертає один з операндів",
    "НЕ": "логічне заперечення",
    "ПРАВДА": "логічне значення, в арифметиці 1",
    "НЕПРАВДА": "логічне значення, в арифметиці 0",
    "НІЧОГО": "відсутність значення",
    "ПІДКЛЮЧИ": "підключає інший файл `.basil`",
    "ПЕРЕКОНАЙСЯ": "помилка, якщо умова хибна",
    TEST: "блок тесту",
}

BUILTIN_HELP = {
    "ДРУКУЙ": ("ДРУКУЙ(х)", "друкує значення"),
    "ЗАПИТАЙ": ("ЗАПИТАЙ()", "читає рядок"),
    "ЦІЛЕ": ("ЦІЛЕ(х)", "ціле число з рядка чи числа"),
    "ДІЙСНЕ": ("ДІЙСНЕ(х)", "дійсне число з рядка чи числа"),
    "РЯДОК": ("РЯДОК(х)", "значення як рядок"),
    "ДОВЖИНА": ("ДОВЖИНА(х)", "довжина списку чи рядка"),
    "ДОДАЙ": ("ДОДАЙ(список, х)", "додає в кінець того самого списку"),
    "ВИЛУЧИ": ("ВИЛУЧИ(список, індекс)", "вилучає зі списку й повертає елемент"),
    "РОЗШИР": ("РОЗШИР(список, інший)", "додає всі елементи іншого списку"),
    "ЧИ_ЧИСЛО": ("ЧИ_ЧИСЛО(х)", "чи є значення числом"),
    "ЧИ_РЯДОК": ("ЧИ_РЯДОК(х)", "чи є значення рядком"),
    "ЧИ_СПИСОК": ("ЧИ_СПИСОК(х)", "чи є значення списком"),
    "ЧИ_ФУНКЦІЯ": ("ЧИ_ФУНКЦІЯ(х)", "чи є значення функцією"),
    "ВИПАДКОВЕ": ("ВИПАДКОВЕ(від, до)", "випадкове ціле, обидві межі включно"),
    PI: (PI, "стала π"),
}


class _UnknownMethod(Exception):
    pass


class Document:
    def __init__(self, uri, text):
        self.uri = uri
        self.path = _path(uri)
        self.tree = None
        self.update(text)

    def update(self, text):
        self.text = text.replace("\r\n", "\n").replace("\r", "\n")
        self.lines = self.text.split("\n")
        tree, self.error = parse(self.path, self.text)
        # The last readable tree keeps answering while the program is being typed.
        if not self.error:
            self.tree = tree


def _path(uri):
    parsed = urlparse(uri)
    if parsed.scheme != "file":
        return "untitled.basil"
    path = unquote(parsed.path)
    if parsed.netloc:
        path = f"//{parsed.netloc}{path}"
    elif re.match(r"/[A-Za-z]:", path):
        path = path[1:]
    return os.path.normpath(path)


def _units(text):
    """The length of a text as the protocol counts it: in UTF-16 units."""
    return len(text.encode("utf-16-le", errors="surrogatepass")) // 2


def _position(pos):
    before = pos.ftxt[pos.idx - pos.col : pos.idx].partition("\n")[0]
    return {"line": pos.ln, "character": _units(before)}


def _range(start, end):
    return {"start": _position(start), "end": _position(end)}


def _span_range(node):
    first, last = node.span
    return _range(first.pos_start, last.pos_end)


def _token_range(token):
    return _range(token.pos_start, token.pos_end)


_TOP = {"start": {"line": 0, "character": 0}, "end": {"line": 0, "character": 0}}


def diagnostics(document):
    error = document.error
    if not error:
        return []
    return [
        {
            "range": _range(error.pos_start, error.pos_end),
            "severity": 1,
            "source": "basil",
            "message": f"{error.error_name}: {error.details}",
        }
    ]


def formatting(document):
    result, error = format_source(
        document.path, document.text, options_for(document.path)
    )
    if error:
        return []
    result = result.replace("\r\n", "\n")
    if result == document.text:
        return []
    end = {"line": len(document.lines) - 1, "character": _units(document.lines[-1])}
    return [{"range": {"start": _TOP["start"], "end": end}, "newText": result}]


def _children(node):
    """The nodes directly inside a node, in the order of the source."""
    stack = list(reversed(list(vars(node).values())))
    while stack:
        value = stack.pop()
        if isinstance(value, (list, tuple)):
            stack += reversed(value)
        elif type(value).__module__ == nodes.__name__:
            yield value


def _walk(tree):
    stack = [tree]
    while stack:
        node = stack.pop()
        yield node
        stack += reversed(list(_children(node)))


def _declared(node):
    """The name token a node binds in the scope around it, if any."""
    if isinstance(node, (VarAssignNode, FuncDefNode, ForNode, ForEachNode)):
        return node.var_name_tok
    return None


def _bindings(scope):
    """Yield (token, node) for every declaration that belongs to a scope."""
    if isinstance(scope, FuncDefNode):
        for token in scope.arg_name_toks:
            yield token, scope
    stack = list(_children(scope))
    while stack:
        node = stack.pop()
        token = _declared(node)
        if token:
            yield token, node
        if not isinstance(node, _SCOPES):
            stack += _children(node)


def _place(pos):
    return pos.ln, pos.col


def _first(bindings, name):
    found = [binding for binding in bindings if binding[0].value == name]
    return min(found, key=lambda b: _place(b[0].pos_start), default=None)


def _modules(document, seen):
    """The files whose names a document shares through its imports."""
    folder = os.path.dirname(document.path)
    if document.tree is None or not folder:
        return
    for node in document.tree.element_nodes:
        if isinstance(node, ImportNode):
            module = _module(folder, node.path_tok.value, seen)
            if module:
                yield module
                yield from _modules(module, seen)


def _module(folder, name, seen):
    path = os.path.join(folder, name)
    if path.endswith(TEST_SUFFIX):
        return None
    try:
        path = Path(path).resolve()
        if path in seen:
            return None
        seen.add(path)
        return Document(path.as_uri(), read_source(path))
    except (OSError, ValueError):
        return None


def _lookup(document, token):
    """Return (document, token, node) of the declaration a name refers to."""
    name, place = token.value, _place(token.pos_start)
    if document.tree is not None:
        scopes = [document.tree]
        for node in _walk(document.tree):
            declared = _declared(node)
            # The name of a function stands inside the function, whose parameters may repeat it.
            if declared and declared.value == name and _place(declared.pos_start) == place:
                return document, declared, node
            if isinstance(node, _SCOPES):
                first, last = node.span
                if _place(first.pos_start) <= place <= _place(last.pos_end):
                    scopes.append(node)
        for scope in reversed(scopes):
            found = _first(_bindings(scope), name)
            if found:
                return document, *found
    for module in _modules(document, {Path(document.path).resolve()}):
        if module.tree is not None:
            found = _first(_bindings(module.tree), name)
            if found:
                return module, *found
    return None


def _token_at(document, position):
    """Return the token under the cursor and the one before it."""
    row = position["line"]
    line = document.lines[row] if 0 <= row < len(document.lines) else ""
    units = line.encode("utf-16-le", errors="surrogatepass")
    column = len(
        units[: position["character"] * 2].decode("utf-16-le", errors="ignore")
    )
    # No token spans lines, so an error elsewhere in the text does not hide this one.
    tokens, _ = Lexer(document.path, line).make_tokens()
    previous = None
    for token in tokens:
        words = (TT_IDENTIFIER, TT_KEYWORD, TT_STRING)
        inside = token.pos_start.col <= column <= token.pos_end.col
        if token.type in words and inside:
            token.pos_start.ln = token.pos_end.ln = row
            return token, previous
        previous = token
    return None, None


def definition(document, position):
    token, previous = _token_at(document, position)
    if not token:
        return None
    if token.type == TT_STRING:
        imports = previous and (previous.type, previous.value) == (TT_KEYWORD, "ПІДКЛЮЧИ")
        folder = os.path.dirname(document.path)
        module = imports and folder and _module(folder, token.value, set())
        return {"uri": module.uri, "range": _TOP} if module else None
    if token.type != TT_IDENTIFIER:
        return None
    found = _lookup(document, token)
    if not found:
        return None
    return {"uri": found[0].uri, "range": _token_range(found[1])}


def hover(document, position):
    token, _ = _token_at(document, position)
    text = None
    if token and token.type == TT_KEYWORD:
        text = f"`{token.value}` — {KEYWORD_HELP[token.value]}"
    elif token and token.type == TT_IDENTIFIER:
        found = _lookup(document, token)
        if found:
            text = _signature(found[1], found[2])
        elif token.value in BUILTIN_HELP:
            signature, description = BUILTIN_HELP[token.value]
            text = f"```basil\n{signature}\n```\n\n{description}"
    if not text:
        return None
    return {
        "contents": {"kind": "markdown", "value": text},
        "range": _token_range(token),
    }


def _signature(token, node):
    """The header of the function that a declaration binds to a name, if it does."""
    if isinstance(node, VarAssignNode):
        function = node.value_node
    else:
        function = node if token is node.var_name_tok else None
    if not isinstance(function, FuncDefNode):
        return None
    arguments = ", ".join(argument.value for argument in function.arg_name_toks)
    return f"```basil\nФУНКЦІЯ {token.value}({arguments})\n```"


def symbols(document):
    if document.tree is None:
        return []
    found, seen = [], set()
    stack = [(document.tree, found, False)]
    while stack:
        node, siblings, local = stack.pop()
        if isinstance(node, FuncDefNode) and node.var_name_tok:
            token = node.var_name_tok
            symbol = _symbol(
                token.value, _FUNCTION, _span_range(node), _token_range(token)
            )
            siblings.append(symbol)
            siblings, local = symbol["children"], True
        elif isinstance(node, FuncDefNode):
            local = True
        elif isinstance(node, TestNode):
            start = _position(node.pos_start)
            # The name of a test is a string that may be empty, which no client accepts.
            symbol = _symbol(
                node.name or TEST,
                _FUNCTION,
                _span_range(node),
                {"start": start, "end": start},
            )
            siblings.append(symbol)
            siblings, local = symbol["children"], True
        elif isinstance(node, VarAssignNode) and not local:
            token = node.var_name_tok
            if token.value not in seen:
                seen.add(token.value)
                where = _range(node.pos_start, node.pos_end)
                siblings.append(
                    _symbol(token.value, _VARIABLE, where, _token_range(token))
                )
        stack += [(child, siblings, local) for child in reversed(list(_children(node)))]
    return found


def _symbol(name, kind, where, selection):
    return {
        "name": name,
        "kind": kind,
        "range": where,
        "selectionRange": selection,
        "children": [],
    }


class Server:
    def __init__(self, output):
        self.output = output
        self.documents = {}
        self.stopping = False

    def send(self, message):
        body = json.dumps({"jsonrpc": "2.0", **message}).encode()
        self.output.write(b"Content-Length: %d\r\n\r\n%s" % (len(body), body))
        self.output.flush()

    def publish(self, uri, found):
        self.send(
            {
                "method": "textDocument/publishDiagnostics",
                "params": {"uri": uri, "diagnostics": found},
            }
        )

    def document(self, params):
        return self.documents[params["textDocument"]["uri"]]

    def handle(self, method, params):
        match method:
            case "initialize":
                return {
                    "capabilities": {
                        "textDocumentSync": {"openClose": True, "change": 1},
                        "documentFormattingProvider": True,
                        "definitionProvider": True,
                        "documentSymbolProvider": True,
                        "hoverProvider": True,
                    },
                    "serverInfo": {"name": "basil", "version": __version__},
                }
            case "shutdown":
                self.stopping = True
            case "textDocument/didOpen" | "textDocument/didChange":
                uri = params["textDocument"]["uri"]
                if method.endswith("Open"):
                    self.documents[uri] = Document(uri, params["textDocument"]["text"])
                else:
                    self.documents[uri].update(params["contentChanges"][-1]["text"])
                self.publish(uri, diagnostics(self.documents[uri]))
            case "textDocument/didClose":
                uri = params["textDocument"]["uri"]
                self.documents.pop(uri, None)
                self.publish(uri, [])
            case "textDocument/formatting":
                return formatting(self.document(params))
            case "textDocument/documentSymbol":
                return symbols(self.document(params))
            case "textDocument/definition":
                return definition(self.document(params), params["position"])
            case "textDocument/hover":
                return hover(self.document(params), params["position"])
            case _:
                raise _UnknownMethod(method)
        return None


def _read(stream):
    """Return the next message, or None at the end of the input."""
    length = None
    while line := stream.readline():
        if line == b"\r\n" and length is not None:
            body = stream.read(length)
            return json.loads(body) if len(body) == length else None
        name, _, value = line.partition(b":")
        if name.lower() == b"content-length":
            length = int(value)
    return None


def serve():
    server = Server(sys.stdout.buffer)
    while True:
        try:
            message = _read(sys.stdin.buffer)
        except ValueError:
            print("basil lsp: пошкоджене повідомлення", file=sys.stderr)
            return 1
        if not isinstance(message, dict):
            break
        method, request = message.get("method"), message.get("id")
        if method == "exit":
            break
        if method is None:
            continue
        try:
            result = server.handle(method, message.get("params") or {})
        except _UnknownMethod:
            if request is not None:
                error = {"code": -32601, "message": f"невідомий метод {method}"}
                server.send({"id": request, "error": error})
        # One broken request must not take the editor's server down.
        except Exception as failure:
            print(f"basil lsp: {method}: {failure!r}", file=sys.stderr)
            if request is not None:
                error = {"code": -32603, "message": "внутрішня помилка сервера"}
                server.send({"id": request, "error": error})
        else:
            if request is not None:
                server.send({"id": request, "result": result})
    return 0 if server.stopping else 1
