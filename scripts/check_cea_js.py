"""Check that the in-browser engine (site/cea_engine.js) reproduces analysis/cea_model.py.
Needs Node.js. Compares every base-case output in every price scenario and every tornado bar."""
import json, os, subprocess, csv
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = json.load(open(os.path.join(ROOT, "data", "cea_parameters.json"), encoding="utf-8"))
lt = {r["age"]: [float(r["qx_male"]), float(r["qx_female"])]
      for r in csv.DictReader(open(os.path.join(ROOT, "data", "us_life_table_2022.csv"), encoding="utf-8"))}
py = json.load(open(os.path.join(ROOT, "results", "cea_results.json"), encoding="utf-8"))
js = r"""
const make = require(process.argv[1]); const inp = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const E = make(inp.spec, inp.lt); const out = {scenarios: {}, tornado: {}};
for (const [k, sc] of Object.entries(inp.spec.price_scenarios)) {
  const r = E.evaluate(E.BASE, sc.prices); out.scenarios[k] = {results: r, frontier: E.frontier(r)}; }
for (const d of E.DRUGS) out.tornado[d] = E.tornado(E.BASE, inp.spec.price_scenarios.net.prices, d);
console.log(JSON.stringify(out));
"""
res = subprocess.run(["node", "-e", js, os.path.join(ROOT, "site", "cea_engine.js")],
                     input=json.dumps({"spec": spec, "lt": lt}), capture_output=True, text=True, check=True)
out = json.loads(res.stdout)
worst, n = 0.0, 0
for k, sc in py["scenarios"].items():
    for d, r in sc["results"].items():
        for f in ("cost", "qaly", "dC", "dQ", "dLY", "icer", "med_offset", "t2d10_avoided_per_1000"):
            if f in r and r[f] is not None:
                a, b = r[f], out["scenarios"][k]["results"][d][f]
                worst = max(worst, abs(a - b) / max(1.0, abs(a))); n += 1
        for w, v in r.get("threshold", {}).items():
            worst = max(worst, abs(v - out["scenarios"][k]["results"][d]["threshold"][w]) / max(1.0, abs(v))); n += 1
    assert [f["option"] for f in sc["frontier"]["frontier"]] == [f["option"] for f in out["scenarios"][k]["frontier"]["frontier"]], k
    assert sc["frontier"]["dominated"] == out["scenarios"][k]["frontier"]["dominated"], k
for d, t in py["tornado_net"].items():
    jt = out["tornado"][d]
    assert [r["id"] for r in t["rows"]] == [r["id"] for r in jt["rows"]], d
    for a, b in zip(t["rows"], jt["rows"]):
        for f in ("icer_low", "icer_high"):
            worst = max(worst, abs(a[f] - b[f]) / abs(a[f])); n += 1
print(f"compared {n} numbers; largest relative difference {worst:.2e}")
assert worst < 1e-9
print("JS engine matches Python")
