# Basil

Маленька імперативна мова програмування з українськими словами та власним інтерпретатором на
Python. Product details are in docs/SPEC.md, the plan in docs/TODO.md, discoveries in
docs/PROGRESS.md, terms in docs/GLOSSARY.md.

Basil is one of the NUB family (Nickel, Udav, Basil). `../Udav` is the closest model: the same
language of implementation, layout, command line, release files and site.

## Commands

- Run: `python tools/basil.py test/run/<name>.basil` (after the first task in docs/TODO.md)
- Test: `python -m unittest discover -t . -s test`
- Site: `npm --prefix website run build`

## Layout

- `src/basil/` — the language: interpreter and tools
- `test/` — unittest; `test/run/` holds `.basil` programs, each with `<name>.expected` and, if it
  reads input, `<name>.stdin`
- `tools/` — helper scripts; `tools/basil.py` runs Basil from the repository
- `website/` — Starlight site, Ukrainian at the root, English in `en/`

## Conventions

- `main` is merged only by the user, or when the user asks. Pushing `main` publishes the site and,
  once the release workflow exists, a release. Never push. Work happens on `type/description`
  branches cut from `dev` and merged back into `dev`.
- Commit messages are a Conventional Commit subject only: no body, no trailers, no co-author.
  Types: feat, fix, refactor, chore, docs, test, style, perf.
- No third-party runtime dependencies. Python 3.12 is the minimum, so do not use newer features.
- The word table in docs/SPEC.md is approved by the user. Do not add or rename words.
- Error messages and CLI output are Ukrainian.
- While 3.0.0 is being built, the README and the site are rewritten by their own task at the end.
  After that, a change in behaviour updates the site in both languages in the same task.
- Code follows PEP 8: four spaces, not the two of the old sources.
