from casebook.planfmt import format_plans

NS = "http://schemas.microsoft.com/sqlserver/2004/07/showplan"
XML = f"""<ShowPlanXML xmlns="{NS}"><BatchSequence><Batch><Statements>
<StmtSimple StatementText="SELECT 1"><QueryPlan>
<Warnings><PlanAffectingConvert ConvertIssue="Seek Plan" Expression="CONVERT_IMPLICIT(x)"/></Warnings>
<RelOp PhysicalOp="Nested Loops" EstimateRows="1"><NestedLoops>
  <RelOp PhysicalOp="Index Scan" EstimateRows="5"><IndexScan><Object Index="[ix_a]"/></IndexScan>
    <RunTimeInformation><RunTimeCountersPerThread Thread="0" ActualRows="7"/></RunTimeInformation></RelOp>
</NestedLoops></RelOp>
</QueryPlan></StmtSimple></Statements></Batch></BatchSequence></ShowPlanXML>"""


def test_formats_tree_warning_and_actual_rows():
    text = format_plans([XML])
    assert "WARNING implicit conversion (Seek Plan): CONVERT_IMPLICIT(x)" in text
    assert "Nested Loops  est_rows=1" in text
    assert "    Index Scan [ix_a]  est_rows=5 actual_rows=7" in text
