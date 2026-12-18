"""Cost-effectiveness of GLP-1-based medicines vs lifestyle alone, using this repo's meta-analysis.

A deliberately simple, fully transparent cohort model (annual cycles, US payer perspective):
  weight loss (meta-analysis) -> BMI -> quality of life, type 2 diabetes risk, mortality, medical costs.
Every input lives in data/cea_parameters.json with its source; nothing numeric is hard-coded below.

Outputs results/cea_results.json: base case for each price scenario, efficiency frontier, threshold
prices, one-way sensitivity (tornado), probabilistic sensitivity (PSA) and the cost-effectiveness
acceptability curve. The same model runs in the browser (site/cea_template.html); scripts/check_cea_js.py
checks that both give identical base-case and tornado numbers.
"""
import csv, json, math, os
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SPEC = json.load(open(os.path.join(ROOT, "data", "cea_parameters.json"), encoding="utf-8"))
LT = {int(r["age"]): (float(r["qx_male"]), float(r["qx_female"]))
      for r in csv.DictReader(open(os.path.join(ROOT, SPEC["life_table"]["file"]), encoding="utf-8"))}
NORMS = SPEC["utility_age_norms"]["bands"]
DRUGS = SPEC["drugs"]
BASE = {p["id"]: p["base"] for p in SPEC["parameters"]}
WTP = [50000, 100000, 150000]


def u_age(age):
    for lo, hi, u in NORMS:
        if lo <= age <= hi:
            return u
    return NORMS[-1][2]


def run_arm(p, etd, price):
    """One arm. etd = extra % weight change vs lifestyle (0 for lifestyle alone); price = annual drug cost."""
    on_drug = etd != 0
    age0 = int(p["age0"])
    cycles = min(int(p["horizon"]), 101 - age0)
    hr_unit = p["hr5_mort"] ** (1 / 5)
    h0 = -math.log(1 - p["t2d_inc"])
    kg_per_bmi = p["wt0"] / p["bmi0"]
    bmi_ctrl = p["bmi0"] * (1 + p["life_loss"] / 100)
    d = p["disc"]
    S, T = 1.0, 0.0
    out = dict(cost=0.0, drug=0.0, med=0.0, qaly=0.0, ly=0.0, A=0.0, t2d10=None)
    for t in range(cycles):
        age = age0 + t
        on = (1 - d) ** t if on_drug else 0.0
        E = 0.0
        if on_drug:
            E = on * (p["ramp1"] if t == 0 else 1.0)
            for s in range(1, t + 1):  # stopped at start of year s
                k = t - s
                res = p["regain1"] if k == 0 else p["regain2"] if k == 1 else 0.0
                E += (1 - d) ** (s - 1) * d * res
        dbmi = p["bmi0"] * etd / 100 * E  # <= 0
        bmi = bmi_ctrl + dbmi
        qm, qf = LT[min(age, 100)]
        qlt = p["female"] * qf + (1 - p["female"]) * qm
        q = min(1.0, qlt * hr_unit ** (bmi_ctrl - p["bmi_ref"]) * hr_unit ** (p["mort_share"] * dbmi))
        inc = 1 - math.exp(-h0 * p["hr_kg"] ** (-dbmi * kg_per_bmi))
        S_end = S * (1 - q)
        avg = (S + S_end) / 2
        T_mid = T + (1 - T) * inc / 2
        df = (1 + p["disc_rate"]) ** -t
        util = u_age(age) - p["u_bmi"] * (bmi - p["bmi_ref"]) - p["u_t2d"] * T_mid
        med = avg * (p["c_bmi"] * max(bmi - 30, 0) + p["c_t2d"] * T_mid)
        drug = S * on * (price + p["c_monitor"])
        out["qaly"] += df * avg * util
        out["ly"] += df * avg
        out["med"] += df * med
        out["drug"] += df * drug
        out["A"] += df * S * on
        S, T = S_end, T + (1 - T) * inc
        if t == 9:
            out["t2d10"] = T  # share of survivors with T2D after 10 years
    out["cost"] = out["drug"] + out["med"]
    return out


