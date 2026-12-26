# Basil

<p align='center'>
  <img src='assets/icon.png' alt='Basil icon' style="width:50%">
</p>

## Overview

**Basil** is a small imperative programming language with Ukrainian words, made for beginners. It has variables, conditions, loops, functions and lists, and no frameworks or libraries. Its goal is to return to the roots of programming using only standard constructs.

Basil grew out of the code of an educational project, [py-myopl-code](https://github.com/davidcallanan/py-myopl-code) by David Callanan. Thank you.

Basil belongs to the NUB family: Nickel, Udav and Basil.

## Features

- Ukrainian keywords and built-in names, `ЯКЩО … ТОДІ … КІНЕЦЬ` blocks
- Error messages in Ukrainian that point at your own lines
- Interactive mode, syntax check, test blocks and a formatter
- A language server for editors

## Installation

You need Python 3.12 or newer in `PATH`, and no third-party packages. Download a file of version 3.0.0 or newer from the [releases page](https://github.com/nub-project/Basil/releases), where `X.Y.Z` is the version number:

| Platform | File | How to install |
| --- | --- | --- |
| Debian, Ubuntu | `basil-vX.Y.Z-linux.deb` | `sudo apt-get install ./basil-vX.Y.Z-linux.deb` |
| Fedora | `basil-vX.Y.Z-linux.rpm` | `sudo dnf install ./basil-vX.Y.Z-linux.rpm` |
| Other Linux | `basil-vX.Y.Z-linux.tar.gz` | Unpack and copy `basil.pyz` to `/usr/local/bin/basil` |
| macOS | `basil-vX.Y.Z-macos.tar.gz` | Unpack and copy `basil.pyz` to `/usr/local/bin/basil` |
| Windows | `basil-vX.Y.Z-windows.zip` | Unpack and add the folder with `basil.cmd` to `PATH` |
| Any, without installing | `basil.pyz` | `python basil.pyz program.basil` (`python3` on Linux and macOS) |

The [installation page](https://nub-project.github.io/Basil/en/getting-started/installation/) has the full steps.

To run Basil from the repository instead, use `python tools/basil.py` in place of `basil`:

```bash
git clone https://github.com/nub-project/Basil.git
cd Basil
python tools/basil.py test/run/hello_world.basil
```

## Commands

| Command | What it does |
| --- | --- |
| `basil` | Interactive mode |
| `basil program.basil` | Run a program |
| `basil --check program.basil` | Check the syntax without running |
| `basil format [paths] [--check\|--stdout]` | Format `.basil` files |
| `basil test [paths] [--filter text]` | Run the tests of `*.test.basil` files |
| `basil lsp` | Language server for editors |
| `basil --version` | Show the version |
| `basil --help` | Show the help |

## A taste of the language

```basil
ФУНКЦІЯ сума(числа)
    ЗМІННА разом = 0
    ДЛЯ число СЕРЕД числа ТОДІ
        разом = разом + число
    КІНЕЦЬ
    ПОВЕРНИ разом
КІНЕЦЬ

ДРУКУЙ("Сума: " + РЯДОК(сума([1, 2, 3])))
```

The [documentation](https://nub-project.github.io/Basil/en/) covers the whole language; the [tutorial](website/src/content/docs/en/getting-started/tutorial.md) builds a small game. Programs written for Basil 2.0 need [rewriting](website/src/content/docs/en/reference/differences.md).

## Useful links

- **Documentation**: [Basil documentation](https://nub-project.github.io/Basil/en/) ([українською](https://nub-project.github.io/Basil/))
- **VS Code**: [Basil extension](https://github.com/nub-project/Basil_VS_Code)
- **IDE**: [NUB_IDE](https://github.com/NikitaBerezhnyj/NUB_IDE)

## License & contribution

- [License](LICENSE)
- [Code of Conduct](CODE_OF_CONDUCT.md)
- [Contributing Guide](CONTRIBUTING.md)
- [Security Policy](SECURITY.md)
