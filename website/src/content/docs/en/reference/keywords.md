---
title: Keywords
description: All reserved words of Basil with examples.
---

Keywords are written in capitals and cannot be names. The language has no other words.

| Word | Meaning | Example |
| --- | --- | --- |
| `ЗМІННА` | declare a variable | `ЗМІННА x = 1` |
| `ЯКЩО` | if | `ЯКЩО x ТОДІ ДРУКУЙ(x)` |
| `А_ЯКЩО` | else if | `… А_ЯКЩО x > 1 ТОДІ …` |
| `ІНАКШЕ` | else | `… ІНАКШЕ ДРУКУЙ(0)` |
| `ТОДІ` | then: opens a body | `ПОКИ x ТОДІ` |
| `КІНЕЦЬ` | end of a block | `КІНЕЦЬ` |
| `ДЛЯ` | for | `ДЛЯ i = 0 ДО 5 ТОДІ` |
| `ДО` | to: bound, excluded | `ДО 10` |
| `КРОК` | step | `КРОК 2` |
| `СЕРЕД` | in: walk a list or string | `ДЛЯ x СЕРЕД [1, 2] ТОДІ` |
| `ПОКИ` | while | `ПОКИ x < 3 ТОДІ` |
| `ПЕРЕРВИ` | break | `ЯКЩО x ТОДІ ПЕРЕРВИ` |
| `ДАЛІ` | continue | `ЯКЩО x ТОДІ ДАЛІ` |
| `ФУНКЦІЯ` | function | `ФУНКЦІЯ f(a) -> a` |
| `ПОВЕРНИ` | return | `ПОВЕРНИ x` |
| `ТА` | and | `x > 0 ТА x < 9` |
| `АБО` | or | `x == 1 АБО x == 2` |
| `НЕ` | not | `НЕ x` |
| `ПРАВДА` | true, 1 in arithmetic | `ЗМІННА yes = ПРАВДА` |
| `НЕПРАВДА` | false, 0 in arithmetic | `ЗМІННА no = НЕПРАВДА` |
| `НІЧОГО` | nothing | `x == НІЧОГО` |
| `ПІДКЛЮЧИ` | include another file | `ПІДКЛЮЧИ "a.basil"` |
| `ПЕРЕКОНАЙСЯ` | error if the condition is false | `ПЕРЕКОНАЙСЯ x > 0` |
| `ТЕСТ` | test block, a keyword only in `*.test.basil` | `ТЕСТ "name" ТОДІ` |

All together in one program:

```basil title="words.basil"
ФУНКЦІЯ find(list)
    ЗМІННА found = НІЧОГО
    ДЛЯ x СЕРЕД list ТОДІ
        ЯКЩО x < 0 ТОДІ
            ДАЛІ
        А_ЯКЩО x > 9 АБО НЕ x ТОДІ
            ПЕРЕРВИ
        ІНАКШЕ
            found = x
        КІНЕЦЬ
    КІНЕЦЬ
    ПОВЕРНИ found
КІНЕЦЬ

ЗМІННА i = 0
ПОКИ i < 10 ТА ПРАВДА ТОДІ
    i = i + 5
КІНЕЦЬ
ДЛЯ k = 0 ДО 4 КРОК 2 ТОДІ ДРУКУЙ(k)
ПЕРЕКОНАЙСЯ i != НЕПРАВДА
ДРУКУЙ(find([-1, 3, 7, 12, 5]))
```

```bash run
basil words.basil
```

```text
0
2
7
```

For `ПІДКЛЮЧИ` and `ТЕСТ` see [Modules](/Basil/en/language/modules/) and [Tests](/Basil/en/tools/testing/).
