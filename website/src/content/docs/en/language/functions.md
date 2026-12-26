---
title: Functions
description: Declaring, calling, returning, closures and recursion.
---

## Declaring and calling

```basil run
ФУНКЦІЯ area(width, height)
    ПОВЕРНИ width * height
КІНЕЦЬ

ДРУКУЙ(area(3, 4))
```

```text
12
```

A function of one expression is written with `->`. Its value is the value of the expression:

```basil run
ФУНКЦІЯ square(x) -> x ^ 2
ДРУКУЙ(square(5))
```

```text
25
```

`->` takes an expression, not a statement: `-> x = 1` is not allowed.

## ПОВЕРНИ

`ПОВЕРНИ value` (return) ends the function at once. Without a value, or when execution reaches `КІНЕЦЬ`, the function returns `НІЧОГО`. Outside a function `ПОВЕРНИ` is a syntax error.

```basil run
ФУНКЦІЯ first_negative(list)
    ДЛЯ x СЕРЕД list ТОДІ
        ЯКЩО x < 0 ТОДІ ПОВЕРНИ x
    КІНЕЦЬ
КІНЕЦЬ

ДРУКУЙ(first_negative([3, -2, -7]))
ДРУКУЙ(first_negative([1]))
```

```text
-2
НІЧОГО
```

## Arguments

The number of arguments must equal the number of parameters. There are no default values. `занадто мало` means "too few":

```basil run error
ФУНКЦІЯ two(a, b) -> a
two(1)
```

```text
Відстеження викликів (найновіший виклик останній):
  Файл програма.basil, рядок 2, у <програма>
Помилка під час виконання: 1 занадто мало аргументів передано в <функція two>


two(1)
^^^^^
```

Lists are passed without copying: a change inside the function is visible outside.

```basil run
ФУНКЦІЯ add(list)
    ДОДАЙ(list, "new")
КІНЕЦЬ

ЗМІННА things = ["old"]
add(things)
ДРУКУЙ(things)
```

```text
old, new
```

## Functions as values

A function without a name is a value: you can store, pass or return it. Calls chain: `f()()`, `a[0](1)`.

```basil run
ФУНКЦІЯ apply(action, x) -> action(x)

ЗМІННА double = ФУНКЦІЯ (x) -> x * 2
ДРУКУЙ(apply(double, 21))

ЗМІННА actions = [double]
ДРУКУЙ(actions[0](5))

ДРУКУЙ(double)
```

```text
42
10
<функція <анонімний>>
```

## Closures

A function remembers the variables of the place where it was declared, the variables themselves and not copies.

```basil run
ФУНКЦІЯ counter()
    ЗМІННА n = 0
    ПОВЕРНИ ФУНКЦІЯ ()
        n = n + 1
        ПОВЕРНИ n
    КІНЕЦЬ
КІНЕЦЬ

ЗМІННА next = counter()
ДРУКУЙ(next())
ДРУКУЙ(next())
```

```text
1
2
```

## Recursion

A function may call itself. Up to 2000 nested calls are allowed; deeper is an error.

```basil run
ФУНКЦІЯ factorial(n)
    ЯКЩО n <= 1 ТОДІ ПОВЕРНИ 1
    ПОВЕРНИ n * factorial(n - 1)
КІНЕЦЬ

ДРУКУЙ(factorial(20))
```

```text
2432902008176640000
```
