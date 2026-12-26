---
title: Built-in names
description: Every built-in function and constant with arguments, result and errors.
---

These names are available without declaration. They are not reserved: your own `ЗМІННА` with such a name shadows the built-in. A wrong number of arguments is an error for all of them.

## ДРУКУЙ

`ДРУКУЙ(x)` (print): prints one value and ends the line. Returns `НІЧОГО`. A list is printed without brackets, elements separated by commas.

```basil run
ДРУКУЙ("Total")
ДРУКУЙ([1, 2])
```

```text
Total
1, 2
```

## ЗАПИТАЙ

`ЗАПИТАЙ()` (ask): reads a line of input without the line ending. Returns a string and prints no prompt. Error: the input has ended.

```basil title="input.basil"
ЗМІННА answer = ЗАПИТАЙ()
ДРУКУЙ("You typed: " + answer)
```

<!-- stdin
abc
-->

```bash run
basil input.basil
```

```text
abc
You typed: abc
```

## ЦІЛЕ

`ЦІЛЕ(x)` (integer): an integer from a number or string. A float is truncated towards zero. Error: the value is not a number, including the string `"3.9"`.

```basil run
ДРУКУЙ(ЦІЛЕ("15") + 1)
ДРУКУЙ(ЦІЛЕ(-3.9))
```

```text
16
-3
```

```basil run error
ЦІЛЕ("3.9")
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
  Файл програма.basil, рядок 1, у ЦІЛЕ
Помилка під час виконання: "3.9" не є числом

ЦІЛЕ("3.9")
^^^^^^^^^^
```

## ДІЙСНЕ

`ДІЙСНЕ(x)` (float): a float from a number or string (the string may have an exponent, as `"1e3"`). Error: the value is not a number.

```basil run
ДРУКУЙ(ДІЙСНЕ("2"))
ДРУКУЙ(ДІЙСНЕ("1e3"))
```

```text
2.0
1000.0
```

## РЯДОК

`РЯДОК(x)` (string): any value as a string, the way `ДРУКУЙ` would print it.

```basil run
ДРУКУЙ("n=" + РЯДОК(5))
ДРУКУЙ(РЯДОК(ПРАВДА) + " / " + РЯДОК(НІЧОГО))
```

```text
n=5
ПРАВДА / НІЧОГО
```

## ДОВЖИНА

`ДОВЖИНА(x)` (length): number of elements of a list or characters of a string. Error: another type.

```basil run
ДРУКУЙ(ДОВЖИНА([1, 2, 3]))
ДРУКУЙ(ДОВЖИНА("їжак"))
```

```text
3
4
```

## ДОДАЙ

`ДОДАЙ(list, x)` (add): appends `x` to the same list. Returns `НІЧОГО`. Error: the first argument is not a list.

```basil run
ЗМІННА l = [1]
ДОДАЙ(l, 2)
ДРУКУЙ(l)
```

```text
1, 2
```

## ВИЛУЧИ

`ВИЛУЧИ(list, index)` (remove): removes an element from the same list and returns it. A negative index counts from the end. Errors: not a list, the index is not an integer or is out of range.

```basil run
ЗМІННА l = ["a", "b", "c"]
ДРУКУЙ(ВИЛУЧИ(l, -1))
ДРУКУЙ(l)
```

```text
c
a, b
```

```basil run error
ВИЛУЧИ([1], 5)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
  Файл програма.basil, рядок 1, у ВИЛУЧИ
Помилка під час виконання: Елемент за цим індексом не може бути видалений зі списку, оскільки індекс виходить за межі

ВИЛУЧИ([1], 5)
^^^^^^^^^^^^^
```

## РОЗШИР

`РОЗШИР(list, other)` (extend): appends all elements of another list. Returns `НІЧОГО`. Error: either argument is not a list.

```basil run
ЗМІННА l = [1]
РОЗШИР(l, [2, 3])
ДРУКУЙ(l)
```

```text
1, 2, 3
```

## Type checks

`ЧИ_ЧИСЛО(x)` (is number), `ЧИ_РЯДОК(x)` (is string), `ЧИ_СПИСОК(x)` (is list), `ЧИ_ФУНКЦІЯ(x)` (is function) return `ПРАВДА` or `НЕПРАВДА`. A boolean is a number. A built-in function is a function too.

```basil run
ДРУКУЙ(ЧИ_ЧИСЛО(ПРАВДА))
ДРУКУЙ(ЧИ_РЯДОК("5"))
ДРУКУЙ(ЧИ_СПИСОК("5"))
ДРУКУЙ(ЧИ_ФУНКЦІЯ(ДРУКУЙ))
```

```text
ПРАВДА
ПРАВДА
НЕПРАВДА
ПРАВДА
```

## ВИПАДКОВЕ

`ВИПАДКОВЕ(from, to)` (random): a random integer, both ends included. Errors: the bounds are not integers, `from` is greater than `to`.

```basil run
ЗМІННА die = ВИПАДКОВЕ(1, 6)
ДРУКУЙ(die >= 1 ТА die <= 6)
```

```text
ПРАВДА
```

```basil run error
ВИПАДКОВЕ(6, 1)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
  Файл програма.basil, рядок 1, у ВИПАДКОВЕ
Помилка під час виконання: Нижня межа більша за верхню

ВИПАДКОВЕ(6, 1)
^^^^^^^^^^^^^^
```

## ПІ

`ПІ`: the constant π.

```basil run
ДРУКУЙ(ПІ)
ДРУКУЙ(ПІ * 2 ^ 2)
```

```text
3.141592653589793
12.566370614359172
```
