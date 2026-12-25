# Progress notes

Facts for later sessions that the code does not show.

- The machine is Windows with a cp1251 locale: always pass `encoding="utf-8"` when opening files and
  in tests that start subprocesses.
- The interactive mode went away with `src/shell.py`; `basil` without a file only prints usage
  until `repl.py` is written.
