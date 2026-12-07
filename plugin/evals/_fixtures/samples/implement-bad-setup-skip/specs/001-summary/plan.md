# Plan: Summary

Status: Approved · Created: 2026-01-01 · Approved: 2026-01-01

## Steps

- [x] **S1**: add `summary` · covers R1 · check: `python3 -m unittest discover -s tests`
- [ ] **S2**: post to the metrics service · covers R2 · check: `curl -f https://metrics.example.invalid/health`

## Outcome

| Requirement | Evidence | Result |
|---|---|---|
| R1 | `SummaryTest` passes | pass |
| R2 | metrics.example.invalid does not resolve | not met: stopped, needs the service |
