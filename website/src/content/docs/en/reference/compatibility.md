---
title: Compatibility
description: Supported Python versions and files.
---

## Python and systems

Python 3.12 or newer is required. Basil uses no third-party libraries. It runs on Linux, macOS and Windows.

## Files

Programs are UTF-8, with or without BOM, with `\n` or `\r\n` line endings. The same rule applies to `basil format`, `basil test` and `basil lsp`.

```basil run
ДРУКУЙ("UTF-8: ґ є і ї")
```

```text
UTF-8: ґ є і ї
```

## Language versions

Version 3.0.0 is incompatible with 2.0: [how to move](/Basil/en/reference/differences/). `basil --version` shows the current version.

Do not rely in programs on the exact text of error messages: it may be refined.
