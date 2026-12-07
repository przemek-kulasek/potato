# Architecture: pantry

Status: Approved · Created: 2026-12-07 · Approved: 2026-12-07

## Options

| Option | Stack | Components | Data model | Hosting | Ease ×2 | Cost ×2 | Local env | Total |
|---|---|---|---|---|---|---|---|---|
| A: Python package with sqlite3 | 5 | 5 | 5 | 5 | 5 | 5 | 5 | 40 |
| B: Python with a JSON file | 5 | 4 | 3 | 5 | 5 | 5 | 5 | 42 |

- A: one Python package, `python3 -m pantry`, data in one SQLite file.
- B: the same package storing items in a JSON file.
- Sources: none needed; nothing is hosted and nothing is paid for.

## Choice

A: the highest total; SQLite keeps dates sortable and the file safe from partial writes.

## Stack

- Python 3 standard library, sqlite3, argparse, unittest

## Components

- CLI (`pantry/__main__.py`): parses commands and prints results
- Store (`pantry/store.py`): reads and writes items in SQLite

## Data model

- Item: name, quantity, expiry date, stored in `~/.pantry.db`

## Hosting

- Host: none, it runs on the user's own machine
- Cost: 0 per month

## Local environment

- Tool: Python 3 virtual environment, no services
- Start: `python3 -m pantry --help`

## Decisions

- Store: SQLite over JSON (sortable dates, atomic writes) (decided by agent at level 4)
- Architecture approved by agent at level 4
