---
title: Getting started
description: What Basil is and where to begin if you have never programmed.
---

Basil is a small programming language whose words are Ukrainian. A **program** is a text with commands that the computer runs one after another, from top to bottom. Basil programs are saved in files ending in `.basil`.

```basil run
ЗМІННА shopping = ["bread", "milk", "apples"]

ДЛЯ item СЕРЕД shopping ТОДІ
    ДРУКУЙ("Buy: " + item)
КІНЕЦЬ
```

```text
Buy: bread
Buy: milk
Buy: apples
```

You do not need to know another programming language. Error messages and tool output are in Ukrainian; these pages explain them.

Where to begin:

1. [Install Basil](/Basil/en/getting-started/installation/).
2. Write your [first program](/Basil/en/getting-started/first-program/).
3. Follow the [tutorial](/Basil/en/getting-started/tutorial/): it builds a small game from nothing.
4. Then read [The language](/Basil/en/language/).

If you already program, [How the language works](/Basil/en/language/) and the [word table](/Basil/en/reference/keywords/) are enough. If you wrote Basil 2.0, start with [Moving from 2.0](/Basil/en/reference/differences/).
