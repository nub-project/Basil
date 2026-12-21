---
title: Installation
description: How to run the Basil interpreter from source or build an executable.
---

Basil is an interpreter written in Python. You can run it straight from source, or build a single `basil` executable.

## Requirements

- Python 3
- the `colorama` package
- on Windows, the `readline` module comes from the `pyreadline3` package

## Run without building

The quickest way if you only want to try the language.

```bash
git clone https://github.com/nub-project/Basil.git
cd Basil/src
pip install colorama
python shell.py
```

This opens the interactive interpreter. To run a file, pass its path:

```bash
python shell.py example.basil
```

## Build an executable

Building produces one `basil` file that runs without Python.

```bash
pip install pyinstaller
cd Basil/src
pyinstaller -F -n basil shell.py
```

The result appears in the `dist` folder.

## Initialization

Initialization copies `basil` into the system utilities folder so you can run programs from any folder. The command copies the file from the current folder, so run it where `basil` is.

```bash
./basil
```

In the interpreter:

```basil
ІНІЦІАЛІЗАЦІЯ
ВИХІД
```

| System | Copied to |
| --- | --- |
| Windows | `C:\Program Files\basil\` |
| Linux | `/usr/bin` (through `sudo`) |
| macOS | `/usr/local/bin` |

After that, run programs like this:

```bash
basil example.basil
```

## Deinitialization

If you no longer need Basil, remove it from the system folder. The copy in the project folder stays.

```bash
basil
```

```basil
ДЕІНІЦІАЛІЗАЦІЯ
ВИХІД
```

Next: [the syntax](../../guide/syntax/).
