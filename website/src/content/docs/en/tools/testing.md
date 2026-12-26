---
title: Tests
description: ТЕСТ blocks and the basil test command.
---

A test checks that a part of a program works as you expect. Tests live in `*.test.basil` files as `ТЕСТ "name" ТОДІ … КІНЕЦЬ` blocks, with checks written with `ПЕРЕКОНАЙСЯ`.

```basil title="prices.basil"
ФУНКЦІЯ discounted(price) -> price - price / 10
```

```basil title="prices.test.basil"
ПІДКЛЮЧИ "prices.basil"

ТЕСТ "ten percent off" ТОДІ
    ПЕРЕКОНАЙСЯ discounted(100) == 90
КІНЕЦЬ

ТЕСТ "zero stays zero" ТОДІ ПЕРЕКОНАЙСЯ discounted(0) == 0

ТЕСТ "deliberate mistake" ТОДІ
    ПЕРЕКОНАЙСЯ discounted(50) == 40, "check the formula"
КІНЕЦЬ
```

```bash run error
basil test prices.test.basil
```

```text
PASS ten percent off
PASS zero stays zero
FAIL deliberate mistake: рядок 10: Перевірка не пройшла: check the formula (ліворуч 45.0, праворуч 40)
2 пройдено, 1 провалено
```

For `ПЕРЕКОНАЙСЯ a == b` a failure shows both values (`ліворуч` is the left one, `праворуч` the right one).

## Rules

- `ТЕСТ` is a keyword only in `*.test.basil` files; elsewhere it is an ordinary name.
- Blocks are written only at the top level, and names in one file differ. There is a one-line form.
- Each test runs in its own process: first all code of the file outside blocks, then the block. So a `ДРУКУЙ` outside blocks prints once per test, and tests do not affect each other.
- A variable declared in a block is visible only there.
- A test file cannot be run or included.

## The command

`basil test [paths] [--filter text]`. Without paths it searches the current folder and subfolders for `*.test.basil`. A path is a folder or a test file. `--filter` keeps tests whose name contains the text.

```bash run
basil test prices.test.basil --filter zero
```

```text
PASS zero stays zero
1 пройдено, 0 провалено
```

Output: `PASS name`, `FAIL name: explanation`, then a summary (`пройдено` passed, `провалено` failed). The exit code is `0` if all passed (or there are no tests), `1` if any failed or a file could not be read, `2` for a wrong call.

```bash run error
basil test missing.test.basil
```

```text
basil: немає такого файлу чи теки: missing.test.basil; спробуйте basil --help
```
