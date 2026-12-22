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
tabs_css = open(os.path.join(ROOT, "site", "tabs.css"), encoding="utf-8").read()  # shared by all pages
html = (html.replace("__TABS_CSS__", tabs_css).replace("__DATA__", json.dumps(res)).replace("__ROB__", json.dumps(rows)).replace("__PUB__", json.dumps(pub))
            .replace("__DATE__", datetime.date.today().isoformat()))
os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
open(os.path.join(ROOT, "docs", "index.html"), "w", encoding="utf-8").write(html)
open(os.path.join(ROOT, "docs", ".nojekyll"), "w").close()
import shutil
shutil.copy(os.path.join(ROOT, "site", "tabs.js"), os.path.join(ROOT, "docs", "tabs.js"))
print("wrote docs/index.html")

# Cost-effectiveness page: same styles, engine shipped as a separate file so Node can test it too
import csv, re
style = re.search(r"<style>\n(.*?)</style>", open(os.path.join(ROOT, "site", "template.html"), encoding="utf-8").read(), re.S).group(1).replace("__TABS_CSS__", "")
spec = json.load(open(os.path.join(ROOT, "data", "cea_parameters.json"), encoding="utf-8"))
lt = {r["age"]: [float(r["qx_male"]), float(r["qx_female"])]
      for r in csv.DictReader(open(os.path.join(ROOT, "data", "us_life_table_2022.csv"), encoding="utf-8"))}
cea = json.load(open(os.path.join(ROOT, "results", "cea_results.json"), encoding="utf-8"))
cea_small = {"scenarios": {k: {"results": {d: {"icer": r["icer"]} for d, r in v["results"].items() if "icer" in r}}
                           for k, v in cea["scenarios"].items()}}
page = open(os.path.join(ROOT, "site", "cea_template.html"), encoding="utf-8").read()
page = (page.replace("__STYLE__", style.rstrip()).replace("__TABS_CSS__", tabs_css).replace("__SPEC__", json.dumps(spec)).replace("__LT__", json.dumps(lt))
            .replace("__RESULTS__", json.dumps(cea_small)).replace("__DATE__", datetime.date.today().isoformat()))
open(os.path.join(ROOT, "docs", "cost-effectiveness.html"), "w", encoding="utf-8").write(page)
shutil.copy(os.path.join(ROOT, "site", "cea_engine.js"), os.path.join(ROOT, "docs", "cea_engine.js"))
print("wrote docs/cost-effectiveness.html")

# Patient out-of-pocket page
oop = json.load(open(os.path.join(ROOT, "data", "oop_parameters.json"), encoding="utf-8"))
page = open(os.path.join(ROOT, "site", "oop_template.html"), encoding="utf-8").read()
page = (page.replace("__STYLE__", style.rstrip()).replace("__TABS_CSS__", tabs_css).replace("__SPEC__", json.dumps(oop)).replace("__CEASPEC__", json.dumps(spec))
            .replace("__LT__", json.dumps(lt)).replace("__DATE__", datetime.date.today().isoformat()))
open(os.path.join(ROOT, "docs", "patient-cost.html"), "w", encoding="utf-8").write(page)
shutil.copy(os.path.join(ROOT, "site", "oop_engine.js"), os.path.join(ROOT, "docs", "oop_engine.js"))
print("wrote docs/patient-cost.html")
