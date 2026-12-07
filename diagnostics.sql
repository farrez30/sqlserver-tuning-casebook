-- Three read-only queries for finding which statements deserve a case like the
-- ones in this repo. Run them in the database you are tuning.

-- 1. Statements that read the most pages since the plan was cached.
SELECT TOP (10)
       qs.total_logical_reads, qs.execution_count,
       qs.total_logical_reads / qs.execution_count AS reads_per_execution,
       qs.total_elapsed_time / 1000 AS total_elapsed_ms,
       SUBSTRING(st.text, qs.statement_start_offset / 2 + 1,
                 (CASE qs.statement_end_offset WHEN -1 THEN DATALENGTH(st.text)
                  ELSE qs.statement_end_offset END - qs.statement_start_offset) / 2 + 1) AS statement_text
FROM sys.dm_exec_query_stats qs
CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
ORDER BY qs.total_logical_reads DESC;

-- 2. Cached plans that carry an implicit-conversion warning (case 02).
;WITH XMLNAMESPACES (DEFAULT 'http://schemas.microsoft.com/sqlserver/2004/07/showplan')
SELECT TOP (20)
       cp.usecounts,
       qp.query_plan.value('(//PlanAffectingConvert/@Expression)[1]', 'nvarchar(400)') AS conversion,
       st.text AS batch_text
FROM sys.dm_exec_cached_plans cp
CROSS APPLY sys.dm_exec_query_plan(cp.plan_handle) qp
CROSS APPLY sys.dm_exec_sql_text(cp.plan_handle) st
WHERE qp.query_plan.exist('//PlanAffectingConvert') = 1
ORDER BY cp.usecounts DESC;

-- 3. Plans whose actual row count was far from the estimate usually mean stale
--    statistics or parameter sniffing (case 05). Compare estimates and actuals
--    per statement with the actual execution plan, or enable Query Store and
--    look at the plans of one query_id side by side.
SELECT TOP (10) qs.plan_generation_num, qs.execution_count,
       qs.min_logical_reads, qs.max_logical_reads,
       qs.max_logical_reads / NULLIF(qs.min_logical_reads, 0) AS spread
FROM sys.dm_exec_query_stats qs
WHERE qs.execution_count > 1
ORDER BY qs.max_logical_reads / NULLIF(qs.min_logical_reads, 0) DESC;
