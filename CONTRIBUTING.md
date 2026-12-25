# Contributing

Keep pull requests focused on one change, match the existing style, and run the test suite before asking for review.

```powershell
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
```

## Dependencies

`requirements.txt` and `requirements-dev.txt` pin every package to one version and its file hashes. Change the `.in` files, then regenerate both with [uv](https://docs.astral.sh/uv/):

```text
uv pip compile requirements.in --universal --generate-hashes --python-version 3.11 -o requirements.txt
uv pip compile requirements-dev.in --universal --generate-hashes --python-version 3.11 -o requirements-dev.txt
```

Add `--upgrade` to move to newer versions.

## Review checklist

1. No dead code. Delete unused functions, imports, branches, settings, and files in the same change that made them unused. Do not leave commented-out code.
2. No duplicates. Reuse existing helpers rather than duplicating logic.
3. Small files and functions. Keep modules focused on one job and functions focused on one thing, within 1,500 lines per file, 100 lines per function, and 15 decision points per function.
4. Folders for groups. Keep modules and matching tests organized cleanly.
5. Imports at the top, state in objects. Keep imports at module top. If an in-function import is unavoidable, explain why on its line. Do not add new `global` statements; keep state in objects or pass it.
6. Comments say why, not what. Do not restate the next line. Explain non-obvious quirks. Every module, and every function or class of 15 or more lines, has a concise docstring (at most 12 lines for a function, at most 30 for a module) written for a programmer.
7. No speculative structure. Do not add classes, options, layers, or parameters for hypothetical future needs.
8. Fit the file. Match surrounding names, style, and idioms of this repository.
9. Tests that test something. Each test pins a behavior a user would notice, named in plain words, with no tautological tests or over-mocking.
10. No filler in code or commits. Do not use emoji in comments, log messages, or commit messages. Do not add "This function does X" docstrings, buzzwords, or chatty comments.
11. Handle errors where they can happen. Do not use blanket `except Exception`. Catch specific named exceptions where they can occur, and report what went wrong without leaking secrets.
12. Update user-facing docs in the same change. `README.md` should match every user-visible behavior change.
