---
title: Interpreter commands
description: Commands you can type in the Basil terminal.
---

These commands work in the interactive interpreter (run `basil` with no arguments). Anything that is not a command runs as Basil code.

| Command | English alias | What it does |
| --- | --- | --- |
| `ДОПОМОГА` | `help` | Shows commands and the basic syntax |
| `ЗАПУСК("file.basil")` | | Runs a file. A built-in function, see the [reference](../keywords/) |
| `ЦТ` | `pwd` | Shows the current folder path |
| `ВТ` | `ls` | Lists the current folder |
| `ЗТ folder` | `cd folder` | Changes the current folder |
| `СФ file` | `touch file` | Creates a file. Without an extension `.basil` is added |
| `СТ folder` | | Creates a folder in the current one |
| `ОЧИСТИТИ` | `clear` | Clears the terminal |
| `ВИХІД` | `exit` | Closes the interpreter |
| `ВЕРСІЯ` | `version` | Shows the version |
| `БАЗА` | | Shows basic information about the state of Basil |
| `ІНІЦІАЛІЗАЦІЯ` | `init` | Copies `basil` to the system folder, see [installation](../../start/install/) |
| `ДЕІНІЦІАЛІЗАЦІЯ` | `uninit` | Removes it from there |

Run a file without entering the terminal:

```bash
basil example.basil
```
