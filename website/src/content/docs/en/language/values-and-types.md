---
title: Values and types
description: Numbers, booleans, strings, lists, functions and НІЧОГО; variables and scope.
---

## Types of values

| Type | Written as | Checked with |
| --- | --- | --- |
| Integer | `42` | `ЧИ_ЧИСЛО` |
| Float | `3.5` | `ЧИ_ЧИСЛО` |
| Boolean | `ПРАВДА`, `НЕПРАВДА` | `ЧИ_ЧИСЛО` |
| String | `"text"` | `ЧИ_РЯДОК` |
| List | `[1, "two"]` | `ЧИ_СПИСОК` |
| Function | `ФУНКЦІЯ (x) -> x` | `ЧИ_ФУНКЦІЯ` |
| Nothing | `НІЧОГО` | comparison `== НІЧОГО` |

```basil run
ДРУКУЙ(42)
ДРУКУЙ(3.5)
ДРУКУЙ(ПРАВДА)
ДРУКУЙ("text")
ДРУКУЙ([1, "two"])
ДРУКУЙ(НІЧОГО)
```

```text
42
3.5
ПРАВДА
text
1, two
НІЧОГО
```

## Numbers

Integers can be of any length. A float has a point after digits: `3.5` or `2.`. `.5` and the exponent form `1e3` are not supported. A negative number is a minus before a number.

```basil run
ДРУКУЙ(2 ^ 70)
ДРУКУЙ(2.)
ДРУКУЙ(-5)
```

```text
1180591620717411303424
2.0
-5
```

## Booleans

`ПРАВДА` (true) and `НЕПРАВДА` (false) equal 1 and 0 in arithmetic and comparisons.

```basil run
ДРУКУЙ(ПРАВДА + ПРАВДА)
ДРУКУЙ(ПРАВДА == 1)
ДРУКУЙ(ЧИ_ЧИСЛО(НЕПРАВДА))
```

```text
2
ПРАВДА
ПРАВДА
```

### What counts as false

In conditions `НЕПРАВДА`, `НІЧОГО`, zero, an empty string and an empty list are false. Everything else is true.

```basil run
ДЛЯ value СЕРЕД [0, 0.0, "", [], НІЧОГО, 1, "0", [0]] ТОДІ
    ЯКЩО value ТОДІ ДРУКУЙ("true") ІНАКШЕ ДРУКУЙ("false")
КІНЕЦЬ
```

```text
false
false
false
false
false
true
true
true
```

## НІЧОГО

`НІЧОГО` (nothing) means there is no value. A function without `ПОВЕРНИ` returns it, and so do the built-ins `ДРУКУЙ`, `ДОДАЙ`, `РОЗШИР`.

```basil run
ФУНКЦІЯ empty()
КІНЕЦЬ

ДРУКУЙ(empty())
ДРУКУЙ(empty() == НІЧОГО)
```

```text
НІЧОГО
ПРАВДА
```

## Variables

`ЗМІННА name = value` creates a variable. `name = value` changes an existing one. Both are statements, not expressions.

```basil run
ЗМІННА counter = 0
counter = counter + 1
ДРУКУЙ(counter)
```

```text
1
```

A variable takes its type from the value, and a later assignment may change it. Assigning to an undeclared variable is an error (`не оголошено` means "not declared"):

```basil run error
total = 5
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
Помилка під час виконання: 'total' не оголошено: спершу напишіть 'ЗМІННА total = …'

total = 5
^^^^^
```

Reading a variable that does not exist is an error too (`не було визначено`, "was not defined"):

```basil run error
ДРУКУЙ(total)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 1, у <програма>
Помилка під час виконання: 'total' не було визначено

ДРУКУЙ(total)
       ^^^^^
```

## Scope

Only functions create a new scope. `ЯКЩО` and loops do not, so a variable declared inside them stays visible.

```basil run
ЯКЩО ПРАВДА ТОДІ
    ЗМІННА inside = 1
КІНЕЦЬ
ДРУКУЙ(inside)
```

```text
1
```

A function sees the variables of the place where it is **declared** and can change them by assignment. `ЗМІННА` inside a function creates its own variable and leaves the outer one alone.

```basil run
ЗМІННА x = 1

ФУНКЦІЯ change()
    x = 2
КІНЕЦЬ

ФУНКЦІЯ hide()
    ЗМІННА x = 100
КІНЕЦЬ

change()
hide()
ДРУКУЙ(x)
```

```text
2
```

A repeated `ЗМІННА` with the same name in the same scope replaces the value. The right side is computed first:

```basil run
ЗМІННА x = 1
ЗМІННА x = x + 1
ДРУКУЙ(x)
```

```text
2
```

The variable of `ДЛЯ` and a named function are created in the current scope; parameters live in the function's own.

A built-in name can be shadowed only by a declaration. `ДРУКУЙ = 5` without `ЗМІННА` is an error, while `ЗМІННА ПІ = 3` is allowed.
