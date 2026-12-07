# Brief: Word count

Roadmap: feature 1 · Needs: -

A command line tool that counts the lines, words and characters of a text file, like `wc`. It helps people check the size of a text file quickly.

- Start command: `python3 app.py FILE`
- Output: one line `<lines> <words> <chars>`, numbers separated by one space, then a newline.
- Lines: the number of newline characters. Words: runs of non-whitespace. Chars: Unicode characters, not bytes.
- A missing file: print `error: no such file: FILE` to standard error and exit 1.
- No file argument: print `usage: python3 app.py FILE` to standard error and exit 2.
- Test command: `python3 -m unittest discover -s tests`
- Stack: Python 3 standard library only, one file `app.py`, tests in `tests/`.
