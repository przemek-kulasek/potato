---
name: potato-spec
description: Turn a feature description into a complete, approved spec (specs/NNN-slug/spec.md) by interviewing the user until every question is answered. Requirements in EARS, acceptance in Given/When/Then. Use when the user wants to write, create, refine, review or approve a spec, requirements or PRD for a feature, or says "spec this".
argument-hint: <description | file | specs/NNN-slug>
allowed-tools: Bash(python3 *), Read, Write, Edit, Glob, Grep, AskUserQuestion
---

# potato-spec

Write the spec: WHAT to build and WHY, complete enough that nobody has to guess. Never guess for the user.

`T` = `python3 ${CLAUDE_SKILL_DIR}/scripts/spectool.py`. Template: `${CLAUDE_SKILL_DIR}/template.md`.

## Steps

1. **Find the folder.** Level `L` = `level N` in the argument, else the first line of `T level`. Argument is `specs/NNN-slug`: use it. Otherwise run `T find <keywords>`; use a match with no `spec.md` yet (from potato-research), else run `T new "<short title>"`.
2. **Read first.** CLAUDE.md, everything in the folder (`research.md`, existing `spec.md`), and the code the description names. Only facts you can find this way go in without asking. A technical question (a stack choice, an external API) that the code, CLAUDE.md, `research.md` and the user's answers don't settle: follow `${CLAUDE_SKILL_DIR}/../potato-research/SKILL.md` steps 3-5 for that topic (web, official sources), then continue.
3. **Draft.** Write `spec.md` from the template, filled as far as the facts allow. Each gap becomes `[NEEDS CLARIFICATION: question]` in the section where it belongs and in Open questions. Existing spec: keep it, reopen it (`Status: Draft`), and mark what the user wants changed.
4. **Interview.** Run `T check spec.md`. Turn the open questions into one `AskUserQuestion` (max 4 questions):
   - Highest impact first: scope, then behaviour, then edge cases, then success criteria.
   - 2-4 concrete options, your recommendation first and marked "(Recommended)". Add "Out of scope" when deferring is a real option.
   - Each question stands on its own: name the feature and the case in it.
5. **Update.** Write the answers into the spec: replace markers, add stories, requirements and edge cases they imply, log each answer under Decisions (`question: answer (reason)`). New gaps get new markers. Repeat 4-5 until `T check` prints `OK`.
6. **Approve.** Show a summary (stories, requirement count, key decisions, out of scope; 10 lines max) and the file path. Ask one `AskUserQuestion`: `Approve` / `Changes` (details through "Other").
   - **Approve**: set the header to `Status: Approved · Created: <date> · Approved: <today>`.
   - **Changes**: apply, back to step 4.
   - Level 3-4: don't ask. Approve when `T check` prints `OK`, and log `Approved by agent at level L` under Decisions.
7. Reply in one line: `Approved: <path>. Next: /potato specs/NNN-slug (fresh session recommended)`.

## Rules

- WHAT and WHY only. No stack, APIs, file layout or code. A technology goes in Constraints only when the user requires it.
- Every requirement is one testable behaviour, `- **Rn**: <EARS>`, covered by a story or edge case. Use THE SYSTEM or the product's name.
- Success criteria are measurable (a number, a time, a pass/fail check).
- "Decide for me": pick the recommended option and log it under Decisions with the reason.
- Everything decided in the chat goes into the file. The next phase reads only the file.
- Short and plain: no filler, no repeated content, no em dashes. A section with nothing to say gets `None.`
- Any change to an approved spec sets it back to `Status: Draft` until approved again.
- Small change or bug fix that fits in one sentence and a test: say so and suggest skipping the spec.
