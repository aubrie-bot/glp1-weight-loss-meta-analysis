"""Inject results/results.json and data/risk_of_bias.json into site/template.html -> docs/index.html."""
import json, os, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
res = json.load(open(os.path.join(ROOT, "results", "results.json"), encoding="utf-8"))
rob = json.load(open(os.path.join(ROOT, "data", "risk_of_bias.json"), encoding="utf-8"))
pub = json.load(open(os.path.join(ROOT, "data", "published_meta_analyses.json"), encoding="utf-8"))
by = {r["trial"]: r for r in rob["trials"]}
rows = []
for t in res["trials"]:
    r = by.get(t["trial"], {})
    m = r.get("missing", "N")
    overall = "H" if m == "H" else "S" if m == "S" else "L" if m == "L" else "N"
    rows.append({"trial": t["trial"], "j": ["L", "L", m, "L", "L", overall], "why": r.get("why", "")})
html = open(os.path.join(ROOT, "site", "template.html"), encoding="utf-8").read()
html = (html.replace("__DATA__", json.dumps(res)).replace("__ROB__", json.dumps(rows)).replace("__PUB__", json.dumps(pub))
            .replace("__DATE__", datetime.date.today().isoformat()))
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8").write(html)
open(os.path.join(ROOT, "docs", ".nojekyll"), "w").close()
print("wrote docs/index.html")
