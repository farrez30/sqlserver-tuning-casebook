Measured on Microsoft SQL Server 2022 (RTM-CU27-GDR) (KB5129300) - 16.0.4315.2 (X64) .

| Case | Logical reads before | after | Reduction | Elapsed before (ms) | after (ms) |
|---|---:|---:|---:|---:|---:|
| 01-sargable-date: Function on a column in the WHERE clause | 1,204 | 54 | 22x | 54 | 7 |
| 02-implicit-conversion: Implicit conversion from a mismatched parameter type | 1,024 | 6 | 171x | 35 | 1 |
| 03-running-balance-cursor: Cursor loop building a running total | 76,604 | 59 | 1,298x | 674 | 116 |
| 04-covering-index: Missing composite covering index | 1,652 | 3 | 551x | 27 | 1 |
| 05-parameter-sniffing: Parameter sniffing on a skewed column | 225,584 | 2,065 | 109x | 206 | 55 |
| 06-scalar-udf: Scalar function called once per row | 2,200,154 | 264 | 8,334x | 20,804 | 164 |
