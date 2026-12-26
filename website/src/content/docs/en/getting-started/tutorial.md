---
title: Tutorial
description: Build a "guess the number" game step by step.
---

We will write a game: the computer picks a number and the person guesses it in a few tries.

## 1. Variables and comparison

For now we set the secret number ourselves. `ЦІЛЕ` (integer) turns the typed text into a number so that it can be compared.

```basil title="step1.basil"
ЗМІННА secret = 7
ДРУКУЙ("Guess a number from 1 to 10:")
ЗМІННА answer = ЦІЛЕ(ЗАПИТАЙ())
ДРУКУЙ(answer == secret)
```

<!-- stdin
3
-->

```bash run
basil step1.basil
```

```text
Guess a number from 1 to 10:
3
НЕПРАВДА
```

A comparison gives a **boolean**: `ПРАВДА` (true) or `НЕПРАВДА` (false).

## 2. Conditions

`ЯКЩО` (if) runs lines only when the condition holds. A block opens with `ТОДІ` (then) at the end of the line and closes with `КІНЕЦЬ` (end).

```basil title="step2.basil"
ЗМІННА secret = 7
ЗМІННА answer = ЦІЛЕ(ЗАПИТАЙ())

ЯКЩО answer < secret ТОДІ
    ДРУКУЙ("The secret number is greater")
А_ЯКЩО answer > secret ТОДІ
    ДРУКУЙ("The secret number is smaller")
ІНАКШЕ
    ДРУКУЙ("You got it!")
КІНЕЦЬ
```

<!-- stdin
9
-->

```bash run
basil step2.basil
```

```text
9
The secret number is smaller
```

## 3. A loop

Give three tries. `ДЛЯ turn = 1 ДО 4` (for ... to) counts 1, 2, 3: the upper bound is excluded. `РЯДОК` (string) turns a number into text so that it can be joined. `ПЕРЕРВИ` (break) leaves the loop.

```basil title="step3.basil"
ЗМІННА secret = 7

ДЛЯ turn = 1 ДО 4 ТОДІ
    ДРУКУЙ("Try " + РЯДОК(turn))
    ЗМІННА answer = ЦІЛЕ(ЗАПИТАЙ())
    ЯКЩО answer == secret ТОДІ
        ДРУКУЙ("You got it!")
        ПЕРЕРВИ
    КІНЕЦЬ
    ДРУКУЙ("No")
КІНЕЦЬ
```

<!-- stdin
2
7
-->

```bash run
basil step3.basil
```

```text
Try 1
2
No
Try 2
7
You got it!
```

## 4. Functions and a random number

A **function** is a named piece of a program that you can call any time. `ПОВЕРНИ` (return) gives back a result and ends the function. `ВИПАДКОВЕ(1, 10)` (random) gives a random integer from 1 to 10, both ends included.

```basil title="game.basil"
ФУНКЦІЯ hint(answer, secret)
    ЯКЩО answer < secret ТОДІ
        ПОВЕРНИ "The secret number is greater"
    КІНЕЦЬ
    ПОВЕРНИ "The secret number is smaller"
КІНЕЦЬ

ФУНКЦІЯ game(secret, tries)
    ДЛЯ turn = 0 ДО tries ТОДІ
        ЗМІННА answer = ЦІЛЕ(ЗАПИТАЙ())
        ЯКЩО answer == secret ТОДІ
            ПОВЕРНИ "You got it!"
        КІНЕЦЬ
        ДРУКУЙ(hint(answer, secret))
    КІНЕЦЬ
    ПОВЕРНИ "Out of tries. It was " + РЯДОК(secret)
КІНЕЦЬ
```

To check the game, call it with a known number. Put this in another file next to it:

```basil title="check.basil"
ПІДКЛЮЧИ "game.basil"
ДРУКУЙ(game(7, 3))
```

<!-- stdin
5
8
7
-->

```bash run
basil check.basil
```

```text
5
The secret number is greater
8
The secret number is smaller
7
You got it!
```

For a real game create `play.basil`:

```basil
ПІДКЛЮЧИ "game.basil"
ДРУКУЙ("Guess a number from 1 to 10. You have 4 tries.")
ДРУКУЙ(game(ВИПАДКОВЕ(1, 10), 4))
```

## 5. Tests

So that you do not type answers every time, check functions with **tests**. Create `game.test.basil`:

```basil title="game.test.basil"
ПІДКЛЮЧИ "game.basil"

ТЕСТ "hints at a greater number" ТОДІ
    ПЕРЕКОНАЙСЯ hint(2, 7) == "The secret number is greater"
КІНЕЦЬ

ТЕСТ "hints at a smaller number" ТОДІ
    ПЕРЕКОНАЙСЯ hint(9, 7) == "The secret number is smaller"
КІНЕЦЬ
```

```bash run
basil test game.test.basil
```

```text
PASS hints at a greater number
PASS hints at a smaller number
2 пройдено, 0 провалено
```

`2 пройдено, 0 провалено` means "2 passed, 0 failed". Next: [The language](/Basil/en/language/) and [Tests](/Basil/en/tools/testing/).
