import os
import sys

from . import __version__
from .errors import EndOfInputError, UnclosedBlockError
from .interpreter import Interpreter, parse
from .nodes import FuncDefNode
from .values import Nothing

try:
    import readline  # noqa: F401  (input() gets line editing and history)
except ImportError:
    pass

PROMPT = "БАЗА >> "
CONTINUATION = "... "
NAME = "<інтерактивний режим>"
HELP = """\
ДОПОМОГА   показати цю довідку
ВЕРСІЯ     показати версію
ОЧИСТИТИ   очистити екран
ВИХІД      вийти
"""


def repl():
    interpreter = Interpreter()
    lines = []
    unclosed = None
    while True:
        try:
            line = input(CONTINUATION if lines else PROMPT)
            match None if lines else line.strip():
                case "ВИХІД":
                    return
                case "ДОПОМОГА":
                    print(HELP, end="")
                case "ВЕРСІЯ":
                    print(f"basil {__version__}")
                case "ОЧИСТИТИ":
                    os.system("cls" if os.name == "nt" else "clear")
                case _:
                    lines.append(line)
                    program, error = parse(NAME, "\n".join(lines))
                    if isinstance(error, UnclosedBlockError):
                        unclosed = error
                        continue
                    lines, unclosed = [], None
                    if error:
                        print(error.as_string(), file=sys.stderr)
                    else:
                        _execute(interpreter, program)
        except KeyboardInterrupt:
            lines, unclosed = [], None
            print("\nПерервано", file=sys.stderr)
        except EOFError:
            if unclosed:
                print(unclosed.as_string(), file=sys.stderr)
            print()
            return


def _execute(interpreter, program):
    for node in program.element_nodes:
        result = interpreter.run_node(node)
        if isinstance(result.error, EndOfInputError):
            # The session has no more input either, so it just ends.
            raise EOFError
        if result.error:
            print(result.error.as_string(), file=sys.stderr)
            return
        declares = isinstance(node, FuncDefNode) and node.var_name_tok
        if not declares and not isinstance(result.value, Nothing):
            try:
                print(repr(result.value))
            except RecursionError:
                print("Список надто глибокий, щоб його показати", file=sys.stderr)
