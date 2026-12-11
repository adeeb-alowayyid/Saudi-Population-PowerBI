"""Builds docs: model diagram (Graphviz) and DAX measure catalogue."""
import os, sys, subprocess
sys.path.insert(0, os.path.dirname(__file__))
from build_model import TABLES, MEASURES, RELS, YEAR_COLS
DOCS = os.path.join(os.path.dirname(__file__), "..", "docs")
facts = {"RegionPopulation", "PopulationBySex", "AgePyramid"}
cols = {k: [c for c, _, x in v["cols"]] for k, v in TABLES.items()}
cols.update({"Year": [c for c, _, _ in YEAR_COLS], "Nationality": ["Nationality"], "Sex": ["Sex"]})
def node(n, cs, fill):
    rows = "".join(f'<tr><td align="left"><font point-size="10" color="#334155">{c}</font></td></tr>' for c in cs[:8])
    more = f'<tr><td align="left"><font point-size="9" color="#94A3B8">+{len(cs)-8} more</font></td></tr>' if len(cs) > 8 else ""
    return f'"{n}" [label=<<table border="0" cellborder="0" cellspacing="0" cellpadding="3" bgcolor="white"><tr><td bgcolor="{fill}"><font color="white" point-size="12"><b>{n}</b></font></td></tr>{rows}{more}</table>>];'
dot = ['digraph G { graph [rankdir=LR, bgcolor="#F8F7F2", pad=0.4, nodesep=0.35, ranksep=1.1]; node [shape=box, style="rounded", color="#CBD5E1", fontname="Helvetica", margin=0]; edge [color="#6A766F", arrowsize=0.7, fontname="Helvetica", fontsize=9];']
for n, cs in cols.items(): dot.append(node(n, cs, "#B5523B" if n in facts else "#0B5D3E"))
dot.append(node("_Measures", [f"{len(MEASURES)} DAX measures"], "#C8A24A"))
for ft, fc, tt, tc in RELS: dot.append(f'"{tt}" -> "{ft}" [label="{fc}"];')
dot.append("}")
os.makedirs(DOCS, exist_ok=True)
subprocess.run(["dot", "-Tpng", "-Gdpi=130", "-o", f"{DOCS}/model-diagram.png"], input="\n".join(dot).encode(), check=True)
out = ["# DAX Measures Catalogue", "", f"All **{len(MEASURES)}** measures live in the `_Measures` table.", ""]
folder = None
for f, name, fmt, desc, dax in MEASURES:
    if f != folder: out += [f"## {f}", ""]; folder = f
    out += [f"### {name}", desc, "", "```dax", f"{name} =", dax.strip(), "```", ""]
open(f"{DOCS}/dax-measures.md", "w").write("\n".join(out))
print("docs built")
