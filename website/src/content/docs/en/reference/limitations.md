---
title: Limitations
description: What Basil does not have.
---

Basil is small on purpose. The known limits:

- no dictionaries, classes, sets or tuples;
- no assignment by index (`list[0] = 1`) and no slices;
- no error handling: any error stops the program;
- no standard library: no files, network or time;
- programs receive no command line arguments;
- no default parameter values and no variable number of arguments;
- no compound assignments such as `+=`;
- an expression, call or list cannot continue on the next line;
- numbers cannot be written as `.5` or `1e3`;
- strings only in double quotes and on one line, with no value interpolation;
- strings compare by character codes, not by the Ukrainian alphabet;
- at most 2000 nested function calls;
- no PyPI package and no standalone executable without Python;
- no [VS Code extension](/Basil/en/tools/editors/) for 3.0.

Instead of assigning by index, build a new list:

```basil run
ЗМІННА old = [1, 2, 3]
ЗМІННА new = []
ДЛЯ i = 0 ДО ДОВЖИНА(old) ТОДІ
    ЯКЩО i == 0 ТОДІ
        ДОДАЙ(new, 100)
    ІНАКШЕ
        ДОДАЙ(new, old[i])
    КІНЕЦЬ
КІНЕЦЬ
ДРУКУЙ(new)
```

```text
100, 2, 3
```
