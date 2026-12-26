---
title: Running
description: Running files, checking syntax and the interactive mode.
---

## Running a file

```basil title="welcome.basil"
ДРУКУЙ("Welcome!")
```

```bash run
basil welcome.basil
```

```text
Welcome!
```

The file is read as UTF-8 (BOM allowed). The syntax of the whole file is checked first: if there is an error, no line runs. Output and input are UTF-8 too. A test file cannot be run directly, [`basil test`](/Basil/en/tools/testing/) runs it.

```basil title="numbers.test.basil"
ТЕСТ "sum" ТОДІ ПЕРЕКОНАЙСЯ 1 + 1 == 2
```

```bash run error
basil numbers.test.basil
```

```text
basil: numbers.test.basil є тестовим файлом, запустіть його так: basil test numbers.test.basil; спробуйте basil --help
```

`ЗАПИТАЙ()` reads input. Once the input has ended, the call is an error. Ctrl+C interrupts the program with `basil: перервано` ("interrupted") and code 1. Programs receive no command line arguments.

## Checking the syntax

`basil --check file.basil` runs nothing and checks only this file: check the files named in `ПІДКЛЮЧИ` separately. It does not find errors of names or types, because those appear only at run time.

```basil title="unclosed.basil"
ЯКЩО ПРАВДА ТОДІ
    ДРУКУЙ(1)
```

```bash run error
basil --check unclosed.basil
```

```text
Невірний синтаксис: Блок 'ЯКЩО' не закрито: очікується 'КІНЕЦЬ'
Файл unclosed.basil, рядок 1

ЯКЩО ПРАВДА ТОДІ
^^^^
```

## Interactive mode

`basil` without arguments shows the prompt `БАЗА >> `. The value of an expression is printed at once (except `НІЧОГО`). An unclosed block continues on the next lines with the prompt `...`. An error does not end the session, and variables are kept.

<!-- stdin
ЗМІННА x = 4
x * x
"text"
ЯКЩО x > 1 ТОДІ
    ДРУКУЙ("yes")
КІНЕЦЬ
y
x
ВИХІД
-->

```bash run
basil
```

```text
БАЗА >> ЗМІННА x = 4
БАЗА >> x * x
16
БАЗА >> "text"
"text"
БАЗА >> ЯКЩО x > 1 ТОДІ
...     ДРУКУЙ("yes")
... КІНЕЦЬ
yes
БАЗА >> y
Відстеження викликів (найновіший виклик останній):
  Файл <інтерактивний режим>, рядок 1, у <програма>
Помилка під час виконання: 'y' не було визначено

y
^
БАЗА >> x
4
БАЗА >> ВИХІД
```

Commands typed on a line of their own:

| Command | What it does |
| --- | --- |
| `ДОПОМОГА` | help: lists the commands |
| `ВЕРСІЯ` | shows the version |
| `ОЧИСТИТИ` | clears the screen |
| `ВИХІД` | ends the session |

<!-- stdin
ДОПОМОГА
ВИХІД
-->

```bash run
basil
```

```text
БАЗА >> ДОПОМОГА
ДОПОМОГА   показати цю довідку
ВЕРСІЯ     показати версію
ОЧИСТИТИ   очистити екран
ВИХІД      вийти
БАЗА >> ВИХІД
```

End of input (Ctrl+D on Linux and macOS, Ctrl+Z then Enter on Windows) exits too. Ctrl+C drops what you typed and keeps the session. Line editing and history work where the `readline` library is available.
