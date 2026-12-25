# Progress notes

Facts for later sessions that the code does not show.

- The machine is Windows with a cp1251 locale: always pass `encoding="utf-8"` when opening files and
  in tests that start subprocesses.
- `test/п_*.basil` are the only example programs of the old language; `п_8` imports `п_7`.
