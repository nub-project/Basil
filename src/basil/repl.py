import os
import sys

from . import __version__
from .interpreter import Interpreter, parse
from .nodes import (
    BreakNode,
    ContinueNode,
    ForNode,
    FuncDefNode,
    IfNode,
    ReturnNode,
    VarAssignNode,
    WhileNode,
)
from .values import Nothing

try:
    import readline  # noqa: F401  (input() gets line editing and history)
except ImportError:
    pass

PROMPT = "БАЗА >> "
NAME = "<інтерактивний режим>"
STATEMENTS = (
    BreakNode,
    ContinueNode,
    ForNode,
    IfNode,
    ReturnNode,
    VarAssignNode,
    WhileNode,
)
HELP = """\
ДОПОМОГА   показати цю довідку
ВЕРСІЯ     показати версію
ОЧИСТИТИ   очистити екран
ВИХІД      вийти
"""


def repl():
    interpreter = Interpreter()
    try:
        while True:
            line = input(PROMPT)
            match line.strip():
                case "ВИХІД":
                    return
                case "ДОПОМОГА":
                    print(HELP, end="")
                case "ВЕРСІЯ":
                    print(f"basil {__version__}")
                case "ОЧИСТИТИ":
                    os.system("cls" if os.name == "nt" else "clear")
                case _:
                    _execute(interpreter, line)
    except EOFError:
        print()


def _execute(interpreter, line):
    # The lexer needs a newline to end a comment.
    program, error = parse(NAME, line + "\n")
    if error:
        print(error.as_string(), file=sys.stderr)
        return

    for node in program.element_nodes:
        result = interpreter.run_node(node)
        if result.error:
            print(result.error.as_string(), file=sys.stderr)
        elif _echoed(node) and not isinstance(result.value, Nothing):
            print(repr(result.value))
        if result.should_return():
            return


def _echoed(node):
    if isinstance(node, FuncDefNode):
        return node.var_name_tok is None
    return not isinstance(node, STATEMENTS)
