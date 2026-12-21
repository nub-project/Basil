---
title: Known limitations
description: Current quirks and bugs of the interpreter worth knowing about.
---

These are not rules of the language, but the interpreter's current behaviour. Some of them will probably be fixed, and then they will disappear from this page.

## Comments

- Put a comment on its own line. A comment after code swallows the line break, and the next line merges with the current one.
- Do not make a comment the last line of a file: the interpreter hangs.

```basil
# This is correct
ДРУК(1)
```

## ПРОДОВЖИТИ does not work

The word `ПРОДОВЖИТИ` is reserved, but the parser looks for a different word, so using it gives a syntax error. Use `ЗУПИНИТИ` or rewrite the condition.

## Strings

- The `\n` escape does not work: the `\` disappears and `"a\nb"` prints as `anb`. To print several lines, call `ДРУК` several times.
- A number cannot be added to a string: `"Number: " + 5` is an error.

## Names

Names consist of Latin and Ukrainian letters, digits and `_`. An apostrophe (as in "ім'я") is not allowed.

## Case

Basil is case-sensitive. Keywords, constants and built-in functions are written in uppercase: `ПРАВДА`, not `правда`; `ВВІД_ЧИСЛА`, not `ввід_числа`.
