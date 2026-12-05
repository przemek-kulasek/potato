# Brief: Architect

Roadmap: feature 7 · Needs: 4

A new `potato-architect` skill designs the whole system before features are built. For a new app it compares 2-3 architectures in a scored table (stack, components, data model, hosting, ease of running and hosting, cost, local environment) and picks one. For an existing repo it records the current architecture once. It writes `specs/architecture.md`, which potato-plan reads for every feature. The router runs it after potato-idea for new apps and for big epics, and it can be run by hand.

- Separate skill or inside potato-idea: separate `potato-architect` skill (user's choice)
- Deploy: decide and document the host only, never deploy (user's choice)
- Local environment: the architecture picks how to run the app locally, for example Docker Compose or .NET Aspire (user's choice)
- Hosting criteria: favour easy and cheap hosting (user's request)
