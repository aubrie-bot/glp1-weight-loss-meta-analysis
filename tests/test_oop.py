"""Hand-calculable checks of analysis/oop_model.py. Run: python tests/test_oop.py"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analysis"))
import oop_model as m

P = {x["id"]: x for x in m.SPEC["products"]}
bare = dict(m.BASE, visits=0, supplies=0)
t = lambda pid, label: next(q for q in P[pid]["targets"] if q["label"] == label)
near = lambda a, b: abs(a - b) < 1e-6

# Zepbound year 1 = 13 fills
z = P["zepbound"]
assert near(m.brand_cost(z, t("zepbound", "5 mg"), 52, bare), 299 + 12 * 399)
assert near(m.brand_cost(z, t("zepbound", "15 mg"), 52, bare), 299 + 399 + 11 * 449)
# every refill late: 7.5 mg at $499, 10 mg and above at $699
assert near(m.brand_cost(z, t("zepbound", "15 mg"), 52, dict(bare, late=1)), 299 + 399 + 499 + 10 * 699)
# visits and supplies: $250 + 13 x $5
assert near(m.brand_cost(z, t("zepbound", "15 mg"), 52, m.BASE) - m.brand_cost(z, t("zepbound", "15 mg"), 52, bare), 315)

# Wegovy pen: flat $349, or two fills at $199 with the introductory offer
w = P["wegovy_pen"]
assert near(m.brand_cost(w, t("wegovy_pen", "2.4 mg"), 52, bare), 13 * 349)
assert near(m.brand_cost(w, t("wegovy_pen", "2.4 mg"), 52, dict(bare, promo=True)), 2 * 199 + 11 * 349)

# Tablets: 364 days = 12 fills of 30 days + 4/30 of a fill
assert near(m.brand_cost(P["wegovy_pill"], t("wegovy_pill", "25 mg"), 52, bare), 149 + 199 + (10 + 4 / 30) * 299)
assert near(m.brand_cost(P["foundayo"], t("foundayo", "17.2 mg"), 52, bare), 149 + 199 + (10 + 4 / 30) * 299)

# Cost per percentage point = cost to the trial end point / placebo-subtracted loss (72 weeks = 18 fills)
assert near(m.per_point(z, t("zepbound", "15 mg"), bare)["per_pp"], (299 + 399 + 16 * 449) / 17.8)

# Compounded: 12 starter weeks + 40 higher-dose weeks; the membership plan pays its fee once a year
assert near(m.comp_cost(dict(provider="x", starter=300, higher=360), 52), 300 + 360 * 40 / 12)
assert near(m.comp_cost(dict(provider="Collective"), 52), 13 * 69 + 199)
assert near(m.comp_cost(dict(provider="Collective"), 53), 69 * 53 / 4 + 2 * 199)
# the list's own $406 for Collective's first 12 weeks
assert near(m.comp_cost(dict(provider="Collective"), 12), 406)
assert len(m.SPEC["compounded"]["plans"]) == 64

# Patient view of cost per QALY: the patient keeping all savings reproduces the payer model at the same price
q = m.qaly(dict(m.BASE, med_share=1.0))
r = m.cea.evaluate(m.cea.BASE, {k: v["price"] for k, v in q.items()})
assert all(near(q[k]["icer"], r[k]["icer"]) for k in q)
print("all checks passed")
