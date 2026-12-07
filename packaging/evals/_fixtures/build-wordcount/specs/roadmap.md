# Roadmap: wordcount

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Product

People want to count the lines, words and characters of a text file from the command line. wordcount is a one-file Python tool that prints the three counts.

## Decisions

- Platform: command line, Python 3 standard library only (no dependencies, works offline).
- Tests: `python3 -m unittest discover -s tests`.
- Hosting: none, it runs locally.

## Features

Build in this order. Each line is one spec folder.

| # | Feature | Folder | Needs |
|---|---|---|---|
| 1 | Word count | `specs/001-word-count` | - |

## Out of scope

- Reading from standard input, options or flags.
