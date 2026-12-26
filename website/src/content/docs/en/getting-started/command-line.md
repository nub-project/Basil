---
title: Command line
description: All basil commands and exit codes.
---

```text
basil                                interactive mode
basil program.basil                  run
basil --check program.basil          check the syntax without running
basil format [paths]                 format .basil files
basil format [paths] --check         list the files that would change
basil format file.basil --stdout     print the result
basil format -                       from standard input to standard output
basil test [paths] [--filter text]   run the tests of *.test.basil files
basil lsp                            language server for editors
basil --version                      show the version
basil --help                         show the help
```

If you did not install the `basil` command and [cloned the repository](/Basil/en/getting-started/installation/#from-the-repository), use `python tools/basil.py` from its root instead (`python3` on Linux and macOS).

## Examples

All examples use this file:

```basil title="sum.basil"
ДРУКУЙ(2 + 2)
```

Run it:

```bash run
basil sum.basil
```

```text
4
```

The syntax check prints nothing when there are no errors:

```bash run
basil --check sum.basil
```

With `--stdout` the formatter prints the result and leaves the file alone:

```bash run
basil format sum.basil --stdout
```

```text
ДРУКУЙ(2 + 2)
```

`--check` prints nothing when every file is already formatted:

```bash run
basil format sum.basil --check
```

The help is in Ukrainian and lists the commands above:

```bash run
basil --help
```

```text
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
```

`basil --version` prints `basil` and the version number. A Basil program receives no command line arguments, so `basil program.basil something` is a wrong call (`неправильний виклик`):

```bash run error
basil sum.basil something
```

```text
basil: неправильний виклик; спробуйте basil --help
```

## Exit codes

An **exit code** is the number a program uses to tell the terminal whether all went well.

| Code | When |
| --- | --- |
| `0` | Success. |
| `1` | A program error, syntax or runtime; a failed test; a file that cannot be opened or is not UTF-8; `format --check` found something to change; interrupted with Ctrl+C. |
| `2` | A wrong call: unknown option, extra arguments, a path for `test` or `format` that does not exist, a test file run directly. |

Error messages go to standard error (stderr), program output to standard output (stdout).

Details: [Running](/Basil/en/tools/running/), [Tests](/Basil/en/tools/testing/), [Formatter](/Basil/en/tools/format/), [Editors](/Basil/en/tools/editors/).
