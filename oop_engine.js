/* Patient out-of-pocket engine: a port of analysis/oop_model.py. scripts/check_oop_js.py checks they match. */
(function (root) {
  "use strict";
  function make(SPEC, CEA) {
    var BASE = { promo: false }, COMP = SPEC.compounded;
    SPEC.parameters.forEach(function (p) { BASE[p.id] = p.base; });

    function stepPrice(s, p) {
      var onTime = p.promo ? s.promo : s.price;
      return (1 - p.late) * onTime + p.late * Math.max(s.late, onTime);
    }
    function brandCost(x, t, weeks, p) {
      var left = weeks * 7, k = 0, cost = 0;
      while (left > 0) {
        cost += Math.min(1, left / x.days) * (stepPrice(x.steps[Math.min(k, t.step)], p) + (x.supplies ? p.supplies : 0));
        left -= x.days; k++;
      }
      return cost + p.visits * weeks / 52;
    }
    function compPairs() {
      var best = {};
      COMP.plans.forEach(function (r) {
        var key = r.provider + "|" + r.pharmacy;
        var d = best[key] = best[key] || { provider: r.provider, pharmacy: r.pharmacy };
        d[r.tier] = Math.min(d[r.tier] || 1e9, r.price_12wk);
      });
      return Object.keys(best).map(function (k) { return best[k]; }).filter(function (d) { return d.starter && d.higher; });
    }
    var PAIRS = compPairs();
    function compCost(d, weeks) {
      var m = COMP.membership, w = COMP.weeks_per_plan;
      if (d.provider === m.provider) return m.per_4wk * weeks / 4 + m.per_year * Math.ceil(weeks / 52);
      return d.starter * Math.min(weeks, w) / w + d.higher * Math.max(weeks - w, 0) / w;
    }
    function compRange(weeks) {
      var c = PAIRS.map(function (d) { return compCost(d, weeks); }).sort(function (a, b) { return a - b; }), n = c.length, h = n >> 1;
      return { n: n, low: c[0], median: n % 2 ? c[h] : (c[h - 1] + c[h]) / 2, high: c[n - 1] };
    }
    function perPoint(x, t, p, weeks) {
      var c = brandCost(x, t, weeks || t.weeks, p);
      return { cost: c, per_pp: c / -t.etd, per_kg: c / (-t.etd / 100 * p.wt0), per_pp_lo: c / -t.lo, per_pp_hi: c / -t.hi };
    }
    function annualPrice(x, t, p) { return 365 / x.days * (stepPrice(x.steps[t.step], p) + (x.supplies ? p.supplies : 0)); }
    function qaly(p) {
      var prices = {};
      SPEC.products.forEach(function (x) { if (x.cea) prices[x.cea] = annualPrice(x, x.targets[x.targets.length - 1], p); });
      var r = CEA.evaluate(Object.assign({}, CEA.BASE, { c_monitor: p.visits, c_bmi: CEA.BASE.c_bmi * p.med_share }), prices), out = {};
      Object.keys(prices).forEach(function (d) { out[d] = { price: prices[d], dC: r[d].dC, dQ: r[d].dQ, icer: r[d].icer }; });
      return out;
    }
    return { BASE: BASE, PAIRS: PAIRS, brandCost: brandCost, compCost: compCost, compRange: compRange, perPoint: perPoint, qaly: qaly };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make; else root.makeOOP = make;
})(typeof window !== "undefined" ? window : this);
