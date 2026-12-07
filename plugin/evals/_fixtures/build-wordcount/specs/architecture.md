# Architecture: wordcount

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Stack

Python 3, standard library only. One file `app.py` at the project root, tests in `tests/` with `unittest`.

## Components

- `app.py`: reads the file named by the first argument and prints `<lines> <words> <chars>`.

## Data model

None.

## Hosting

None. It runs locally.

## Local environment

Start: `python3 app.py FILE`. Test: `python3 -m unittest discover -s tests`.
