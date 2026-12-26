---
title: Formatter
description: One code style with basil format.
---

`basil format` rewrites `.basil` files in one style.

```basil title="messy.basil"
ЗМІННА   x=1+ -2   # comment
ЯКЩО x<0 ТОДІ
  ДРУКУЙ ( [1,2] [0] )
КІНЕЦЬ
```

```bash run
basil format messy.basil --stdout
```

```text
ЗМІННА x = 1 + -2  # comment
ЯКЩО x < 0 ТОДІ
    ДРУКУЙ([1, 2][0])
КІНЕЦЬ
```

The formatter changes only the spaces within a line, the indentation of blocks and empty lines (no more than two in a row). Comments stay, lines are not wrapped, `;` is not replaced. Running it again changes nothing, and the program behaves the same. A file with a syntax error is left alone.

## The command

| Call | What it does |
| --- | --- |
| `basil format` | formats all `.basil` files in the current folder and subfolders |
| `basil format file.basil folder` | formats the given files and folders |
| `basil format --check` | lists files that would change and writes nothing |
| `basil format file.basil --stdout` | prints the result for one file |
| `basil format -` | reads standard input and writes the result to standard output |

```bash run error
basil format messy.basil --check
```

```text
messy.basil
```

<!-- stdin
ДРУКУЙ( 1 )
-->

```bash run
basil format -
```

```text
ДРУКУЙ(1)
```

Code `0` means success; `1` that `--check` found changes, there is a syntax error or a file could not be read or written; `2` a wrong call.

## .editorconfig

The formatter reads `.editorconfig` from the file's folder upwards. Sections: `[*]`, `[**]`, `[*.basil]`, `[*.{basil,txt}]`; other patterns are ignored.

| Key | Values | Default |
| --- | --- | --- |
| `indent_style` | `space`, `tab` | `space` |
| `indent_size` | a number or `tab` | `4` |
| `tab_width` | a number | used when `indent_size = tab` |
| `end_of_line` | `lf`, `crlf` | `lf` |
| `insert_final_newline` | `true`, `false` | `true` |
| `trim_trailing_whitespace` | `true`, `false` | `true` |

```ini
root = true

[*.basil]
indent_size = 2
```

Without `end_of_line = crlf` the formatter writes `\n` line endings.
