"""Random-effects meta-analysis of placebo-controlled phase 3 trials of incretin-based
anti-obesity drugs. Outcome: placebo-subtracted % change in body weight.

Run:  python analysis/meta_analysis.py      -> results/results.json

Methods
-------
* Effect size per trial: estimated treatment difference (ETD) in percentage points, with
  SE = (CI_high - CI_low) / (2 * 1.96). Where a paper did not report the ETD's CI, the SE is
  derived (see `se_for`) and flagged.
* Pooling: random effects, tau^2 by REML (primary) and DerSimonian-Laird (check), 95% CI by
  Hartung-Knapp-Sidik-Jonkman (HKSJ), which is better calibrated with few or heterogeneous studies.
* Heterogeneity: Q, I^2, tau, and a 95% prediction interval (t with k-2 df).
* Subgroups: agent, drug class, diabetes status; test for subgroup differences (Q_between).
* Meta-regression (REML, Knapp-Hartung): agent class and diabetes status together.
* Sensitivity: leave-one-out; excluding design outliers; excluding derived SEs.
* Small-study effects: Egger regression (interpret cautiously: k is small and effects
  are heterogeneous by design, not only by study size).
"""
import csv
import json
import math
import os
from typing import Dict, List

import numpy as np
from scipy import optimize, stats

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
Z = stats.norm.ppf(0.975)


def se_for(r: dict) -> float:
    if r["ci_low"] and r["ci_high"]:
        return (float(r["ci_high"]) - float(r["ci_low"])) / (2 * Z)
    if r["etd_source"] == "derived_arms":
        # per-arm CIs are in the design note: "(arm lo to hi; placebo lo to hi)"
        import re
        nums = [float(x) for x in re.findall(r"-?\d+\.\d+", r["design_note"].split("(", 1)[1])]
        # nums: [dose?, lo, hi, lo, hi] -> take the last four numbers
        a_lo, a_hi, p_lo, p_hi = nums[-4:]
        se_a, se_p = (a_hi - a_lo) / (2 * Z), (p_hi - p_lo) / (2 * Z)
        return math.sqrt(se_a ** 2 + se_p ** 2)
    if r["etd_source"] == "derived_kg":
        # SCALE Obesity and Prediabetes: kg difference CI / mean baseline weight
        return ((-5.1 - -6.0) / (2 * Z)) / 106.2 * 100
    raise ValueError(f"no SE for {r['trial']}")


