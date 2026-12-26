---
title: First program
description: Create a file, run it and read your first error.
---

## Write and run

In any text editor create a file `hello.basil` and save it as UTF-8:

```basil title="hello.basil"
ДРУКУЙ("Hello, world!")
ДРУКУЙ(2 + 3 * 4)
```

Open a terminal in the folder with the file and run:

```bash run
basil hello.basil
```

```text
Hello, world!
14
```

`ДРУКУЙ` (print) prints what stands in the parentheses. Text in quotes is a **string**, and Basil computes `2 + 3 * 4` before printing it.

## Ask the person something

`ЗАПИТАЙ()` (ask) waits until you type a line and press Enter. Keep the answer in a **variable**, a name you can use later.

```basil title="meet.basil"
ДРУКУЙ("What is your name?")
ЗМІННА name = ЗАПИТАЙ()
ДРУКУЙ("Nice to meet you, " + name)
```

<!-- stdin
Olia
-->

```bash run
basil meet.basil
```

```text
What is your name?
Olia
Nice to meet you, Olia
```

## Errors

When something is written wrong, Basil names the file, the line and the place. Here the closing quote is missing:

```basil title="mistake.basil"
ДРУКУЙ("Hello)
```

```bash run error
basil mistake.basil
```

```text
Помилка в рядку: рядок не закрито лапкою
Файл mistake.basil, рядок 1

ДРУКУЙ("Hello)
       ^^^^^^^
```

Read it from the top: the kind of error and the reason (`Помилка в рядку: рядок не закрито лапкою` means "string error: the string has no closing quote"), the file and line number (`рядок` is "line"), then the line itself with `^` marks. See [Errors](/Basil/en/tools/errors/).

## Interactive mode

`basil` without a file opens the interactive mode. Type an expression and its value appears at once. Leave with `ВИХІД` (exit).

<!-- stdin
ЗМІННА price = 25
price * 4
ВИХІД
-->

```bash run
basil
```

```text
БАЗА >> ЗМІННА price = 25
БАЗА >> price * 4
100
БАЗА >> ВИХІД
```

Next: the [tutorial](/Basil/en/getting-started/tutorial/).
