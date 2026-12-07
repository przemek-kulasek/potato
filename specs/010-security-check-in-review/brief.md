# Brief: Security check in review

Roadmap: feature 9 · Needs: -

When a diff touches authentication, input handling, secrets or dependencies, potato-review also runs Claude Code's native `/security-review` and records its findings in the review table.

- How: reuse the native /security-review, no new skill (user's choice)
