---
title: Operators
description: Arithmetic, comparison, logic and precedence.
---

## Arithmetic

| Operator | Action | Example | Result |
| --- | --- | --- | --- |
| `+` | addition | `2 + 3` | `5` |
| `-` | subtraction and unary minus | `2 - 3` | `-1` |
| `*` | multiplication | `2 * 3` | `6` |
| `/` | division, always a float | `4 / 2` | `2.0` |
| `%` | remainder | `7 % 3` | `1` |
| `^` | power | `2 ^ 10` | `1024` |

```basil run
ДРУКУЙ(7 / 2)
ДРУКУЙ(4 / 2)
ДРУКУЙ(7 % 3)
ДРУКУЙ(-7 % 3)
ДРУКУЙ(2 ^ -1)
ДРУКУЙ(+5)
```

```text
3.5
2.0
1
2
0.5
5
```

The remainder takes the sign of the divisor. Division and remainder by zero are errors (`Ділення на нуль`). Zero cannot be raised to a negative power, nor a negative number to a fractional one.

```basil run error
ДРУКУЙ(1 / 0)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
Помилка під час виконання: Ділення на нуль

ДРУКУЙ(1 / 0)
           ^
```

## Strings and lists

| Expression | Result |
| --- | --- |
| string `+` string | joined string |
| string `*` integer, integer `*` string | repeated string |
| list `+` value | a **new** list with the value at the end |

```basil run
ДРУКУЙ("Ba" + "sil")
ДРУКУЙ("-" * 10)
ДРУКУЙ(2 * "ha")
ЗМІННА numbers = [1, 2]
ДРУКУЙ(numbers + 3)
ДРУКУЙ(numbers)
```

```text
Basil
----------
haha
1, 2, 3
1, 2
```

`list + list` adds the second list as one element. To join elements use [`РОЗШИР`](/Basil/en/reference/built-ins/#розшир). Other combinations of types give `Невірний оператор` ("wrong operator"), for example a number and a string:

```basil run error
ДРУКУЙ("Age: " + 12)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
Помилка під час виконання: Невірний оператор

ДРУКУЙ("Age: " + 12)
       ^^^^^^^^^^^^
```

Turn the number into a string: `"Age: " + РЯДОК(12)`.

## Comparison

`==`, `!=`, `<`, `>`, `<=`, `>=` give `ПРАВДА` or `НЕПРАВДА`.

- `==` and `!=` work for any values. Integers, floats and booleans compare by magnitude, other different types are not equal, lists compare element by element, a function equals only itself.
- `<`, `>`, `<=`, `>=` work only for two numbers or two strings. Strings compare by character codes: capitals come before small letters, and `є`, `і`, `ї` come after `я`.

```basil run
ДРУКУЙ(1 == 1.0)
ДРУКУЙ("1" == 1)
ДРУКУЙ([1, [2]] == [1, [2]])
ДРУКУЙ("abc" < "abd")
ДРУКУЙ("я" < "і")
ДРУКУЙ(3 != 4)
```

```text
ПРАВДА
НЕПРАВДА
ПРАВДА
ПРАВДА
ПРАВДА
ПРАВДА
```

Chains run left to right: `3 < 2 < 3` is `(3 < 2) < 3`, that is `0 < 3`.

```basil run
ДРУКУЙ(3 < 2 < 3)
```

```text
ПРАВДА
```

## Logic

`ТА` (and), `АБО` (or), `НЕ` (not). `ТА` and `АБО` compute the right side only when needed and return **one of the operands**. `НЕ` returns a boolean.

```basil run
ДРУКУЙ(1 ТА 2)
ДРУКУЙ(0 ТА 1 / 0)
ДРУКУЙ("" АБО "guest")
ДРУКУЙ(НЕ [])
```

```text
2
0
guest
ПРАВДА
```

## Precedence

From weakest to strongest:

1. `АБО`
2. `ТА`
3. `НЕ`
4. `==` `!=` `<` `>` `<=` `>=`
5. `+` `-`
6. `*` `/` `%`
7. unary `+` `-`
8. `^` (right to left)
9. call `f()` and index `x[i]`

Parentheses change the order.

```basil run
ДРУКУЙ(2 + 3 * 4)
ДРУКУЙ((2 + 3) * 4)
ДРУКУЙ(-2 ^ 2)
ДРУКУЙ(2 ^ 3 ^ 2)
ДРУКУЙ(НЕ 1 == 2)
```

```text
14
20
-4
512
ПРАВДА
```
