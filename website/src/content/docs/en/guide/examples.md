---
title: Example programs
description: A number guessing game and a console calculator in Basil.
---

Both examples run with `basil file.basil` (or `python shell.py file.basil` from the `src` folder).

## Guess the number

The user chooses the number of attempts. The program tells whether the hidden number is higher or lower than the guess.

```basil
ФУНКЦІЯ Гра(КількістьСпроб, ВиграшнеЧисло)
    ДЛЯ Спроба = 0 ДО КількістьСпроб ТОДІ
        ДРУК("Enter a number from 1 to 10:")
        ЗМІННА Число = ВВІД_ЧИСЛА()
        ЯКЩО Число < ВиграшнеЧисло ТОДІ
            ДРУК("The number is higher")
        ІНАКШЕ_ЯКЩО Число > ВиграшнеЧисло ТОДІ
            ДРУК("The number is lower")
        ІНАКШЕ
            ДРУК("You won!")
            ПОВЕРНУТИ 0
        КІНЕЦЬ
    КІНЕЦЬ
    ДРУК("You lost")
    ДРУК("The number was:")
    ДРУК(ВиграшнеЧисло)
КІНЕЦЬ

ДРУК("How many attempts?")
ЗМІННА КількістьСпроб = ВВІД_ЧИСЛА()
Гра(КількістьСпроб, 4)
```

What happens here:

- `ПОВЕРНУТИ 0` on a win leaves the function, so the "lost" message is not shown.
- `ВВІД_ЧИСЛА` asks again until the user types a number.

## Console calculator

The user picks an operation, enters two numbers and gets the result. The menu repeats until exit is chosen.

```basil
ФУНКЦІЯ Обчислити(А, Дія, Б)
    ЯКЩО Дія == 0 ТОДІ
        ПОВЕРНУТИ А + Б
    ІНАКШЕ_ЯКЩО Дія == 1 ТОДІ
        ПОВЕРНУТИ А - Б
    ІНАКШЕ_ЯКЩО Дія == 2 ТОДІ
        ПОВЕРНУТИ А * Б
    ІНАКШЕ_ЯКЩО Дія == 3 ТОДІ
        ПОВЕРНУТИ А / Б
    ІНАКШЕ
        ПОВЕРНУТИ А ^ Б
    КІНЕЦЬ
КІНЕЦЬ

ЗМІННА Працює = 1
ПОКИ Працює > 0 ТОДІ
    ДРУК("[0] Calculate  [1] Exit")
    ЗМІННА Вибір = ВВІД_ЧИСЛА()
    ЯКЩО Вибір == 0 ТОДІ
        ДРУК("First number:")
        ЗМІННА А = ВВІД_ЧИСЛА()
        ДРУК("Operation (0 +, 1 -, 2 *, 3 /, 4 ^):")
        ЗМІННА Дія = ВВІД_ЧИСЛА()
        ДРУК("Second number:")
        ЗМІННА Б = ВВІД_ЧИСЛА()
        ДРУК(Обчислити(А, Дія, Б))
    ІНАКШЕ
        ЗМІННА Працює = 0
    КІНЕЦЬ
КІНЕЦЬ
```

## Several files

`ОТРИМАТИ` runs another `.basil` file; the path is relative to the folder of the current file. This lets you keep functions in a separate file.

```basil
ОТРИМАТИ("functions.basil")
ДРУК(Сума(2, 3))
```
