---
title: Errors
description: How to read error messages and what they mean.
---

Messages are in Ukrainian: the kind and reason, the file, the line number (`рядок`), the line itself and `^` under the place. A Python traceback never appears.

## Errors before running

Syntax errors of the file you run are found before execution, so none of its lines runs. A file named in [`ПІДКЛЮЧИ`](/Basil/en/language/modules/) is checked only when execution reaches that line: everything above has already run.

| Kind | Meaning | Example cause |
| --- | --- | --- |
| `Невірний синтаксис` | invalid syntax | a block without `КІНЕЦЬ`, `ПЕРЕРВИ` outside a loop |
| `Недопустимий символ` | illegal character | `@`, `.` before a number |
| `Очікуваний символ` | expected character | `!` without `=` |
| `Помилка в рядку` | string error | unclosed quote, unknown escape |

```basil run error
ДРУКУЙ("first")
ПОВЕРНИ 1
```

```text
Невірний синтаксис: 'ПОВЕРНИ' можна писати лише у функції
Файл програма.basil, рядок 2


ПОВЕРНИ 1
^^^^^^^
```

## Runtime errors

Besides the place, a **call trace** (`Відстеження викликів`) shows the chain of functions that led to it. The newest call is at the bottom.

```basil run error
ФУНКЦІЯ divide(a, b) -> a / b

ФУНКЦІЯ average(sum, count)
    ПОВЕРНИ divide(sum, count)
КІНЕЦЬ

ДРУКУЙ(average(10, 0))
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 7, у <програма>
  Файл програма.basil, рядок 4, у average
  Файл програма.basil, рядок 1, у divide
Помилка під час виконання: Ділення на нуль

ФУНКЦІЯ divide(a, b) -> a / b
                            ^
```

In deep recursion the middle of the chain is skipped; the first 10 and last 10 calls stay.

| Message | When |
| --- | --- |
| `'x' не було визначено` | reading an undeclared variable |
| `'x' не оголошено: спершу напишіть 'ЗМІННА x = …'` | assigning to an undeclared one |
| `Невірний оператор` | an action on unsuitable types, calling a non-function |
| `Ділення на нуль` | `/` or `%` by zero |
| `Індекс за межами: довжина дорівнює N` | `x[i]` outside a list or string |
| `Індекс має бути цілим числом` | a fractional or non-numeric index |
| `Індексувати можна лише список або рядок` | `x[i]` on another type |
| `Перебирати можна лише список або рядок` | `ДЛЯ … СЕРЕД` on another type |
| `Крок циклу не може дорівнювати нулю` | `КРОК 0` |
| `Межі та крок циклу мають бути числами` | a string instead of a number in `ДЛЯ` |
| `N занадто мало/багато аргументів передано в …` | too few or too many arguments |
| `Перший аргумент має бути списком`, `Другий аргумент має бути списком` | the first or second argument of a list function is not a list |
| `Другий аргумент має бути числом`, `Елемент за цим індексом не може бути видалений …` | a bad index in `ВИЛУЧИ` |
| `Аргумент має бути списком або рядком` | `ДОВЖИНА` of another type |
| `Межі мають бути цілими числами`, `Нижня межа більша за верхню` | bad bounds of `ВИПАДКОВЕ` |
| `Нуль не можна підносити до від'ємного степеня`, `Від'ємне число не можна підносити до дробового степеня` | an impossible power |
| `… не є числом` | `ЦІЛЕ` or `ДІЙСНЕ` could not read a number |
| `Введення закінчилося, читати більше нічого` | `ЗАПИТАЙ` after the end of input |
| `Перевірка не пройшла` | `ПЕРЕКОНАЙСЯ` with a false condition |
| `Надто глибока рекурсія: …` | more than 2000 nested calls |
| `Число надто велике`, `Недостатньо пам'яті` | limits of the computer |

A program cannot catch an error: it stops execution, exit code `1`.
