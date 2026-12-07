# Upwork portfolio entry (ready to paste)

Upwork's portfolio form: title up to 70 characters, description up to 600 characters. Counts below were checked with a script.

## Title (64 characters)

```
SQL Server query tuning casebook: 6 slow queries, measured fixes
```

## Description (534 characters)

```
Six slow-query patterns on a synthetic ERP schema, each with the T-SQL fix and a measurement on SQL Server 2022: function on an indexed column, implicit conversion, cursor to set-based, covering index, parameter sniffing, scalar UDF. Logical reads drop from 1,204 to 54 on the simplest case and from 2.2 million to 264 on the scalar-function case. Tests confirm the fixed query returns identical rows and reads far fewer pages; CI runs them against a SQL Server container. All data is synthetic. Python, T-SQL, Docker, GitHub Actions.
```

## Skills to add

Pick the closest matches in Upwork's skill picker; exact names there may differ from these (I could not check the picker).

- Microsoft SQL Server
- Transact-SQL (T-SQL)
- Query Optimization
- Database Optimization
- Performance Tuning
- Python
- Docker
- GitHub Actions

## Project link

https://github.com/farrez30/sqlserver-tuning-casebook

## Notes for you

- Numbers in the description come from `results/RESULTS.md`. If you re-run `python -m casebook.measure` on a different SQL Server build, reads can shift by a few; keep the description in step.
- Upwork lets you attach images. A screenshot of the results table in the README, or of one before/after plan from `results/plans/`, works.
- The repo is synthetic by design. Do not describe it as work done for an employer or a client.
