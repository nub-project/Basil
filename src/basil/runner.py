"""basil test: every test block runs in a process of its own."""

import os
import subprocess
import sys

from .interpreter import Interpreter, parse, read_source
from .nodes import TestNode
from .words import TEST_SUFFIX

# Exit codes of a test's process. Any other one means that the process broke.
_PASSED, _FAILED = 10, 11

_CHILD = (
    "import sys; sys.path.insert(0, sys.argv.pop(1)); "
    "from basil.cli import main; sys.exit(main(sys.argv[1:]))"
)


def find_test_files(paths):
    """Return the test files among the paths, searching folders recursively."""
    files = []
    for path in paths:
        if os.path.isdir(path):
            files += sorted(
                os.path.join(folder, name)
                for folder, _, names in os.walk(path)
                for name in names
                if name.endswith(TEST_SUFFIX)
            )
        elif not os.path.exists(path):
            raise ValueError(f"немає такого файлу чи теки: {path}")
        elif not path.endswith(TEST_SUFFIX):
            raise ValueError(f"{path} не є тестовим файлом (*{TEST_SUFFIX})")
        else:
            files.append(path)
    return files


def run_tests(files, text):
    """Run the tests whose name contains the text; return the exit code."""
    passed = failed = 0
    for path in files:
        loaded = _load(path)
        if loaded is None:
            failed += 1
            continue
        for index, test in enumerate(loaded[1]):
            if text not in test.name:
                continue
            code = _start_test(path, index)
            if code == _PASSED:
                print(f"PASS {test.name}")
                passed += 1
                continue
            if code != _FAILED:
                print(f"FAIL {test.name}: процес тесту обірвався (код {code})")
            failed += 1
    print(f"{passed} пройдено, {failed} провалено")
    return 1 if failed else 0


def run_test(path, index):
    """Run one test in this process and return its exit code."""
    loaded = _load(path)
    if loaded is None:
        return _FAILED
    program, tests = loaded
    error = Interpreter().run_test(path, program, tests[index])
    if not error:
        return _PASSED
    file = error.pos_start.fn
    where = "" if file == path else f"{os.path.basename(file)}, "
    reason = f"{where}рядок {error.pos_start.ln + 1}: {error.details}"
    # One line for each test, whatever the values hold.
    reason = reason.replace("\n", "\\n")
    print(f"FAIL {tests[index].name}: {reason}")
    return _FAILED


def _load(path):
    """Return a file's program and tests, or None after reporting why it has none."""
    try:
        program, error = parse(path, read_source(path))
    except OSError:
        reason = "не вдалося відкрити файл"
    except UnicodeDecodeError:
        reason = "файл не в кодуванні UTF-8"
    else:
        if not error:
            nodes = program.element_nodes
            return program, [node for node in nodes if isinstance(node, TestNode)]
        print(error.as_string(), file=sys.stderr)
        reason = "файл має синтаксичну помилку"
    print(f"FAIL {path}: {reason}")
    return None


def _start_test(path, index):
    sys.stdout.flush()
    sys.stderr.flush()
    package_root = os.path.dirname(os.path.dirname(__file__))
    # -P keeps files of the current folder from shadowing the modules Basil itself needs.
    command = [sys.executable, "-P", "-c", _CHILD, package_root]
    return subprocess.run([*command, "--run-test", path, str(index)]).returncode