def evaluate(p, prices):
    ctrl = run_arm(p, 0.0, 0.0)
    res = {}
    for dname in DRUGS:
        a = run_arm(p, p["etd_" + dname], prices[dname])
        dC, dQ = a["cost"] - ctrl["cost"], a["qaly"] - ctrl["qaly"]
        nonprice = dC - prices[dname] * a["A"]
        res[dname] = dict(
            dC=dC, dQ=dQ, dLY=a["ly"] - ctrl["ly"],
            drug_cost=a["drug"], med_offset=ctrl["med"] - a["med"],
            icer=dC / dQ if dQ > 0 else None,
            threshold={str(w): (w * dQ - nonprice) / a["A"] for w in WTP},
            t2d10_avoided_per_1000=1000 * (ctrl["t2d10"] - a["t2d10"]),
            cost=a["cost"], qaly=a["qaly"])
    res["Lifestyle"] = dict(cost=ctrl["cost"], qaly=ctrl["qaly"])
    return res


def frontier(res):
    """Efficiency frontier: drop strictly and extendedly dominated options; return incremental ICERs."""
    opts = sorted([(v["cost"], v["qaly"], k) for k, v in res.items()])
    keep = [o for o in opts if not any(c <= o[0] and q >= o[1] and (c, q) != o[:2] for c, q, _ in opts)]
    changed = True
    while changed:
        changed = False
        for i in range(1, len(keep) - 1):
            r1 = (keep[i][0] - keep[i - 1][0]) / (keep[i][1] - keep[i - 1][1])
            r2 = (keep[i + 1][0] - keep[i][0]) / (keep[i + 1][1] - keep[i][1])
            if r1 > r2:
                keep.pop(i); changed = True; break
    rows = [dict(option=keep[0][2], icer=None)]
    for i in range(1, len(keep)):
        rows.append(dict(option=keep[i][2], vs=keep[i - 1][2],
                         icer=(keep[i][0] - keep[i - 1][0]) / (keep[i][1] - keep[i - 1][1])))
    on = [r["option"] for r in rows]
    strict = [k for c, q, k in opts if any(c2 <= c and q2 >= q and (c2, q2) != (c, q) for c2, q2, _ in opts)]
    dominated = [dict(option=k, type="dominated" if k in strict else "extendedly dominated")
                 for _, _, k in opts if k not in on]
    return dict(frontier=rows, dominated=dominated)


def tornado(prices):
    out = {}
    base = evaluate(BASE, prices)
    for dname in DRUGS:
        rows = []
        for prm in SPEC["parameters"]:
            pid = prm["id"]
            if prm["low"] == prm["high"] or (pid.startswith("etd_") and pid != "etd_" + dname):
                continue
            vals = {}
            for side in ("low", "high"):
                p = dict(BASE); p[pid] = prm[side]
                vals[side] = evaluate(p, prices)[dname]["icer"]
            rows.append(dict(id=pid, label=prm["label"], low=prm["low"], high=prm["high"],
                             icer_low=vals["low"], icer_high=vals["high"]))
        rows.sort(key=lambda r: -abs((r["icer_high"] or 1e9) - (r["icer_low"] or 1e9)))
        out[dname] = dict(base=base[dname]["icer"], rows=rows)
    return out


def draw(rng, n):
    draws = {k: np.full(n, float(v)) for k, v in BASE.items()}
    for prm in SPEC["parameters"]:
        dp, kind = prm.get("dist_params", {}), prm["dist"]
        if kind == "normal":
            draws[prm["id"]] = rng.normal(dp["mean"], dp["sd"], n)
        elif kind == "uniform":
            draws[prm["id"]] = rng.uniform(dp["min"], dp["max"], n)
        elif kind == "beta":
            draws[prm["id"]] = rng.beta(dp["alpha"], dp["beta"], n)
        elif kind == "lognormal":
            draws[prm["id"]] = np.exp(rng.normal(dp["meanlog"], dp["sdlog"], n))
        elif kind == "gamma":
            draws[prm["id"]] = rng.gamma(dp["shape"], dp["scale"], n)
    return draws


