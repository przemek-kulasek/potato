# Roadmap: pantry

Status: Approved · Created: 2026-12-06 · Approved: 2026-12-06

## Product

People throw away food because they forget what is in the pantry and when it expires. pantry is a command line tool for one person that tracks food at home with expiry dates, warns before things expire and exports a shopping list.

## Decisions

- Problem and users: one person at home who forgets what food they have (from the user)
- Core features: add and list items, expiry warnings, shopping list export (from the user)
- Non-goals: no sharing, no barcode scanning, no recipes (from the user)
- Platform: a command line tool on Linux and macOS (from the user)
- Stack: Python 3 standard library only, SQLite through the built-in sqlite3 module (from the user)
- Data: one SQLite file in the user's home folder (from the user)
- Auth: none, single user on their own machine (from the user)
- Hosting: none, it runs on the user's own machine and is installed from a git checkout (from the user)
- Quality bar: unittest tests for every command, no network access (from the user)

## Features

| # | Feature | Folder | Needs |
|---|---|---|---|
| 1 | Walking skeleton | `specs/001-walking-skeleton` | - |
| 2 | Add and list items | `specs/002-add-and-list-items` | 1 |
| 3 | Expiry warnings | `specs/003-expiry-warnings` | 2 |
| 4 | Shopping list export | `specs/004-shopping-list-export` | 2 |

## Out of scope

- Sharing a pantry between people.
- Barcode scanning.
