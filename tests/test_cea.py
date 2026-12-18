"""Hand-calculable checks of analysis/cea_model.py. Run: python tests/test_cea.py"""
import math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "analysis"))
import cea_model as m

def p(**kw):
    q = dict(m.BASE); q.update(kw); return q

# 1. QALYs only from BMI, no deaths, no discounting, no discontinuation, 3 years:
#    dQ = u_bmi * bmi0 * |etd|/100 * (ramp1 + 1 + 1)
q = p(horizon=3, disc=0, disc_rate=0, mort_share=0, u_t2d=0, c_bmi=0, c_monitor=0)
a, c = m.run_arm(q, -10.0, 1000.0), m.run_arm(q, 0.0, 0.0)
expect_per_alive = q["u_bmi"] * q["bmi0"] * 0.10
# switch off mortality so the identity is exact
saved = dict(m.LT); m.LT.clear(); m.LT.update({k: (0.0, 0.0) for k in saved})
a, c = m.run_arm(q, -10.0, 1000.0), m.run_arm(q, 0.0, 0.0)
assert abs((a["qaly"] - c["qaly"]) - expect_per_alive * (q["ramp1"] + 2)) < 1e-12
# drug cost = 3 years x price, nothing else
assert abs(a["drug"] - 3000) < 1e-9 and abs(a["A"] - 3) < 1e-12

# 2. Discontinuation and regain: d=0.5, 3 years, effect = 0.6 | 0.5 + 0.5*r1 | 0.25 + 0.25*r1 + 0.5*r2
q2 = dict(q, disc=0.5)
a = m.run_arm(q2, -10.0, 1000.0)
E = [q2["ramp1"], 0.5 + 0.5 * q2["regain1"], 0.25 + 0.25 * q2["regain1"] + 0.5 * q2["regain2"]]
assert abs((a["qaly"] - c["qaly"]) - expect_per_alive * sum(E)) < 1e-12
assert abs(a["drug"] - 1000 * (1 + 0.5 + 0.25)) < 1e-9

# 3. T2D after 10 years with a constant effect: 1 - (1 - inc)^10, inc = 1 - exp(-h0 * hr_kg^kg)
q3 = p(horizon=10, ramp1=1.0, disc=0)
a, c = m.run_arm(q3, -10.0, 0.0), m.run_arm(q3, 0.0, 0.0)
kg = q3["bmi0"] * 0.10 * q3["wt0"] / q3["bmi0"]
h0 = -math.log(1 - q3["t2d_inc"])
inc = 1 - math.exp(-h0 * q3["hr_kg"] ** kg)
assert abs(a["t2d10"] - (1 - (1 - inc) ** 10)) < 1e-12
assert abs(c["t2d10"] - (1 - (1 - q3["t2d_inc"]) ** 10)) < 1e-12
m.LT.clear(); m.LT.update(saved)

# 4. Threshold price really gives ICER = WTP
r = m.evaluate(m.BASE, m.SPEC["price_scenarios"]["net"]["prices"])
for d in m.DRUGS:
    pr = dict(m.SPEC["price_scenarios"]["net"]["prices"]); pr[d] = r[d]["threshold"]["100000"]
    assert abs(m.evaluate(m.BASE, pr)[d]["icer"] - 100000) < 1e-6
print("all CEA checks passed")
