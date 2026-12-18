/* Cost-effectiveness engine: a line-by-line port of analysis/cea_model.py.
   scripts/check_cea_js.py checks that base case and tornado match Python exactly. */
(function (root) {
  "use strict";
  function make(SPEC, LT) {
    var NORMS = SPEC.utility_age_norms.bands, DRUGS = SPEC.drugs, WTP = [50000, 100000, 150000];
    var BASE = {};
    SPEC.parameters.forEach(function (p) { BASE[p.id] = p.base; });

    function uAge(age) {
      for (var i = 0; i < NORMS.length; i++) if (NORMS[i][0] <= age && age <= NORMS[i][1]) return NORMS[i][2];
      return NORMS[NORMS.length - 1][2];
    }

    function runArm(p, etd, price) {
      var onDrug = etd !== 0, age0 = Math.round(p.age0);
      var cycles = Math.min(Math.round(p.horizon), 101 - age0);
      var hrUnit = Math.pow(p.hr5_mort, 1 / 5), h0 = -Math.log(1 - p.t2d_inc);
      var kgPerBmi = p.wt0 / p.bmi0, bmiCtrl = p.bmi0 * (1 + p.life_loss / 100), d = p.disc;
      var S = 1, T = 0, o = { cost: 0, drug: 0, med: 0, qaly: 0, ly: 0, A: 0, t2d10: null };
      for (var t = 0; t < cycles; t++) {
        var age = age0 + t, on = onDrug ? Math.pow(1 - d, t) : 0, E = 0;
        if (onDrug) {
          E = on * (t === 0 ? p.ramp1 : 1);
          for (var s = 1; s <= t; s++) {
            var k = t - s, res = k === 0 ? p.regain1 : k === 1 ? p.regain2 : 0;
            E += Math.pow(1 - d, s - 1) * d * res;
          }
        }
        var dbmi = p.bmi0 * etd / 100 * E, bmi = bmiCtrl + dbmi;
        var row = LT[Math.min(age, 100)], qlt = p.female * row[1] + (1 - p.female) * row[0];
        var q = Math.min(1, qlt * Math.pow(hrUnit, bmiCtrl - p.bmi_ref) * Math.pow(hrUnit, p.mort_share * dbmi));
        var inc = 1 - Math.exp(-h0 * Math.pow(p.hr_kg, -dbmi * kgPerBmi));
        var Send = S * (1 - q), avg = (S + Send) / 2, Tmid = T + (1 - T) * inc / 2;
        var df = Math.pow(1 + p.disc_rate, -t);
        var util = uAge(age) - p.u_bmi * (bmi - p.bmi_ref) - p.u_t2d * Tmid;
        var med = avg * (p.c_bmi * Math.max(bmi - 30, 0) + p.c_t2d * Tmid);
        var drug = S * on * (price + p.c_monitor);
        o.qaly += df * avg * util; o.ly += df * avg; o.med += df * med; o.drug += df * drug; o.A += df * S * on;
        S = Send; T = T + (1 - T) * inc;
        if (t === 9) o.t2d10 = T;
      }
      o.cost = o.drug + o.med;
      return o;
    }

    function evaluate(p, prices) {
      var ctrl = runArm(p, 0, 0), res = {};
      DRUGS.forEach(function (dn) {
        var a = runArm(p, p["etd_" + dn], prices[dn]);
        var dC = a.cost - ctrl.cost, dQ = a.qaly - ctrl.qaly, nonprice = dC - prices[dn] * a.A, thr = {};
        WTP.forEach(function (w) { thr[String(w)] = (w * dQ - nonprice) / a.A; });
        res[dn] = { dC: dC, dQ: dQ, dLY: a.ly - ctrl.ly, drug_cost: a.drug, med_offset: ctrl.med - a.med,
          icer: dQ > 0 ? dC / dQ : null, threshold: thr, nonprice: nonprice, A: a.A,
          t2d10_avoided_per_1000: 1000 * (ctrl.t2d10 - a.t2d10), cost: a.cost, qaly: a.qaly };
      });
      res.Lifestyle = { cost: ctrl.cost, qaly: ctrl.qaly };
      return res;
    }

    function frontier(res) {
      var opts = Object.keys(res).map(function (k) { return [res[k].cost, res[k].qaly, k]; })
        .sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
      function dominatedBy(o) {
        return opts.some(function (x) { return x[0] <= o[0] && x[1] >= o[1] && !(x[0] === o[0] && x[1] === o[1]); });
      }
      var keep = opts.filter(function (o) { return !dominatedBy(o); }), changed = true;
      while (changed) {
        changed = false;
        for (var i = 1; i < keep.length - 1; i++) {
          var r1 = (keep[i][0] - keep[i - 1][0]) / (keep[i][1] - keep[i - 1][1]);
          var r2 = (keep[i + 1][0] - keep[i][0]) / (keep[i + 1][1] - keep[i][1]);
          if (r1 > r2) { keep.splice(i, 1); changed = true; break; }
        }
      }
      var rows = [{ option: keep[0][2], icer: null }];
      for (var j = 1; j < keep.length; j++)
        rows.push({ option: keep[j][2], vs: keep[j - 1][2], icer: (keep[j][0] - keep[j - 1][0]) / (keep[j][1] - keep[j - 1][1]) });
      var on = rows.map(function (r) { return r.option; });
      var dom = opts.filter(function (o) { return on.indexOf(o[2]) < 0; })
        .map(function (o) { return { option: o[2], type: dominatedBy(o) ? "dominated" : "extendedly dominated" }; });
      return { frontier: rows, dominated: dom };
    }

    function tornado(p0, prices, drug) {
      var rows = [], base = evaluate(p0, prices)[drug].icer;
      SPEC.parameters.forEach(function (prm) {
        var id = prm.id;
        if (prm.low === prm.high || (id.indexOf("etd_") === 0 && id !== "etd_" + drug)) return;
        var v = {};
        ["low", "high"].forEach(function (side) {
          var p = Object.assign({}, p0); p[id] = prm[side];
          v[side] = evaluate(p, prices)[drug].icer;
        });
        rows.push({ id: id, label: prm.label, low: prm.low, high: prm.high, icer_low: v.low, icer_high: v.high });
      });
      rows.sort(function (a, b) {
        return Math.abs((b.icer_high == null ? 1e9 : b.icer_high) - (b.icer_low == null ? 1e9 : b.icer_low)) -
               Math.abs((a.icer_high == null ? 1e9 : a.icer_high) - (a.icer_low == null ? 1e9 : a.icer_low));
      });
      return { base: base, rows: rows };
    }

    /* seeded random numbers for the in-browser PSA */
    function rng(seed) {
      var a = seed >>> 0, spare = null;
      function u() { a = (a + 0x6D2B79F5) >>> 0; var t = a; t = Math.imul(t ^ (t >>> 15), t | 1);
        t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }
      function n() { if (spare !== null) { var s = spare; spare = null; return s; }
        var x, y, r; do { x = 2 * u() - 1; y = 2 * u() - 1; r = x * x + y * y; } while (r === 0 || r >= 1);
        var m = Math.sqrt(-2 * Math.log(r) / r); spare = y * m; return x * m; }
      function g(k) { if (k < 1) return g(k + 1) * Math.pow(u(), 1 / k);
        var d = k - 1 / 3, c = 1 / Math.sqrt(9 * d);
        for (;;) { var x = n(), v = 1 + c * x; if (v <= 0) continue; v = v * v * v; var U = u();
          if (Math.log(U) < 0.5 * x * x + d - d * v + d * Math.log(v)) return d * v; } }
      return { u: u, n: n, g: g };
    }

    function psa(p0, prices, n, seed) {
      var R = rng(seed || 2026), keys = DRUGS.concat(["Lifestyle"]), C = {}, Q = {};
      keys.forEach(function (k) { C[k] = []; Q[k] = []; });
      for (var i = 0; i < n; i++) {
        var p = Object.assign({}, p0);
        SPEC.parameters.forEach(function (prm) {
          var d = prm.dist_params || {};
          if (prm.dist === "normal") p[prm.id] = d.mean + d.sd * R.n();
          else if (prm.dist === "uniform") p[prm.id] = d.min + (d.max - d.min) * R.u();
          else if (prm.dist === "beta") { var x = R.g(d.alpha), y = R.g(d.beta); p[prm.id] = x / (x + y); }
          else if (prm.dist === "lognormal") p[prm.id] = Math.exp(d.meanlog + d.sdlog * R.n());
          else if (prm.dist === "gamma") p[prm.id] = R.g(d.shape) * d.scale;
        });
        var r = evaluate(p, prices);
        keys.forEach(function (k) { C[k].push(r[k].cost); Q[k].push(r[k].qaly); });
      }
      var grid = [], best = {}, vsLife = {};
      keys.forEach(function (k) { best[k] = []; });
      DRUGS.forEach(function (k) { vsLife[k] = []; });
      for (var w = 0; w <= 300000; w += 5000) {
        grid.push(w);
        var cnt = {}; keys.forEach(function (k) { cnt[k] = 0; });
        var cv = {}; DRUGS.forEach(function (k) { cv[k] = 0; });
        for (var j = 0; j < n; j++) {
          var bk = null, bv = -Infinity;
          keys.forEach(function (k) { var v = w * Q[k][j] - C[k][j]; if (v > bv) { bv = v; bk = k; } });
          cnt[bk]++;
          DRUGS.forEach(function (k) { if (w * Q[k][j] - C[k][j] > w * Q.Lifestyle[j] - C.Lifestyle[j]) cv[k]++; });
        }
        keys.forEach(function (k) { best[k].push(cnt[k] / n); });
        DRUGS.forEach(function (k) { vsLife[k].push(cv[k] / n); });
      }
      var sc = {};
      DRUGS.forEach(function (k) { sc[k] = C[k].map(function (c, j) { return [c - C.Lifestyle[j], Q[k][j] - Q.Lifestyle[j]]; }); });
      return { n: n, grid: grid, ceac_best: best, ceac_vs_lifestyle: vsLife, scatter: sc };
    }

    return { BASE: BASE, DRUGS: DRUGS, evaluate: evaluate, frontier: frontier, tornado: tornado, psa: psa, runArm: runArm };
  }
  if (typeof module !== "undefined" && module.exports) module.exports = make; else root.makeCEA = make;
})(this);
