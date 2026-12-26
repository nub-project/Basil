import codecs
import os
import sys

from . import __version__
from .editorconfig import options_for
from .formatter import format_source
from .interpreter import Interpreter, parse, read_source
from .runner import find_test_files, run_test, run_tests
from .words import TEST_SUFFIX

HELP = """\
Використання:
  basil                          інтерактивний режим
  basil програма.basil           запустити
  basil --check програма.basil   перевірити синтаксис, не запускати
  basil format [шляхи]           відформатувати файли .basil
      --check                    лише перелічити ті, що зміняться
      --stdout                   надрукувати результат для одного файлу
      -                          зі стандартного вводу в стандартний вивід
  basil test [шляхи]             запустити тести з файлів *.test.basil
      --filter текст             лише ті, чия назва містить текст
  basil lsp                      мовний сервер для редакторів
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
        case ["lsp"]:
            # Only this command needs the server.
            from .lsp import serve

            return serve()
        case ["--check", path]:
            return _run_file(path, check=True)
        case ["format", *rest]:
            return _format(rest)
        case ["test", *rest]:
            return _test(rest)
        # How run_tests starts the process of one test.
        case ["--run-test", path, index]:
            return run_test(path, int(index))
        case [path] if path.endswith(TEST_SUFFIX):
            return _usage_error(
                f"{path} є тестовим файлом, запустіть його так: basil test {path}"
            )
        case [path] if not path.startswith("-"):
            return _run_file(path)
        case _:
            return _usage_error("неправильний виклик")
    return 0


def _usage_error(reason):
    print(f"basil: {reason}; спробуйте basil --help", file=sys.stderr)
    return 2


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


def _test(args):
    paths, text = [], ""
    rest = iter(args)
    for arg in rest:
        if arg == "--help":
            print(HELP, end="")
            return 0
        if arg == "--filter":
            text = next(rest, None)
            if text is None:
                return _usage_error("після --filter потрібен текст")
        elif arg.startswith("-"):
            return _usage_error(f"невідомий параметр {arg}")
        else:
            paths.append(arg)
    try:
        files = find_test_files(paths or ["."])
    except ValueError as error:
        return _usage_error(str(error))
    return run_tests(files, text)


def _format(args):
    if "--help" in args:
        print(HELP, end="")
        return 0
    check, to_stdout = "--check" in args, "--stdout" in args
    paths = [arg for arg in args if arg not in ("--check", "--stdout")]
    unknown = next((arg for arg in paths if arg != "-" and arg.startswith("-")), None)
    if unknown:
        return _usage_error(f"невідомий параметр {unknown}")
    paths = paths or ["."]
    if check and to_stdout:
        return _usage_error("--check і --stdout не можна вживати разом")
    if "-" in paths and len(paths) > 1:
        return _usage_error("- не можна вживати разом з іншими шляхами")
    if to_stdout and (len(paths) > 1 or os.path.isdir(paths[0])):
        return _usage_error("для --stdout потрібен рівно один файл")
    missing = next((p for p in paths if p != "-" and not os.path.exists(p)), None)
    if missing:
        return _usage_error(f"немає такого файлу чи теки: {missing}")

    failed = False
    for path in _source_files(paths):
        # Bytes, because text mode would change the line endings.
        try:
            if path == "-":
                data = sys.stdin.buffer.read()
            else:
                with open(path, "rb") as file:
                    data = file.read()
        except OSError:
            print(f"basil: не вдалося відкрити файл: {path}", file=sys.stderr)
            failed = True
            continue
        result = _formatted(data, path)
        if result is None:
            failed = True
        elif check:
            if result != data:
                print(path)
                failed = True
        elif to_stdout or path == "-":
            sys.stdout.buffer.write(result)
        elif result != data:
            try:
                with open(path, "wb") as file:
                    file.write(result)
            except OSError:
                print(f"basil: не вдалося записати файл: {path}", file=sys.stderr)
                failed = True
    return 1 if failed else 0


def _source_files(paths):
    for path in paths:
        if not os.path.isdir(path):
            yield path
            continue
        found = (
            os.path.join(folder, name)
            for folder, _, names in os.walk(path)
            for name in names
            if name.endswith(".basil")
        )
        # A link may lead out of the folder.
        yield from sorted(file for file in found if not os.path.islink(file))


def _formatted(data, path):
    """Return the formatted bytes of a file, or None after reporting why not."""
    standard_input = path == "-"
    try:
        source = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        print(f"basil: {path}: файл не в кодуванні UTF-8", file=sys.stderr)
        return None
    # Running a file reads any line ending as "\n", so the formatter does too.
    source = source.replace("\r\n", "\n").replace("\r", "\n")
    # Standard input is styled as a file of the current folder would be.
    options = options_for("stdin.basil" if standard_input else path)
    name = "<стандартний ввід>" if standard_input else path
    result, error = format_source(name, source, options)
    if error:
        print(error.as_string(), file=sys.stderr)
        return None
    bom = codecs.BOM_UTF8 if data.startswith(codecs.BOM_UTF8) else b""
    return bom + result.encode()
