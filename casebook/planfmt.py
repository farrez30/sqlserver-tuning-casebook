"""Turn showplan XML into a short indented text tree."""
import xml.etree.ElementTree as ET

NS = "{http://schemas.microsoft.com/sqlserver/2004/07/showplan}"
_SKIP = {"OutputList", "Warnings", "RunTimeInformation", "MemoryFractions", "DefinedValues"}


def _rel_ops(parent):
    for child in parent:
        if child.tag == NS + "RelOp":
            yield child


def _render(op, depth, out):
    name = op.get("PhysicalOp")
    obj = None
    notes = []
    for child in op:
        if child.tag in (NS + "OutputList", NS + "Warnings", NS + "RunTimeInformation"):
            continue
        o = child.find(NS + "Object")
        if o is not None:
            obj = (o.get("Index") or o.get("Table") or "").strip("[]")
            if name and "Lookup" in name:
                obj = (o.get("Table") or "").strip("[]") + " (clustered key)"
        dv = child.find(NS + "DefinedValues/" + NS + "DefinedValue/" + NS + "ScalarOperator")
        if dv is not None and "fn_" in (dv.get("ScalarString") or ""):
            notes.append("calls " + dv.get("ScalarString")[:60])
    est = float(op.get("EstimateRows", 0))
    counters = op.findall(NS + "RunTimeInformation/" + NS + "RunTimeCountersPerThread")
    act = sum(int(c.get("ActualRows", 0)) for c in counters) if counters else None
    line = "  " * depth + name + (f" [{obj}]" if obj else "")
    line += f"  est_rows={est:.0f}" + (f" actual_rows={act}" if act is not None else "")
    out.append(line + ("  " + "; ".join(notes) if notes else ""))
    for child in op:
        if child.tag in (NS + "OutputList", NS + "Warnings", NS + "RunTimeInformation"):
            continue
        for sub in _rel_ops(child):
            _render(sub, depth + 1, out)


def format_plans(xml_strings, max_statements=3):
    seen, out = set(), []
    for xml in xml_strings:
        root = ET.fromstring(xml)
        for stmt in root.iter(NS + "StmtSimple"):
            text = " ".join((stmt.get("StatementText") or "").split())
            qp = stmt.find(NS + "QueryPlan")
            if qp is None or text in seen:
                continue
            seen.add(text)
            if len(seen) > max_statements:
                return "\n".join(out)
            out.append("Statement: " + text[:110] + ("..." if len(text) > 110 else ""))
            for w in qp.findall(NS + "Warnings/" + NS + "PlanAffectingConvert"):
                out.append(f"  WARNING implicit conversion ({w.get('ConvertIssue')}): {w.get('Expression')}")
            for op in _rel_ops(qp):
                _render(op, 1, out)
            out.append("")
    return "\n".join(out)
