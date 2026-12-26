---
title: Editors
description: Errors, go to definition, hover and formatting in your editor through basil lsp.
---

`basil lsp` starts a language server that your editor talks to over the [Language Server Protocol](https://microsoft.github.io/language-server-protocol/). The server checks syntax the same way as `basil --check` and never runs the program.

| Feature | What you get |
| --- | --- |
| Errors | Syntax errors while you type, before saving. |
| Go to definition | To a variable, function, parameter, and to the file named in `ПІДКЛЮЧИ`. |
| Document outline | Functions, tests and top-level variables. |
| Hover | An explanation of keywords and built-ins, the header of your functions. |
| Formatting | The same result as [`basil format`](/Basil/en/tools/format/), `.editorconfig` included. |

While a file has a syntax error, definition and outline answer from the last version that could be read.

Not provided: completion, type or name checks before running. Hover texts are in Ukrainian.

## VS Code

Install the [Basil extension](https://github.com/nub-project/Basil_VS_Code): the `.vsix` file is on the [releases page](https://github.com/nub-project/Basil_VS_Code/releases). It gives highlighting, snippets and everything in the table above. The extension runs `basil` from `PATH`; if the command is somewhere else, set `basil.path`. To format on save:

```json
"[basil]": { "editor.formatOnSave": true }
```

## Other editors

Point your editor's LSP client at `basil lsp` for `.basil` files. The server talks over standard input and output. For example, in Neovim 0.11+:

```lua
vim.filetype.add({ extension = { basil = 'basil' } })
vim.lsp.config('basil', { cmd = { 'basil', 'lsp' }, filetypes = { 'basil' } })
vim.lsp.enable('basil')
```
