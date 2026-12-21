---
title: Syntax
description: Variables, conditions, loops, functions and arrays in Basil.
---

Basil is case-sensitive: keywords, built-in function names and constants are written in **UPPERCASE** (`ДРУК`, not `друк`). You choose the names of your own variables and functions, traditionally in PascalCase.

## Comments

A comment starts with `#`. Put it on its own line, not after code (see [limitations](../../reference/limitations/)).

```basil
# The interpreter does not see this line
```

## Output

```basil
ДРУК("Hello, World!")

ЗМІННА А = 10
ДРУК(А)
```

`ДРУК` prints the value and ends the line. Booleans print as `1` and `0`.

## Variables

A variable is declared with the `ЗМІННА` keyword. The type comes from the value. It is the declaration itself, so changing a value also uses `ЗМІННА`.

```basil
ЗМІННА Ціле = 10
ЗМІННА Дробове = 10.5
ЗМІННА Рядок = "Text"
ЗМІННА Логічне = ПРАВДА

ЗМІННА Ціле = Ціле + 1
```

Built-in constants are `ПРАВДА`, `БРЕХНЯ`, `НІЩО` and `ПІ`.

## Input

```basil
# Reads a string
ЗМІННА Назва = ВВІД()

# Reads a number
ЗМІННА Вік = ВВІД_ЧИСЛА()
```

## Operators

| Group | Operators |
| --- | --- |
| Arithmetic | `+` `-` `*` `/` `^` (power) |
| Comparison | `==` `!=` `<` `>` `<=` `>=` |
| Logic | `ТАКОЖ` (and), `АБО` (or), `НЕ` (not) |

Strings join with `+`, and `*` repeats a string: `"ab" * 3` gives `"ababab"`. You cannot add a number to a string.

## Arrays

```basil
ЗМІННА Числа = [0, 1, 2]
ЗМІННА Слова = ["hello", "world"]
ЗМІННА Логічні = [ПРАВДА, ПРАВДА, БРЕХНЯ]
```

Take an element by index with the `/` operator. Length and changes go through built-in functions:

```basil
# Element at index 1
ДРУК(Числа / 1)

# Appends 3 to the end
ДОДАТИ(Числа, 3)

# Array length
ДРУК(ДОВЖИНА(Числа))

# Returns and removes an element
ЗМІННА Перший = ВИЛУЧИТИ(Числа, 0)

# Appends another array
РОЗШИРИТИ(Числа, [7, 8])
```

## Conditions

A condition block ends with `КІНЕЦЬ`. The branches are `ЯКЩО`, `ІНАКШЕ_ЯКЩО` and `ІНАКШЕ`.

```basil
ЯКЩО А < 5 ТОДІ
    ДРУК("less than 5")
ІНАКШЕ_ЯКЩО А > 5 ТАКОЖ А < 8 ТОДІ
    ДРУК("between 5 and 8")
ІНАКШЕ
    ДРУК("8 or more")
КІНЕЦЬ
```

A condition with a single action fits on one line. Put `;` after `ТОДІ`; `КІНЕЦЬ` is not needed:

```basil
ЯКЩО А == 7 ТОДІ; ДРУК("seven") ІНАКШЕ ДРУК("not seven")
```

## The ПОКИ loop

```basil
ЗМІННА Лічильник = 0
ПОКИ Лічильник < 3 ТОДІ
    ЗМІННА Лічильник = Лічильник + 1
    ДРУК(Лічильник)
КІНЕЦЬ
```

On one line, separate the actions with `;`:

```basil
ПОКИ Лічильник < 3 ТОДІ ЗМІННА Лічильник = Лічильник + 1; ДРУК(Лічильник)
```

## The ДЛЯ loop

The counter goes from the start value up to the end value, exclusive. The optional `КРОК` sets the step (1 by default).

```basil
ДЛЯ І = 0 ДО 3 ТОДІ
    ДРУК(І)
КІНЕЦЬ

ДЛЯ І = 0 ДО 10 КРОК 5 ТОДІ ДРУК(І)
```

The second example prints `0` and `5`. Leave a loop early with `ЗУПИНИТИ`.

## Functions

A multi-line function ends with `КІНЕЦЬ` and returns a value with `ПОВЕРНУТИ`:

```basil
ФУНКЦІЯ Сума(Х, У)
    ПОВЕРНУТИ Х + У
КІНЕЦЬ

ДРУК(Сума(2, 3))
```

A simple one-expression function uses `->`:

```basil
ФУНКЦІЯ Квадрат(Х) -> Х ^ 2
ДРУК(Квадрат(3))
```

A function can be assigned to a variable as an anonymous one:

```basil
ЗМІННА Збільшити = ФУНКЦІЯ (А) -> А + 1
ДРУК(Збільшити(1))
```

Next: [example programs](../examples/) and the [keyword reference](../../reference/keywords/).
