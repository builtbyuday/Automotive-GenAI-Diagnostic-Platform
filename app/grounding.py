"""Independent post-checks. Use the trace for arithmetic, not the language model."""
import re
from decimal import Decimal


def timing(check):
    if not check["clause"].endswith(".TIME"):
        return None
    def value(s):
        m=re.fullmatch(r"(?:≤ )?(\d+(?:\.\d+)?) ms",s)
        if not m:
            raise ValueError("Invalid time evidence")
        return Decimal(m[1])
    actual,limit=value(check["actual"]),value(check["expected"])
    return dict(actual_ms=float(actual),limit_ms=float(limit),overrun_ms=float(actual-limit))


def audit(draft,check):
    t=timing(check)
    issues=[]
    for k in ("hypothesis","alternative","limitation","next_check"):
        text=draft[k].strip()
        if re.search(r"(?:[,;:]|\b(?:the|and|is|are|of|with|to|which|that|a|an|or|for|as|from))$",text,re.I):
            issues.append(k+" ends mid-sentence")
        if t:
            for value in re.findall(r"(\d+(?:\.\d+)?)\s*ms",text,re.I):
                if Decimal(value) not in [Decimal(str(q)) for q in t.values()]:
                    issues.append(k+" introduces an unsupported duration")
            # Only the validator can assert a time difference. Enforce representations
            # in either order, including valid numbers reused with the wrong role.
            for expr in (r"(\d+(?:\.\d+)?)\s*ms\s*(?:difference|overrun|excess|late\b|over\b|above\b|beyond\b)",
                         r"(?:difference|overrun|excess|late by|exceeded by|exceeds the limit by)\s*(?:of |is |was |: ?)?(\d+(?:\.\d+)?)\s*ms"):
                for value in re.findall(expr,text,re.I):
                    if Decimal(value)!=Decimal(str(t["overrun_ms"])):
                        issues.append(k+" misstates the delay relative to the limit")
    return list(dict.fromkeys(issues))
