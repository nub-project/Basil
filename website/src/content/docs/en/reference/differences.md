---
title: Moving from 2.0
description: What changed in Basil 3.0 and how to rewrite old programs.
---

Basil 3.0 is incompatible with 2.0: the old words are gone without aliases, so programs must be rewritten.

## Words

| In 2.0 | In 3.0 |
| --- | --- |
| `ІНАКШЕ_ЯКЩО` | `А_ЯКЩО` |
| `ЗУПИНИТИ` | `ПЕРЕРВИ` |
| `ПРОДОВЖИТИ` | `ДАЛІ` |
| `ПОВЕРНУТИ` | `ПОВЕРНИ` |
| `ТАКОЖ` | `ТА` |
| `БРЕХНЯ` | `НЕПРАВДА` |
| `НІЩО` | `НІЧОГО` |
| `ДРУК` | `ДРУКУЙ` |
| `ВВІД` | `ЗАПИТАЙ` |
| `ВВІД_ЧИСЛА` | `ЦІЛЕ(ЗАПИТАЙ())` or `ДІЙСНЕ(ЗАПИТАЙ())` |
| `ОТРИМАТИ`, `ЗАПУСК` | `ПІДКЛЮЧИ` |
| `ДРУК_РЕЗУЛЬТАТУ` | `РЯДОК` |
| `ЧИ_МАСИВ` | `ЧИ_СПИСОК` |
| `ДОДАТИ` | `ДОДАЙ` |
| `ВИЛУЧИТИ` | `ВИЛУЧИ` |
| `РОЗШИРИТИ` | `РОЗШИР` |

New: `СЕРЕД`, `ПЕРЕКОНАЙСЯ`, `ЦІЛЕ`, `ДІЙСНЕ`, `ВИПАДКОВЕ`, `ТЕСТ`.

## Behaviour

| Topic | In 2.0 | In 3.0 |
| --- | --- | --- |
| List element | `list / 1` | `list[1]`; `/` only divides numbers |
| Changing a variable | `ЗМІННА x = …` again | `x = …`; `ЗМІННА` in a function creates its own |
| Scope | by the place of the call | by the place of declaration |
| `list + x` | changed the list | creates a new one |
| `-` and `*` on lists | removal and joining | gone: `ВИЛУЧИ`, `РОЗШИР` |
| Booleans | printed as numbers | `ПРАВДА` and `НЕПРАВДА` |
| `ЯКЩО`, loops | had values | statements only |
| Including | a function call with parentheses | a statement: `ПІДКЛЮЧИ "a.basil"` |
| A bad number | `ВВІД_ЧИСЛА` asked again | `ЦІЛЕ` gives an error |
| Comment after code | broke the program | allowed |
| `ЯКЩО … ТОДІ; action` without `КІНЕЦЬ` | a one-line condition | `;` opens a block: remove the `;` |
| Unclosed block | silently swallowed the next lines | an error |
| `ПОВЕРНИ` outside a function | `ПОВЕРНУТИ` was accepted | a syntax error |
| `\n` and other escapes | did not work | work; unknown ones are errors |

Example. Before:

```basil
ЗМІННА Numbers = [1, 2]
ЯКЩО Numbers / 0 == 1 ТАКОЖ ПРАВДА ТОДІ
    ДРУК("one")
КІНЕЦЬ
ЗМІННА First = ВИЛУЧИТИ(Numbers, 0)
```

After:

```basil run
ЗМІННА numbers = [1, 2]
ЯКЩО numbers[0] == 1 ТА ПРАВДА ТОДІ
    ДРУКУЙ("one")
КІНЕЦЬ
ЗМІННА first = ВИЛУЧИ(numbers, 0)
```

```text
one
```

## The interpreter

- Installation from [release files](/Basil/en/getting-started/installation/) replaces the `ІНІЦІАЛІЗАЦІЯ` and `ДЕІНІЦІАЛІЗАЦІЯ` commands and building with pyinstaller.
- The file commands `ЦТ`, `ВТ`, `ЗТ`, `СФ`, `СТ`, the `БАЗА` command, the banner and the English command aliases are gone.
- The `colorama` package is not needed; Python 3.12+ is.
- New commands: [`--check`, `format`, `test`, `lsp`](/Basil/en/getting-started/command-line/).
- An error ends the program with code `1`, not `0`.