def load() -> List[dict]:
    with open(os.path.join(ROOT, "data", "trials.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    for r in rows:
        r["y"] = float(r["etd"])
        r["se"] = se_for(r)
        r["derived"] = r["etd_source"] != "reported"
    return rows


# ---------- core estimators ----------
def tau2_dl(y, v):
    w = 1 / v
    mu = np.sum(w * y) / np.sum(w)
    q = np.sum(w * (y - mu) ** 2)
    c = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    return max(0.0, (q - (len(y) - 1)) / c)


def tau2_reml(y, v, X=None):
    X = np.ones((len(y), 1)) if X is None else X

    def nll(t2):
        w = 1 / (v + t2)
        W = np.diag(w)
        XtWX = X.T @ W @ X
        beta = np.linalg.solve(XtWX, X.T @ W @ y)
        r = y - X @ beta
        return 0.5 * (np.sum(np.log(v + t2)) + np.log(np.linalg.det(XtWX)) + np.sum(w * r ** 2))

    hi = max(1.0, 10 * np.var(y))
    res = optimize.minimize_scalar(nll, bounds=(0, hi), method="bounded", options={"xatol": 1e-10})
    return float(res.x)


def pool(y, se, method="REML") -> Dict:
    y, se = np.asarray(y, float), np.asarray(se, float)
    v = se ** 2
    k = len(y)
    w_fe = 1 / v
    mu_fe = np.sum(w_fe * y) / np.sum(w_fe)
    q = float(np.sum(w_fe * (y - mu_fe) ** 2))
    i2 = max(0.0, (q - (k - 1)) / q) * 100 if q > 0 else 0.0
    t2 = tau2_reml(y, v) if method == "REML" else tau2_dl(y, v)
    w = 1 / (v + t2)
    mu = float(np.sum(w * y) / np.sum(w))
    se_mu = math.sqrt(1 / np.sum(w))
    out = {"k": k, "mu": mu, "tau2": t2, "tau": math.sqrt(t2), "Q": q, "Q_p": float(1 - stats.chi2.cdf(q, k - 1)) if k > 1 else None,
           "I2": i2, "weights": list(w / np.sum(w) * 100)}
    # Wald CI
    out["ci_wald"] = [mu - Z * se_mu, mu + Z * se_mu]
    # HKSJ CI
    if k > 1:
        qhk = float(np.sum(w * (y - mu) ** 2) / (k - 1))
        se_hk = math.sqrt(max(qhk, 1e-12) / np.sum(w))
        tcrit = stats.t.ppf(0.975, k - 1)
        out["ci"] = [mu - tcrit * se_hk, mu + tcrit * se_hk]
        out["se"] = se_hk
    else:
        out["ci"] = out["ci_wald"]
        out["se"] = se_mu
    # prediction interval
    if k > 2:
        tpi = stats.t.ppf(0.975, k - 2)
        half = tpi * math.sqrt(t2 + se_mu ** 2)
        out["pi"] = [mu - half, mu + half]
    else:
        out["pi"] = None
    return out


def subgroups(rows, key) -> Dict:
    groups = {}
    for r in rows:
        groups.setdefault(r[key], []).append(r)
    res = {g: pool([r["y"] for r in rs], [r["se"] for r in rs]) for g, rs in groups.items()}
    # test for subgroup differences (random-effects, between-group Q on pooled estimates)
    est = np.array([res[g]["mu"] for g in res])
    se = np.array([res[g]["se"] for g in res])
    w = 1 / se ** 2
    m = np.sum(w * est) / np.sum(w)
    qb = float(np.sum(w * (est - m) ** 2))
    dfb = len(res) - 1
    return {"groups": res, "Q_between": qb, "df": dfb, "p": float(1 - stats.chi2.cdf(qb, dfb)) if dfb > 0 else None}


def meta_regression(rows) -> Dict:
    """REML meta-regression with Knapp-Hartung adjusted SEs. Reference: GLP-1 RA, no diabetes."""
    y = np.array([r["y"] for r in rows])
    v = np.array([r["se"] ** 2 for r in rows])
    names = ["intercept (GLP-1 RA, no diabetes)", "GIP/GLP-1 RA vs GLP-1 RA", "Amylin + GLP-1 RA vs GLP-1 RA", "Type 2 diabetes (yes vs no)"]
    X = np.column_stack([
        np.ones(len(rows)),
        [1.0 if r["class"] == "GIP/GLP-1 RA" else 0.0 for r in rows],
        [1.0 if r["class"] == "Amylin + GLP-1 RA" else 0.0 for r in rows],
        [1.0 if r["diabetes"] == "Yes" else 0.0 for r in rows],
    ])
    keep = [i for i, r in enumerate(rows) if r["diabetes"] != "Mixed"]
    X, y, v = X[keep], y[keep], v[keep]
    t2 = tau2_reml(y, v, X)
    w = 1 / (v + t2)
    W = np.diag(w)
    cov = np.linalg.inv(X.T @ W @ X)
    beta = cov @ X.T @ W @ y
    resid = y - X @ beta
    k, p = X.shape
    s2 = max(1.0, float(np.sum(w * resid ** 2) / (k - p)))  # Knapp-Hartung (truncated at 1)
    se = np.sqrt(np.diag(cov) * s2)
    tcrit = stats.t.ppf(0.975, k - p)
    tau2_null = tau2_reml(y, v)
    r2 = max(0.0, (tau2_null - t2) / tau2_null * 100) if tau2_null > 0 else 0.0
    return {"k": int(k), "tau2_residual": t2, "R2_percent": r2,
            "terms": [{"term": n, "beta": float(b), "se": float(s), "ci": [float(b - tcrit * s), float(b + tcrit * s)],
                       "p": float(2 * (1 - stats.t.cdf(abs(b / s), k - p)))} for n, b, s in zip(names, beta, se)],
            "note": "STEP 6 (mixed diabetes status) excluded from the regression."}


def egger(rows) -> Dict:
    y = np.array([r["y"] for r in rows])
    se = np.array([r["se"] for r in rows])
    zz, prec = y / se, 1 / se
    res = stats.linregress(prec, zz)
    k = len(y)
    t = res.intercept / res.intercept_stderr
    return {"intercept": float(res.intercept), "se": float(res.intercept_stderr),
            "p": float(2 * (1 - stats.t.cdf(abs(t), k - 2))), "k": k}


def external_check(rows) -> Dict:
    """Indirect tirzepatide-vs-semaglutide (SC) contrast from placebo-controlled trials in people
    without diabetes, compared with the head-to-head SURMOUNT-5 trial (not part of the pooled set)."""
    def grp(agent):
        s = [r for r in rows if r["agent"] == agent and r["diabetes"] == "No" and r["trial"] != "SURMOUNT-3"]
        return pool([r["y"] for r in s], [r["se"] for r in s]), [r["trial"] for r in s]
    (t, tn), (m, mn) = grp("Tirzepatide"), grp("Semaglutide SC")
    d = t["mu"] - m["mu"]
    se = math.sqrt(t["se"] ** 2 + m["se"] ** 2)
    # SURMOUNT-5 (Aronne, NEJM 2025): -20.2% (95% CI -21.4 to -19.1) vs -13.7% (-14.9 to -12.6)
    s_t, s_m = (-19.1 - -21.4) / (2 * Z), (-12.6 - -14.9) / (2 * Z)
    h2h_se = math.sqrt(s_t ** 2 + s_m ** 2)
    return {"indirect": {"diff": d, "ci": [d - Z * se, d + Z * se], "tirzepatide_trials": tn, "semaglutide_trials": mn},
            "head_to_head": {"trial": "SURMOUNT-5 (NEJM 2025)", "diff": -20.2 - -13.7, "ci": [-6.5 - Z * h2h_se, -6.5 + Z * h2h_se],
                             "url": "https://doi.org/10.1056/NEJMoa2416394"}}


def compare_published(rows, out) -> List[Dict]:
    """Recompute this project's estimate on the subset that matches each published meta-analysis's scope."""
    subsets = {
        "semaglutide_nodm": lambda r: r["agent"] == "Semaglutide SC" and r["diabetes"] == "No",
        "semaglutide_dm": lambda r: r["agent"] == "Semaglutide SC" and r["diabetes"] == "Yes",
        "tirzepatide_nodm": lambda r: r["agent"] == "Tirzepatide" and r["diabetes"] == "No",
        "tirzepatide_all": lambda r: r["agent"] == "Tirzepatide",
        "cagrisema_all": lambda r: r["agent"] == "CagriSema",
        "all_nodm": lambda r: r["diabetes"] == "No",
    }
    res = []
    with open(os.path.join(ROOT, "data", "published_meta_analyses.csv"), encoding="utf-8") as f:
        for p in csv.DictReader(f):
            m = p["match"]
            ours = None
            if m in subsets:
                s = [r for r in rows if subsets[m](r)]
                q = pool([r["y"] for r in s], [r["se"] for r in s])
                ours = {"mu": q["mu"], "ci": q["ci"], "k": q["k"], "trials": [r["trial"] for r in s]}
            elif m.startswith("trial:"):
                r = next(r for r in rows if r["trial"] == m.split(":", 1)[1])
                ours = {"mu": r["y"], "ci": [r["y"] - Z * r["se"], r["y"] + Z * r["se"]], "k": 1, "trials": [r["trial"]]}
            elif m == "tirz_vs_sema":
                e = out["external_check"]["indirect"]
                ours = {"mu": e["diff"], "ci": e["ci"], "k": len(e["tirzepatide_trials"]) + len(e["semaglutide_trials"]),
                        "trials": e["tirzepatide_trials"] + e["semaglutide_trials"]}
            res.append({**{k: p[k] for k in ("id", "citation", "year", "design", "scope", "metric", "url", "note", "match")},
                        "estimate": float(p["estimate"]),
                        "ci": [float(p["ci_low"]), float(p["ci_high"])] if p["ci_low"] else None,
                        "ours": ours})
    return res


def summarize(p):
    return {k: (round(v, 4) if isinstance(v, float) else ([round(x, 4) for x in v] if isinstance(v, list) and v and isinstance(v[0], float) else v))
            for k, v in p.items()}


def main():
    rows = load()
    ys, ses = [r["y"] for r in rows], [r["se"] for r in rows]
    overall = pool(ys, ses)
    overall_dl = pool(ys, ses, "DL")

    loo = []
    for i, r in enumerate(rows):
        rest = [x for j, x in enumerate(rows) if j != i]
        p = pool([x["y"] for x in rest], [x["se"] for x in rest])
        loo.append({"omitted": r["trial"], "mu": p["mu"], "ci": p["ci"], "I2": p["I2"]})

    def subset(pred, label):
        s = [r for r in rows if pred(r)]
        return {"label": label, **summarize(pool([r["y"] for r in s], [r["se"] for r in s]))}

    sensitivity = [
        subset(lambda r: r["trial"] != "SURMOUNT-3", "Excluding SURMOUNT-3 (randomized after a lifestyle lead-in)"),
        subset(lambda r: r["trial"] not in ("SURMOUNT-3", "STEP 3"), "Excluding trials with intensive lifestyle co-intervention (SURMOUNT-3, STEP 3)"),
        subset(lambda r: not r["derived"], "Only trials reporting the ETD and its CI directly"),
        subset(lambda r: r["estimand"].startswith("Treatment"), "Only treatment-policy / treatment-regimen estimands"),
        subset(lambda r: int(r["year"]) <= 2024, "Excluding 2025 trials (newest agents and doses)"),
    ]

    out = {
        "n_trials": len(rows),
        "trials": [{"trial": r["trial"], "year": int(r["year"]), "agent": r["agent"], "class": r["class"], "diabetes": r["diabetes"],
                    "weeks": int(r["weeks"]), "dose": r["dose"], "population": r["population"],
                    "y": r["y"], "se": round(r["se"], 4), "ci": [round(r["y"] - Z * r["se"], 2), round(r["y"] + Z * r["se"], 2)],
                    "derived": r["derived"], "etd_source": r["etd_source"], "estimand": r["estimand"],
                    "drug_change": float(r["drug_change"]), "placebo_change": float(r["placebo_change"]),
                    "n_drug": r["n_drug"], "n_placebo": r["n_placebo"], "note": r["design_note"], "url": r["source_url"],
                    "weight": round(w, 2)} for r, w in zip(rows, overall["weights"])],
        "overall": summarize({k: v for k, v in overall.items() if k != "weights"}),
        "overall_DL": summarize({k: v for k, v in overall_dl.items() if k != "weights"}),
        "by_agent": {k: (summarize({a: b for a, b in v.items() if a != "weights"}) if isinstance(v, dict) else v)
                     for k, v in subgroups(rows, "agent")["groups"].items()},
        "by_agent_test": {k: v for k, v in subgroups(rows, "agent").items() if k != "groups"},
        "by_class": {k: summarize({a: b for a, b in v.items() if a != "weights"}) for k, v in subgroups(rows, "class")["groups"].items()},
        "by_class_test": {k: v for k, v in subgroups(rows, "class").items() if k != "groups"},
        "by_diabetes": {k: summarize({a: b for a, b in v.items() if a != "weights"}) for k, v in subgroups(rows, "diabetes")["groups"].items()},
        "by_diabetes_test": {k: v for k, v in subgroups(rows, "diabetes").items() if k != "groups"},
        "by_agent_no_diabetes": {k: summarize({a: b for a, b in v.items() if a != "weights"})
                                 for k, v in subgroups([r for r in rows if r["diabetes"] == "No"], "agent")["groups"].items()},
        "by_agent_wald": {k: summarize({a: b for a, b in v.items() if a != "weights"})
                          for k, v in subgroups(rows, "agent")["groups"].items()},
        "meta_regression": meta_regression(rows),
        "leave_one_out": loo,
        "sensitivity": sensitivity,
        "egger": egger(rows),
        "external_check": external_check(rows),
    }
    out["published_comparison"] = compare_published(rows, out)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "results.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)

    o = out["overall"]
    print(f"Overall (REML+HKSJ): {o['mu']:.2f} pp, 95% CI {o['ci'][0]:.2f} to {o['ci'][1]:.2f}; "
          f"PI {o['pi'][0]:.2f} to {o['pi'][1]:.2f}; I2 {o['I2']:.1f}%; tau {o['tau']:.2f}")
    print(f"Overall (DL):        {out['overall_DL']['mu']:.2f}; tau {out['overall_DL']['tau']:.2f}")
    for g, v in out["by_agent"].items():
        print(f"  {g:18s} k={v['k']}  {v['mu']:.2f} ({v['ci'][0]:.2f}, {v['ci'][1]:.2f})  I2 {v['I2']:.0f}%")
    print("  agent difference p =", out["by_agent_test"]["p"])
    for g, v in out["by_diabetes"].items():
        print(f"  diabetes={g:6s} k={v['k']}  {v['mu']:.2f} ({v['ci'][0]:.2f}, {v['ci'][1]:.2f})")
    for t in out["meta_regression"]["terms"]:
        print(f"  MR {t['term']:38s} {t['beta']:.2f} ({t['ci'][0]:.2f}, {t['ci'][1]:.2f}) p={t['p']:.4f}")
    print("  MR R2 %:", round(out["meta_regression"]["R2_percent"], 1))
    print("Egger:", out["egger"])
    print("External check:", json.dumps(out["external_check"]))
    for c in out["published_comparison"]:
        o = c["ours"]
        print(f"  {c['citation'][:48]:48s} {c['estimate']:7.2f}  ours {o['mu']:7.2f} ({o['ci'][0]:.2f},{o['ci'][1]:.2f}) k={o['k']} {o['trials']}" if o else f"  {c['citation'][:48]:48s} {c['estimate']:7.2f}  ours: not comparable")


if __name__ == "__main__":
    main()
