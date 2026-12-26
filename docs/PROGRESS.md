# Progress notes

Facts for later sessions that the code does not show.

- The machine is Windows with a cp1251 locale: always pass `encoding="utf-8"` when opening files and
  in tests that start subprocesses.
- The working copy is CRLF (`core.autocrlf=true`): scripted edits that match `\n` in bytes fail.
- README and the installation pages already name the release files as Udav does
  (`basil-vX.Y.Z-{linux.deb,linux.rpm,linux.tar.gz,macos.tar.gz,windows.zip}`, `basil.pyz`, each
  archive holding a folder of its own name); the release task has to produce exactly these.
