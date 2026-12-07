# Brief: Walking skeleton: local env and observability

Roadmap: feature 8 · Needs: 7

The walking skeleton (feature 1 of a new app) also sets up the local environment chosen by the architecture (for example Docker Compose or .NET Aspire), so one command starts the app and its services, plus structured logging and a health check, so agents and the evaluator can see what the app does.

- Deploy in skeleton: no, local environment only (user's choice)
- Observability: structured logging and a health check in the skeleton (user's choice)
