"""Check that site/oop_engine.js reproduces analysis/oop_model.py. Needs Node.js."""
import csv, json, os, subprocess, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "analysis"))
import oop_model as m
lt = {r["age"]: [float(r["qx_male"]), float(r["qx_female"])]
      for r in csv.DictReader(open(os.path.join(ROOT, "data", "us_life_table_2022.csv"), encoding="utf-8"))}
cases = [dict(m.BASE), dict(m.BASE, promo=True), dict(m.BASE, late=0.5, visits=600, supplies=20, med_share=1.0, wt0=90)]
weeks = [1, 12, 30, 52, 72, 104, 260]
js = r"""
const [cea, oop] = [require(process.argv[1]), require(process.argv[2])];
const I = JSON.parse(require('fs').readFileSync(0, 'utf8')), M = oop(I.spec, cea(I.ceaSpec, I.lt)), out = [];
for (const p of I.cases) {
  for (const x of I.spec.products) for (const t of x.targets) {
    for (const w of I.weeks) out.push(M.brandCost(x, t, w, p));
    out.push(...Object.values(M.perPoint(x, t, p)));
  }
  for (const v of Object.values(M.qaly(p))) out.push(v.price, v.dC, v.dQ, v.icer);
}
for (const w of I.weeks) out.push(...Object.values(M.compRange(w)));
console.log(JSON.stringify(out));
"""
res = subprocess.run(["node", "-e", js, os.path.join(ROOT, "site", "cea_engine.js"), os.path.join(ROOT, "site", "oop_engine.js")],
                     input=json.dumps(dict(spec=m.SPEC, ceaSpec=m.cea.SPEC, lt=lt, cases=cases, weeks=weeks)),
                     capture_output=True, text=True, check=True)
py = []
for p in cases:
    for x in m.SPEC["products"]:
        for t in x["targets"]:
            py += [m.brand_cost(x, t, w, p) for w in weeks] + list(m.per_point(x, t, p).values())
    for v in m.qaly(p).values():
        py += [v["price"], v["dC"], v["dQ"], v["icer"]]
for w in weeks:
    py += list(m.comp_range(w).values())
got = json.loads(res.stdout)
assert len(got) == len(py)
worst = max(abs(a - b) / max(1.0, abs(a)) for a, b in zip(py, got))
print(f"compared {len(py)} numbers; largest relative difference {worst:.2e}")
assert worst < 1e-9
