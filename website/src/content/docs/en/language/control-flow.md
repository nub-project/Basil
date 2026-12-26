---
title: Control flow
description: Conditions, loops, ПЕРЕРВИ, ДАЛІ and ПЕРЕКОНАЙСЯ.
---

## Conditions

```basil run
ЗМІННА score = 74

ЯКЩО score >= 90 ТОДІ
    ДРУКУЙ("excellent")
А_ЯКЩО score >= 60 ТОДІ
    ДРУКУЙ("passed")
ІНАКШЕ
    ДРУКУЙ("retake")
КІНЕЦЬ
```

```text
passed
```

`ЯКЩО` is "if", `А_ЯКЩО` "else if", `ІНАКШЕ` "else". There can be any number of `А_ЯКЩО` and at most one `ІНАКШЕ`, and both are optional. `ЯКЩО` is a statement and has no value.

### One-line form

When a statement follows `ТОДІ` on the same line, no `КІНЕЦЬ` is written:

```basil run
ЗМІННА x = 5
ЯКЩО x > 3 ТОДІ ДРУКУЙ("greater") А_ЯКЩО x == 3 ТОДІ ДРУКУЙ("equal") ІНАКШЕ ДРУКУЙ("less")
```

```text
greater
```

Pitfalls:

- `;` equals a new line. `ЯКЩО x ТОДІ; ДРУКУЙ(1)` opens a block and needs `КІНЕЦЬ`.
- A branch of the one-line form has one statement. In `ЯКЩО НЕПРАВДА ТОДІ ДРУКУЙ(1); ДРУКУЙ(2)` the second command is already outside the condition.
- A one-line `ЯКЩО` ends with its line: `ІНАКШЕ` on the next line is an error.

```basil run
ЯКЩО НЕПРАВДА ТОДІ ДРУКУЙ(1); ДРУКУЙ(2)
```

```text
2
```

In a block `ЯКЩО`, an `ІНАКШЕ` with a statement on the same line closes the whole condition, so no `КІНЕЦЬ` is needed:

```basil run
ЯКЩО НЕПРАВДА ТОДІ
    ДРУКУЙ("yes")
ІНАКШЕ ДРУКУЙ("no")
ДРУКУЙ("after")
```

```text
no
after
```

## Counting loop ДЛЯ

`ДЛЯ i = start ДО end КРОК step ТОДІ`. The counter goes from the start and **the upper bound is excluded**. `КРОК` (step) is optional and is 1 by default. It may be negative or fractional, but not zero. Bounds and step are computed once.

```basil run
ДЛЯ i = 0 ДО 3 ТОДІ
    ДРУКУЙ(i)
КІНЕЦЬ
ДЛЯ i = 10 ДО 0 КРОК -5 ТОДІ ДРУКУЙ(i)
ДРУКУЙ(i)
```

```text
0
1
2
10
5
5
```

The counter stays after the loop with its last value.

## For-each loop ДЛЯ СЕРЕД

`ДЛЯ x СЕРЕД value ТОДІ` walks the elements of a list or the characters of a string.

```basil run
ДЛЯ fruit СЕРЕД ["apple", "pear"] ТОДІ
    ДРУКУЙ(fruit)
КІНЕЦЬ
```

```text
apple
pear
```

The loop walks the list itself: elements appended during the loop are visited too.

## While loop ПОКИ

Runs while the condition holds.

```basil run
ЗМІННА n = 3
ПОКИ n > 0 ТОДІ
    ДРУКУЙ(n)
    n = n - 1
КІНЕЦЬ
```

```text
3
2
1
```

Every loop has a one-line form without `КІНЕЦЬ`, with one statement: `ПОКИ n > 0 ТОДІ n = n - 1`.

## ПЕРЕРВИ and ДАЛІ

`ПЕРЕРВИ` (break) leaves the nearest loop, `ДАЛІ` (continue) goes to the next step. Outside a loop they are syntax errors.

```basil run
ДЛЯ i = 0 ДО 10 ТОДІ
    ЯКЩО i == 1 ТОДІ ДАЛІ
    ЯКЩО i == 4 ТОДІ ПЕРЕРВИ
    ДРУКУЙ(i)
КІНЕЦЬ
```

```text
0
2
3
```

## ПЕРЕКОНАЙСЯ

`ПЕРЕКОНАЙСЯ condition` or `ПЕРЕКОНАЙСЯ condition, message` (make sure) stops the program with an error when the condition is false. Otherwise it does nothing.

```basil run error
ЗМІННА age = -1
ПЕРЕКОНАЙСЯ age >= 0, "age cannot be negative"
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 2, у <програма>
Помилка під час виконання: Перевірка не пройшла: age cannot be negative


ПЕРЕКОНАЙСЯ age >= 0, "age cannot be negative"
            ^^^^^^^^
```

Basil has no error handling: an error always stops the program.
