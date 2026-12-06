---
paths:
  - "**/*.sql"
---

# SQL

Adds to `clean-code.md`. Where they conflict, this file wins: its function and class rules apply to stored procedures and functions only. No single official SQL style guide exists, so these rules cover safety and correctness; follow the project's formatter for layout.

## Safety

- Pass values as bound parameters; never build SQL by concatenating or formatting input into a string.
- Inside stored procedures, never run dynamic SQL built from parameters; bind them there too.
- When a table name, column or sort order comes from input, map it to a fixed allow-list in code.
- Don't rely on manual escaping.
- Give application accounts only the rights they need; never an admin or owner account.

## Correctness

- List columns by name; never use `SELECT *` in application queries.
- Qualify column names with a table alias when a query joins more than one table.
- Wrap multi-statement changes that must succeed or fail together in one transaction.

## Sources

- OWASP, [SQL injection prevention cheat sheet](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)
- Google Cloud, [BigQuery: avoid SELECT *](https://docs.cloud.google.com/bigquery/docs/best-practices-performance-compute)
- Microsoft, [SELECT clause (Transact-SQL)](https://learn.microsoft.com/en-us/sql/t-sql/queries/select-clause-transact-sql) (qualified columns)
- PostgreSQL, [Transactions](https://www.postgresql.org/docs/current/tutorial-transactions.html)
