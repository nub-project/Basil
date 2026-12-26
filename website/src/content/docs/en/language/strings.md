---
title: Strings
description: Writing strings, escapes, length, characters and conversion.
---

A **string** is text in double quotes on one line of the program. Single quotes are not supported.

## Escapes

| Written | Means |
| --- | --- |
| `\n` | new line |
| `\t` | tab |
| `\"` | quote |
| `\\` | backslash |

```basil run
ДРУКУЙ("first\nsecond")
ДРУКУЙ("so \"said\"")
ДРУКУЙ("folder\\file")
```

```text
first
second
so "said"
folder\file
```

An unknown escape and an unclosed string are errors (`невідоме екранування` means "unknown escape"):

```basil run error
ДРУКУЙ("C:\x")
```

```text
Помилка в рядку: невідоме екранування '\x'
Файл програма.basil, рядок 1

ДРУКУЙ("C:\x")
          ^^
```

## Length, characters, iteration

`ДОВЖИНА` counts characters. `string[i]` reads a character; the first is number 0, a negative number counts from the end. `ДЛЯ … СЕРЕД` (for each) walks all characters.

```basil run
ЗМІННА word = "мова"
ДРУКУЙ(ДОВЖИНА(word))
ДРУКУЙ(word[0])
ДРУКУЙ(word[-1])
ДЛЯ letter СЕРЕД word ТОДІ ДРУКУЙ(letter)
```

```text
4
м
а
м
о
в
а
```

A character cannot be changed: there is no assignment by index. There are no slices either.

## Joining and repeating

```basil run
ДРУКУЙ("one" + " " + "two")
ДРУКУЙ("=" * 5)
```

```text
one two
=====
```

## Conversion

`РЯДОК(value)` gives the same text that `ДРУКУЙ` would print. `ЦІЛЕ` (integer) and `ДІЙСНЕ` (float) read a number from a string; spaces around it are ignored.

```basil run
ДРУКУЙ("Total: " + РЯДОК(10))
ДРУКУЙ(ЦІЛЕ(" 42 ") + 1)
ДРУКУЙ(ДІЙСНЕ("2.5") * 2)
```

```text
Total: 10
43
5.0
```
