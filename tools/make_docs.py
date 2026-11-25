"""Regenerate parameters.schema.json and docs/PARAMETERS.md from flatpack_wheelchair/params.py."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from flatpack_wheelchair import params as P

root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
json.dump(P.schema_json(), open(os.path.join(root, "parameters.schema.json"), "w"), indent=1, ensure_ascii=False)

def rng(s):
    if s["type"] == "enum":
        labs = s.get("option_labels")
        return ", ".join(f"{o} ({l})" for o, l in zip(s["options"], labs)) if labs else ", ".join(str(o) for o in s["options"])
    if s["type"] == "array":
        return f"{s['min_items']}–{s['max_items']} values, each {s['item_min']}–{s['item_max']}"
    out = f"{s.get('min')}–{s.get('max')}"
    if s.get("hard_min") is not None and (s.get("hard_min"), s.get("hard_max")) != (s.get("min"), s.get("max")):
        out += f" (refused outside {s.get('hard_min')}–{s.get('hard_max')})"
    return out

L = ["# Parameters", "",
     "Generated from `flatpack_wheelchair/params.py` by `tools/make_docs.py`. Do not edit by hand.", "",
     "Range vocabulary:", "",
     "- **Range**: the values the geometry has been swept across. Every value in it builds, has no part clashes and passes the clearance checks with the other parameters at their defaults. Combinations can still fail a rule; the validator says which.",
     "- **Refused outside**: hard limits. The generator returns an error.",
     "- **Strength-checked at**: the only values where the finite-element model was run. Anything else is geometry-checked only (see [ENGINEERING.md](ENGINEERING.md)).", ""]
for gk, gname in P.GROUPS.items():
    L += [f"## {gname}", "", "| id | Label | Unit | Default | Range | Strength-checked at |", "|---|---|---|---|---|---|"]
    for k, s in P.SCHEMA.items():
        if s["group"] != gk: continue
        L.append(f"| `{k}` | {s['label']} | {s.get('unit', '')} | {s['default']} | {rng(s)} | {', '.join(map(str, s.get('validated', []))) or '—'} |")
    L.append("")
    for k, s in P.SCHEMA.items():
        if s["group"] != gk: continue
        L.append(f"**`{k}`** — {s['help']}" + (f" *Tolerance:* {s['tolerance']}." if s.get("tolerance") else "") + (f" *Depends on:* {s['depends']}." if s.get("depends") else ""))
        L.append("")
L += ["## Combination rules", "", "These are checked after the single-value ranges. Breaking one is an error unless noted.", ""]
L += [f"- **{r['id']}**: {r['text']}" for r in P.RULES]
L += ["", "## Fixed by the design", "", "Not adjustable in this revision:", ""]
L += [f"- `{k}`: {v}" for k, v in P.FIXED.items()]
open(os.path.join(root, "docs", "PARAMETERS.md"), "w").write("\n".join(L) + "\n")
print("wrote parameters.schema.json and docs/PARAMETERS.md")
