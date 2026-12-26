---
title: How the language works
description: The basic rules of writing Basil programs.
---

A Basil program is a sequence of **statements** (commands). This section goes from the simplest:

1. [Values and types](/Basil/en/language/values-and-types/)
2. [Operators](/Basil/en/language/operators/)
3. [Strings](/Basil/en/language/strings/)
4. [Control flow](/Basil/en/language/control-flow/)
5. [Functions](/Basil/en/language/functions/)
6. [Lists](/Basil/en/language/lists/)
7. [Modules](/Basil/en/language/modules/)

## Rules of writing

- A file ends in `.basil` and is UTF-8 (with or without BOM). Line endings are `\n` or `\r\n`.
- Statements are separated by a new line or `;`. Both mean the same.
- `#` starts a comment that runs to the end of the line.
- Indentation means nothing: `ТОДІ` or a function header starts a block and `КІНЕЦЬ` ends it. Four spaces of indentation keep the code readable, and the [formatter](/Basil/en/tools/format/) adds them.
- One statement takes one line. An expression, call or list cannot continue on the next line, even inside brackets.
- Case matters: `age` and `Age` are different names, and `якщо` is not a word of the language.

```basil run
# A comment line
ЗМІННА age = 12; ДРУКУЙ(age)  # two statements on one line
```

```text
12
```

## Names

Names of variables and functions use Latin and Ukrainian letters, digits and `_`, and do not start with a digit. The apostrophe and Russian letters such as `ы` are not allowed. Reserved [keywords](/Basil/en/reference/keywords/) cannot be names. The names of [built-in functions](/Basil/en/reference/built-ins/) are not reserved.

```basil run
ЗМІННА _counter2 = 1
ДРУКУЙ(_counter2)
```

```text
1
```
