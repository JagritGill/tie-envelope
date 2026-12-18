# Related work

Compared before coding on December 18, 2026. Also searched public
repositories for top-k tie diagnostics and the proposed name.

- [PostgreSQL SELECT](https://www.postgresql.org/docs/current/sql-select.htm)
  recommends a unique order for LIMIT and documents WITH TIES, which
  changes the result size to include ties at the end. This tool instead
  holds page size fixed and measures what the ambiguous membership can do.
- [BigQuery numbering functions](https://docs.cloud.google.com/bigquery/docs/reference/standard-sql/numbering_functions)
  document nondeterministic ROW_NUMBER ordering within peer groups.
  This is the same freedom the model assumes, but it reports exact
  additive totals and witness memberships rather than numbering rows.
- [SQLFluff AM09](https://docs.sqlfluff.com/en/stable/reference/rules/ambiguous.html)
  flags LIMIT or OFFSET without ORDER BY. Here there is a supplied order
  that may still tie. The tool evaluates the impact on a finite fixture
  rather than linting SQL.

No comparator implementation was reused. This is a specific workflow
difference, not a claim that the underlying math is new.