def psa(prices, n=2000, seed=2026):
    rng = np.random.default_rng(seed)
    dr = draw(rng, n)
    C = {k: np.zeros(n) for k in DRUGS + ["Lifestyle"]}
    Q = {k: np.zeros(n) for k in DRUGS + ["Lifestyle"]}
    for i in range(n):
        p = {k: float(v[i]) for k, v in dr.items()}
        r = evaluate(p, prices)
        for k in C:
            C[k][i], Q[k][i] = r[k]["cost"], r[k]["qaly"]
    grid = list(range(0, 300001, 5000))
    ceac_best = {k: [] for k in C}
    ceac_vs_life = {k: [] for k in DRUGS}
    for w in grid:
        nmb = {k: w * Q[k] - C[k] for k in C}
        stack = np.vstack([nmb[k] for k in C])
        best = np.argmax(stack, axis=0)
        for j, k in enumerate(C):
            ceac_best[k].append(float(np.mean(best == j)))
        for k in DRUGS:
            ceac_vs_life[k].append(float(np.mean(nmb[k] > nmb["Lifestyle"])))
    summ = {}
    for k in DRUGS:
        dC, dQ = C[k] - C["Lifestyle"], Q[k] - Q["Lifestyle"]
        summ[k] = dict(dC_mean=float(dC.mean()), dQ_mean=float(dQ.mean()),
                       icer_of_means=float(dC.mean() / dQ.mean()),
                       dC_95=[float(x) for x in np.percentile(dC, [2.5, 97.5])],
                       dQ_95=[float(x) for x in np.percentile(dQ, [2.5, 97.5])],
                       p_ce={str(w): float(np.mean(w * dQ - dC > 0)) for w in WTP},
                       scatter=[[round(float(a), 0), round(float(b), 4)] for a, b in zip(dC[:500], dQ[:500])])
    return dict(n=n, seed=seed, grid=grid, ceac_best=ceac_best, ceac_vs_lifestyle=ceac_vs_life, summary=summ)


def main():
    out = dict(spec_version=SPEC["_about"][:40], scenarios={})
    for key, sc in SPEC["price_scenarios"].items():
        r = evaluate(BASE, sc["prices"])
        out["scenarios"][key] = dict(label=sc["label"], prices=sc["prices"], results=r, frontier=frontier(r))
    net = SPEC["price_scenarios"]["net"]["prices"]
    out["tornado_net"] = tornado(net)
    out["psa_net"] = psa(net)
    json.dump(out, open(os.path.join(ROOT, "results", "cea_results.json"), "w", encoding="utf-8"), indent=1)

    print("Base case, net prices")
    for k in DRUGS:
        r = out["scenarios"]["net"]["results"][k]
        print(f"  {k:15s} dC={r['dC']:>9,.0f} dQ={r['dQ']:.3f} dLY={r['dLY']:.3f} ICER={r['icer']:>9,.0f} "
              f"offset={r['med_offset']:,.0f} thr100k={r['threshold']['100000']:,.0f} T2D10={r['t2d10_avoided_per_1000']:.1f}")
    print("  frontier:", out["scenarios"]["net"]["frontier"])
    for key in SPEC["price_scenarios"]:
        print(key, {k: round(out["scenarios"][key]["results"][k]["icer"]) for k in DRUGS})
    for k in DRUGS:
        s = out["psa_net"]["summary"][k]
        print("PSA", k, round(s["icer_of_means"]), s["p_ce"])


if __name__ == "__main__":
    main()
