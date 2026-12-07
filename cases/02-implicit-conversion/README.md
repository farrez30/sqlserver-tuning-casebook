# 02 Implicit conversion from a mismatched parameter type

**Symptom.** Looking up a single order by its external reference is slow, and it gets slower as the table grows.

**What the plan shows** (`results/plans/02-implicit-conversion.slow.txt`): an index scan on `ix_orders_ref` and a plan warning, `CONVERT_IMPLICIT(nvarchar(20), order_ref)`. The column is `VARCHAR`, the parameter is `NVARCHAR`. Data type precedence makes `NVARCHAR` win, so SQL Server converts the column side for every row and cannot seek.

**Fix.** Make the parameter match the column. In T-SQL that is `@ref VARCHAR(20)`. In application code it means the driver or ORM mapping, for example `SqlDbType.VarChar` in ADO.NET, or `sendStringParametersAsUnicode=false` in the JDBC driver. Nothing changes in the database.

**Caveat.** This behaviour depends on the collation. The container uses the default SQL collation (`SQL_Latin1_General_CP1_CI_AS`). With a Windows collation SQL Server can sometimes still seek despite the conversion. Check your own server before assuming this case applies; `diagnostics.sql` has a query that finds cached plans carrying the warning.
