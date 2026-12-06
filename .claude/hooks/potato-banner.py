#!/usr/bin/env python3
"""SessionStart hook: show the potato logo and the potato flow when a session starts.

Prints a JSON systemMessage, so the user sees it and nothing is added to Claude's
context. Colors use 24-bit ANSI codes taken from src/images/logo.svg; set NO_COLOR
to turn them off. Ignores stdin. Never fails: any error just exits 0.
"""
import json
import os
import sys


def rgb(r: int, g: int, b: int, bold: bool = False) -> str:
    return f"\033[{'1' if bold else '22'};38;2;{r};{g};{b}m"


COLORS = {
    "o": rgb(226, 176, 114),        # body and outline, #E2B072
    "s": rgb(201, 143, 80),         # specks, #C98F50
    "g": rgb(124, 195, 106),        # sprout, #7CC36A
    "e": rgb(255, 243, 209, True),  # eyes and smile, #FFF3D1
    "p": rgb(242, 135, 122),        # cheeks, #F2877A
    "y": rgb(235, 200, 100, True),  # AI letters, #EBC864
    "t": rgb(226, 176, 114, True),  # title
    "d": "\033[2m",                 # dim text
    "x": "\033[0m",                 # reset
}

ART = r"""
                 {g}__{x}
                {g}/ /{x}
     {o}.---------{g}'-'{o}---------.{x}
    {o}/    {e}@{o}             {e}@{o}    \{x}
   {o}|   {p}~~{o}      {e}\_/{o}      {p}~~{o}   |{x}
   {o}|{s} '                     ' {o}|{x}
   {o}|         {y}A   I{o}           |{x}
    {o}\     {s}'           '{o}     /{x}
     {o}'---------------------'{x}
          {t}p o t a t o{x}

  {t}Start{x}  /potato <idea, feature, bug or NNN>   works out the next step and runs it
  {t}Level{x}  /potato level 1-4                     1 asks most, 3-4 build the roadmap alone
  {t}Build{x}  /potato-flow                          build the approved roadmap (level 3-4)
  {t}Board{x}  /potato board                         see every feature and its status
  {d}Flow: idea → architect → spec → plan → implement → review → ship. Bugs: /potato-fix.{x}
  {d}Files live in specs/. Nothing is pushed or merged without you.{x}
"""


def main() -> int:
    try:
        colors = {k: "" for k in COLORS} if os.environ.get("NO_COLOR") else COLORS
        print(json.dumps({"systemMessage": ART.format(**colors)}))
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
