---
title: Lists
description: Creating, reading, changing and walking lists.
---

A **list** holds values in order, possibly of different types. It is written in square brackets on one line.

```basil run
ЗМІННА empty = []
ЗМІННА mixed = [1, "two", [3], ПРАВДА]
ДРУКУЙ(ДОВЖИНА(empty))
ДРУКУЙ(ДОВЖИНА(mixed))
```

```text
0
4
```

## Reading

`list[i]` reads an element, counting from 0; a negative index counts from the end. An index out of range or not an integer is an error.

```basil run
ЗМІННА numbers = [10, 20, 30]
ДРУКУЙ(numbers[0])
ДРУКУЙ(numbers[-1])
```

```text
10
30
```

`Індекс за межами` means "index out of range":

```basil run error
ЗМІННА numbers = [10, 20, 30]
ДРУКУЙ(numbers[3])
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 2, у <програма>
Помилка під час виконання: Індекс за межами: довжина дорівнює 3


ДРУКУЙ(numbers[3])
               ^
```

You cannot assign to an element (`numbers[0] = 1`).

## Changing

| Function | What it does |
| --- | --- |
| `ДОДАЙ(list, x)` | appends `x` |
| `ВИЛУЧИ(list, index)` | removes an element and returns it |
| `РОЗШИР(list, other)` | appends all elements of another list |

```basil run
ЗМІННА queue = ["Olia"]
ДОДАЙ(queue, "Ihor")
РОЗШИР(queue, ["Nina", "Marko"])
ДРУКУЙ(queue)
ДРУКУЙ(ВИЛУЧИ(queue, 0))
ДРУКУЙ(queue)
```

```text
Olia, Ihor, Nina, Marko
Olia
Ihor, Nina, Marko
```

## Copies and shared lists

Assignment does not copy a list: both names refer to the same one. `+` creates a new list, so `list + value` can be assigned back.

```basil run
ЗМІННА a = [1]
ЗМІННА b = a
ДОДАЙ(b, 2)
ДРУКУЙ(a)

ЗМІННА c = a + 3
ДРУКУЙ(a)
ДРУКУЙ(c)
```

```text
1, 2
1, 2
1, 2, 3
```

## Printing lists

`ДРУКУЙ` and `РЯДОК` write the elements separated by commas, without brackets or quotes, nested lists included. The interactive mode shows the structure:

<!-- stdin
[1, "two", [3]]
ВИХІД
-->

```bash run
basil
```

```text
БАЗА >> [1, "two", [3]]
[1, "two", [3]]
БАЗА >> ВИХІД
```

```basil run
ДРУКУЙ([1, "two", [3]])
```

```text
1, two, 3
```

## Walking

```basil run
ЗМІННА total = 0
ДЛЯ price СЕРЕД [5, 7, 8] ТОДІ
    total = total + price
КІНЕЦЬ
ДРУКУЙ(total)
```

```text
20
```
