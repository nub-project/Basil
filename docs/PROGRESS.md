# Progress notes

Facts for later sessions that the code does not show.

- The machine is Windows with a cp1251 locale: always pass `encoding="utf-8"` when opening files and
  in tests that start subprocesses.
- The working copy is CRLF (`core.autocrlf=true`): scripted edits that match `\n` in bytes fail.
