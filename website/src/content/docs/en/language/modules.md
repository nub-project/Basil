---
title: Modules
description: Splitting a program into files with ПІДКЛЮЧИ.
---

`ПІДКЛЮЧИ "path.basil"` (include) runs another Basil file. All its variables and functions become shared with your program.

```basil title="geometry.basil"
ЗМІННА unit = "cm"
ФУНКЦІЯ square(side) -> side ^ 2
ДРУКУЙ("geometry included")
```

```basil title="main.basil"
ПІДКЛЮЧИ "geometry.basil"
ПІДКЛЮЧИ "geometry.basil"
ДРУКУЙ(РЯДОК(square(3)) + " " + unit)
```

```bash run
basil main.basil
```

```text
geometry included
9 cm
```

Rules:

- `ПІДКЛЮЧИ` is written only at the top level: not in a condition, loop or function.
- The path is a string in quotes, not an expression, and is relative to the folder of the including file (in the interactive mode, to the current folder). Write subfolders with `/`.
- A file runs once per run: repeated and cyclic includes are skipped.
- A test file `*.test.basil` cannot be included.
- A missing file or one that is not UTF-8 stops the program with `Не вдалося підключити` ("could not include").
- A syntax error in an included file stops the program with the usual syntax error message naming that file. Lines run before `ПІДКЛЮЧИ` have already run.

```basil run error
ПІДКЛЮЧИ "missing.basil"
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
Помилка під час виконання: Не вдалося підключити missing.basil: не вдалося відкрити файл

ПІДКЛЮЧИ "missing.basil"
         ^^^^^^^^^^^^^^^
```

Basil has no packages or standard library: you include only your own `.basil` files.
