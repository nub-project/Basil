import os
import sys

from . import __version__
from .interpreter import Interpreter, parse, read_source

HELP = """\
Використання:
  basil                          інтерактивний режим
  basil програма.basil           запустити
  basil --check програма.basil   перевірити синтаксис, не запускати
  basil --version                показати версію
  basil --help                   показати цю довідку
"""


def main(args):
    sys.stdin.reconfigure(encoding="utf-8", errors="replace")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

    try:
        code = _dispatch(args)
        sys.stdout.flush()
    except KeyboardInterrupt:
        print("\nbasil: перервано", file=sys.stderr)
        return 1
    except OSError:
        # The reader of the output is gone; the last flush at exit must not fail too.
        os.dup2(os.open(os.devnull, os.O_WRONLY), sys.stdout.fileno())
        return 1
    return code


def _dispatch(args):
    match args:
        case []:
            # Not at the top: programs do not need it, and it loads readline.
            from .repl import repl

            repl()
        case ["--help"]:
            print(HELP, end="")
        case ["--version"]:
            print(f"basil {__version__}")
        case ["--check", path]:
            return _run_file(path, check=True)
        case [path] if not path.startswith("-"):
            return _run_file(path)
        case _:
            print("basil: неправильний виклик; спробуйте basil --help", file=sys.stderr)
            return 2
    return 0


def _run_file(path, check=False):
    try:
        source = read_source(path)
    except OSError:
        print(f"basil: не вдалося відкрити файл: {path}", file=sys.stderr)
        return 1
    except UnicodeDecodeError:
        print(f"basil: {path}: файл не в кодуванні UTF-8", file=sys.stderr)
        return 1

    if check:
        error = parse(path, source)[1]
    else:
        error = Interpreter().run_source(path, source)

    if error:
        print(error.as_string(), file=sys.stderr)
        return 1
    return 0
