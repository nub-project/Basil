import sys

from .interpreter import Interpreter


def main(argv):
    sys.stdin.reconfigure(encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8", errors="backslashreplace")

    if len(argv) != 1:
        print("Використання: basil програма.basil", file=sys.stderr)
        return 2

    try:
        error = Interpreter().run_file(argv[0])
    except (OSError, UnicodeError) as e:
        print(f'Не вдалося прочитати файл "{argv[0]}": {e}', file=sys.stderr)
        return 1

    if error:
        print(error.as_string(), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
