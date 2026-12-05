# Architecture: <product name>

Status: Draft · Created: <YYYY-MM-DD>

## Options

<!-- Design mode (new app): 2-3 whole-system options in one table. Score each criterion 1-5 (5 = best).
     Ease (ease of running and hosting) and Cost count twice: Total = Stack + Components + Data model
     + Hosting + 2 × Ease + 2 × Cost + Local env (max 45). Stack and hosting decisions from
     specs/roadmap.md are fixed in every option. Only one realistic option: show it alone and say why.
     Record mode (existing code): write `None. Recorded from the existing code.` and no table. -->

| Option | Stack | Components | Data model | Hosting | Ease ×2 | Cost ×2 | Local env | Total |
|---|---|---|---|---|---|---|---|---|
| A: <name> | <1-5> | <1-5> | <1-5> | <1-5> | <1-5> | <1-5> | <1-5> | <sum> |

<!-- One line per option: what it is in a few words. Then a source for every hosting and cost claim. -->
- A: <one line>
- Sources: [<title>](<url>)

## Choice

<!-- The chosen option and its reasons. Not the highest total: one line why. Tie: the higher Ease,
     then the lower cost. Record mode: `Current architecture.` -->
<option and reasons>

## Stack

<!-- Language, framework, main libraries, test runner. -->
- <item>

## Components

<!-- The parts of the system and how they talk (plain text or a table, no diagrams). -->
- <component>: <what it does>

## Data model

<!-- Main entities and where they are stored. -->
- <entity>: <fields that matter>, stored in <store>

## Hosting

<!-- Host, plan and estimated monthly cost for a small user base, each with a source link.
     No cheap host fits: say so and pick the cheapest that does. Record mode: `unknown` when the code,
     CLAUDE.md and roadmap don't show it. Never deploy or create resources. -->
- Host: <host and plan> ([source](<url>))
- Cost: <about N per month for a small user base> ([source](<url>))

## Local environment

<!-- One tool (for example Docker Compose or .NET Aspire) and the one command that starts the app
     and its services. -->
- Tool: <tool>
- Start: `<command>`

## Decisions

<!-- One line per decision: `topic: answer (reason)`. Add `(decided by agent at level L)` where the
     agent picked, including every fact written as `unknown`. -->
- <topic>: <answer> (<reason>)
