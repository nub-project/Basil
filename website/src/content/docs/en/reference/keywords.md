---
title: Keywords and built-in functions
description: The complete list of reserved words, constants and built-in functions in Basil.
---

## Keywords

| Word | Purpose |
| --- | --- |
| `ЗМІННА` | Declares a variable and changes its value |
| `ЯКЩО`, `ІНАКШЕ_ЯКЩО`, `ІНАКШЕ` | Condition (if, else if, else) |
| `ТОДІ` | Starts the body of a condition, loop or function |
| `ДЛЯ`, `ДО`, `КРОК` | Counting loop |
| `ПОКИ` | Loop with a condition |
| `ФУНКЦІЯ` | Declares a function |
| `ПОВЕРНУТИ` | Returns a value from a function |
| `ЗУПИНИТИ` | Leaves a loop |
| `ПРОДОВЖИТИ` | Jumps to the next iteration. Does not work at the moment, see [limitations](../limitations/) |
| `КІНЕЦЬ` | End of a multi-line block |
| `ТАКОЖ`, `АБО`, `НЕ` | Logical operators and, or, not |

## Constants

| Name | Value |
| --- | --- |
| `ПРАВДА` | `1` |
| `БРЕХНЯ` | `0` |
| `НІЩО` | `0` |
| `ПІ` | `3.141592653589793` |

## Built-in functions

| Function | What it does |
| --- | --- |
| `ДРУК(value)` | Prints a value |
| `ДРУК_РЕЗУЛЬТАТУ(value)` | Returns the value as a string without printing |
| `ВВІД()` | Reads a string from the keyboard |
| `ВВІД_ЧИСЛА()` | Reads a number, asks again on error |
| `ЧИ_ЧИСЛО(value)` | `1` if it is a number |
| `ЧИ_РЯДОК(value)` | `1` if it is a string |
| `ЧИ_МАСИВ(value)` | `1` if it is an array |
| `ЧИ_ФУНКЦІЯ(value)` | `1` if it is a function |
| `ДОДАТИ(array, value)` | Appends an element |
| `ВИЛУЧИТИ(array, index)` | Removes an element and returns it |
| `РОЗШИРИТИ(array, other)` | Appends the elements of another array |
| `ДОВЖИНА(array)` | Number of elements |
| `ЗАПУСК("file")` | Runs a file |
| `ОТРИМАТИ("file")` | Runs a file, path relative to the current file's folder |
