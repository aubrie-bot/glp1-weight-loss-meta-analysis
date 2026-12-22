"""What does a US patient paying cash spend on a weight-loss medicine, and what do they get for it?

Patient perspective companion to cea_model.py. Inputs, sources and check status: data/oop_parameters.json.
Outputs results/oop_results.json: cost over time, cost per percentage point of weight loss, share of
household income, lifetime cost per QALY from the patient's side, and one-way sensitivity.
A year is 52 weeks (13 fills of 28 days). Fills are prorated by day at the end of the horizon.
Compounded tirzepatide is costed only: no trial shows what these products achieve.
"""
import json, os, statistics
import cea_model as cea

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = json.load(open(os.path.join(ROOT, "data", "oop_parameters.json"), encoding="utf-8"))
BASE = {p["id"]: p["base"] for p in SPEC["parameters"]}
BASE["promo"] = False  # temporary offers off: both lapse by 31 March 2027
COMP = SPEC["compounded"]


def step_price(step, p):
    on_time = step["promo"] if p["promo"] else step["price"]
    return (1 - p["late"]) * on_time + p["late"] * max(step["late"], on_time)


def brand_cost(prod, target, weeks, p):
    """Cost of `weeks` of treatment: one fill at each titration dose, then the maintenance dose."""
    left, k, cost = weeks * 7, 0, 0.0
    while left > 0:
        frac = min(1.0, left / prod["days"])
        step = prod["steps"][min(k, target["step"])]
        cost += frac * (step_price(step, p) + (p["supplies"] if prod["supplies"] else 0))
        left -= prod["days"]
        k += 1
    return cost + p["visits"] * weeks / 52


def comp_pairs():
    """Match each provider-pharmacy pair's cheapest starter plan with its cheapest higher-dose plan."""
    best = {}
    for r in COMP["plans"]:
        key = (r["provider"], r["pharmacy"])
        d = best.setdefault(key, {})
        d[r["tier"]] = min(d.get(r["tier"], 1e9), r["price_12wk"])
    return [dict(provider=k[0], pharmacy=k[1], **v) for k, v in best.items() if len(v) == 2]


def comp_cost(pair, weeks):
    m = COMP["membership"]
    if pair["provider"] == m["provider"]:  # annual fee charged at the start of each year
        return m["per_4wk"] * weeks / 4 + m["per_year"] * -(-weeks // 52)
    w = COMP["weeks_per_plan"]
    return pair["starter"] * min(weeks, w) / w + pair["higher"] * max(weeks - w, 0) / w


def comp_range(weeks):
    c = sorted(comp_cost(x, weeks) for x in comp_pairs())
    return dict(n=len(c), low=c[0], median=statistics.median(c), high=c[-1])


def per_point(prod, target, p, weeks=None):
    c = brand_cost(prod, target, weeks or target["weeks"], p)
    return dict(cost=c, per_pp=c / -target["etd"], per_kg=c / (-target["etd"] / 100 * p["wt0"]),
                per_pp_lo=c / -target["lo"], per_pp_hi=c / -target["hi"])


def annual_price(prod, target, p):
    """Steady-state price at the maintenance dose, for the lifetime model."""
    return 365 / prod["days"] * (step_price(prod["steps"][target["step"]], p) + (p["supplies"] if prod["supplies"] else 0))


def qaly(p):
    """Lifetime cost per QALY with the patient's own costs only, at the top maintenance dose."""
    prices = {x["cea"]: annual_price(x, x["targets"][-1], p) for x in SPEC["products"] if x["cea"]}
    q = dict(cea.BASE, c_monitor=p["visits"], c_bmi=cea.BASE["c_bmi"] * p["med_share"])
    r = cea.evaluate(q, prices)
    return {d: dict(price=prices[d], dC=r[d]["dC"], dQ=r[d]["dQ"], icer=r[d]["icer"]) for d in prices}


def main():
    out = dict(products={}, compounded={}, qaly=qaly(BASE), sensitivity={})
    for x in SPEC["products"]:
        for t in x["targets"]:
            y1, y2 = brand_cost(x, t, 52, BASE), brand_cost(x, t, 104, BASE)
            out["products"][f"{x['id']}|{t['label']}"] = dict(
                year1=y1, year2=y2 - y1, five_year=brand_cost(x, t, 260, BASE), income_share=y1 / BASE["income"],
                endpoint=per_point(x, t, BASE), common72=per_point(x, t, BASE, 72))
        t, rows = x["targets"][-1], {}
        for pid in ("late", "visits", "supplies"):
            q = next(q for q in SPEC["parameters"] if q["id"] == pid)
            rows[pid] = [per_point(x, t, dict(BASE, **{pid: q[s]}))["per_pp"] for s in ("low", "high")]
        b = per_point(x, t, BASE)
        rows["effect"] = [b["per_pp_lo"], b["per_pp_hi"]]
        rows["promo"] = [per_point(x, t, dict(BASE, promo=True))["per_pp"], b["per_pp"]]
        out["sensitivity"][x["id"]] = rows
    for w in (12, 52, 104, 260):
        out["compounded"][str(w)] = comp_range(w)
    json.dump(out, open(os.path.join(ROOT, "results", "oop_results.json"), "w", encoding="utf-8"), indent=1)
    for k, r in out["products"].items():
        e = r["endpoint"]
        print(f"{k:22s} y1={r['year1']:.0f} y2={r['year2']:.0f} 5y={r['five_year']:.0f} inc={r['income_share']:.1%} "
              f"per_pp={e['per_pp']:.0f} ({e['per_pp_lo']:.0f}-{e['per_pp_hi']:.0f}) @72wk={r['common72']['per_pp']:.0f}")
    print(out["compounded"]); print(out["qaly"]); print(out["sensitivity"])


if __name__ == "__main__":
    main()
