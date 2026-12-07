# Brief: Process evals

Roadmap: feature 12 · Needs: 11

Evaluate the potato process. About 12 skill cases with `claude plugin eval` and computed graders (router classification, spec completeness, plan coverage, review catches seeded bugs, fix writes a failing test first), plus one tiny app built end to end at level 3, graded on outcome and measured on tokens, time, agent count, rounds and questions asked. One run by default, `--runs 3` before keeping a change, and a cost cap per run. Based on Anthropic's eval guidance: grade the outcome, start small, read transcripts.

- Method: native plugin eval plus flow metrics, combined where needed (user's choice)
- Size: about 15 cases and 1 build (user's choice)
