# GLP-1-based Therapies for Weight Loss: a Meta-analysis of Phase 3 Trials

**Live site:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/

How much additional weight loss do incretin-based anti-obesity medicines produce compared with placebo,
and why do trial results differ so much? This project pools 18 placebo-controlled phase 3 trials of
liraglutide, semaglutide (injectable and oral), tirzepatide, orforglipron and cagrilintide–semaglutide in
adults with overweight or obesity.

## Main results

| | Placebo-subtracted change in body weight |
|---|---|
| **All 18 trials** (REML, Hartung-Knapp CI) | **−11.0 percentage points** (95% CI −13.4 to −8.7) |
| 95% prediction interval | −21.1 to −0.9 |
| Heterogeneity | I² 98.7%, τ 4.6 pp |

The pooled number matters less than what explains the spread. A meta-regression with **drug class** and
**type 2 diabetes** explains about **79%** of between-trial variance:

- Tirzepatide (dual GIP/GLP-1 agonist) adds about **7.2 pp** over GLP-1 receptor agonists (95% CI 4.2 to 10.2).
- Cagrilintide–semaglutide adds about **6.0 pp** over GLP-1 receptor agonists (95% CI 2.3 to 9.7).
- **Type 2 diabetes** reduces the effect by about **5.5 pp** (95% CI 3.0 to 8.1).

**External check.** The indirect tirzepatide-vs-semaglutide difference estimated from these placebo-controlled
trials (−5.0 pp, 95% CI −8.0 to −2.1) is consistent with the head-to-head SURMOUNT-5 trial (−6.5 pp,
−8.1 to −4.9), which was not part of the pooled data.

**Robustness.** Leave-one-out estimates range from −11.4 to −10.5 pp; all prespecified sensitivity analyses
fall between −10.5 and −11.8 pp.

## Comparison with published meta-analyses

| Agent | This analysis (all trials) | This analysis (no diabetes) | BMJ 2026 NMA, 1 year | Nature Medicine 2025 NMA |
|---|---|---|---|---|
| Tirzepatide | −16.3 (−22.6 to −10.0) | −18.0 | −14.9 (−16.0 to −13.9) | −16.2 (−21.3 to −11.2) |
| CagriSema | −13.9 | −17.3 | −14.8 (−16.9 to −12.7) | — |
| Semaglutide oral | −12.4 | −12.4 | −10.9 (−12.7 to −9.1) | −11.9 (all semaglutide) |
| Semaglutide SC | −10.4 (−13.7 to −7.1) | −11.7 | −9.8 (−10.6 to −9.1) | −11.9 (all semaglutide) |
| Orforglipron | −8.1 | −9.1 | −9.9 (−12.4 to −7.5) | — |
| Liraglutide | −4.7 (−6.6 to −2.8) | −5.4 | — | −4.5 (−7.9 to −1.0) |

Tirzepatide minus semaglutide: −5.0 pp here (indirect), −6.1 pp in a 2026 network meta-analysis (J Diabetes),
−6.5 pp in the SURMOUNT-5 head-to-head trial.

**Point estimates agree** within about 1.5 points for most agents. **Why they still differ:**

1. **Population mix.** Type 2 diabetes lowers the effect by about 5.5 pp; syntheses differ in how many diabetes trials
   they include. This is the largest driver.
2. **Time point.** BMJ 2026 standardises to one year; this analysis uses each trial's primary end point (52–104 weeks).
3. **Dose.** Highest dose per trial here; network meta-analyses model all doses, which pulls estimates toward zero.
4. **Estimand.** Treatment-policy estimates are used here; efficacy (on-treatment) estimates run about 1.5–2.5 pp larger
   (e.g. SURMOUNT-1 −22.5% vs −20.9%), so syntheses that mix estimands shift upward.
5. **Interval method.** Hartung-Knapp intervals with 2–5 trials per agent are deliberately wide; network
   meta-analyses borrow strength across hundreds of comparisons. This explains most of the difference in CI width.
6. **Search date.** The Nature Medicine search ended January 2025, before the orforglipron and CagriSema phase 3 results.

**This is a comparison, not a ranking.** The analyses answer different questions. On methodological quality (e.g. AMSTAR 2:
protocol registration, systematic search, duplicate extraction, full risk-of-bias assessment), the published network
meta-analyses are stronger than this one.

**What this analysis adds:** heterogeneity treated as the main finding and explained with a meta-regression, an
independent head-to-head check, and an interactive site where readers can drop trials and see every estimate update.
**What it does not replace:** the published network meta-analyses are systematic, cover far more trials and outcomes
(safety, quality of life, cardiovascular events) and grade certainty of evidence.

## Methods

- **Eligibility:** phase 3, double-blind, placebo-controlled RCTs; adults with overweight/obesity with or
  without type 2 diabetes; ≥ 52 weeks; percent body-weight change as the primary outcome. One comparison per
  trial (highest dose vs placebo). Randomized-withdrawal, active-comparator and cardiovascular-outcome trials
  were excluded.
- **Effect size:** the estimated treatment difference (ETD) in percentage points as published, preferring the
  treatment-policy / treatment-regimen estimand. SE = CI width / 3.92. Where no ETD CI was reported, the SE was
  derived from per-arm CIs or from a kg-scale CI; these trials are flagged and tested in a sensitivity analysis.
- **Model:** random effects, τ² by REML (DerSimonian-Laird as a check), 95% CI by Hartung-Knapp-Sidik-Jonkman,
  prediction interval with t(k−2). Subgroups by agent, class and diabetes; meta-regression (REML, Knapp-Hartung);
  leave-one-out; Egger's test.
- **Verification:** estimators were checked against independent implementations (statsmodels for
  DerSimonian-Laird; Fisher scoring for REML). The in-browser engine on the site reproduces the Python results
  to two decimals.

## Limitations

- Targeted search of each agent's phase 3 programme, not a protocol-registered systematic search.
- Single reviewer for data extraction and risk-of-bias judgements; missing-data risk has been assessed for only
  some trials so far.
- Between-drug differences are indirect comparisons across trials with different populations and placebo responses.
- One outcome only: tolerability, discontinuation, cardiometabolic outcomes, weight regain and costs are not analysed.
- All trials were manufacturer-funded.

## Repo layout

```
data/trials.csv            extracted trial data, with the source link for every row
data/risk_of_bias.json     risk-of-bias notes
data/published_meta_analyses.json  published estimates used for comparison, with sources
analysis/meta_analysis.py  the analysis           -> results/results.json
scripts/build_site.py      builds docs/index.html from results + site/template.html
docs/                      the interactive site (GitHub Pages)
```

```bash
pip install -r requirements.txt
python analysis/meta_analysis.py
python scripts/build_site.py
```

## How this was built (AI assistance)

This project was done with Claude (Anthropic) as research and coding assistant. The split of work, stated plainly:

**Cynthia L.**
- Chose the topic and the approach: an evidence synthesis of GLP-1-based weight-loss trials, in the style of a
  meta-analysis, as a health economics and outcomes research (HEOR) portfolio piece.
- Asked for the comparison with published meta-analyses and for an explanation of why results differ, after
  reviewing the first version, which had no such comparison.
- Reviews the results and decides what the project claims.

**Claude (AI assistant)**
- Proposed the eligibility criteria, the one-comparison-per-trial rule and the statistical design (REML random
  effects, Hartung-Knapp intervals, meta-regression, sensitivity analyses, the SURMOUNT-5 external check).
- Located the trial reports and the published meta-analyses, and extracted the effect sizes from abstracts.
- Wrote the analysis code, the interactive site and this README, and made the partial risk-of-bias judgements.

**How the output was checked:** every effect size links to its source and derived values are flagged; the
estimators were cross-checked against independent implementations; the in-browser results reproduce the Python
results; the head-to-head trial and the published meta-analyses serve as external checks.

**Not yet done by a person:** independent double extraction of the trial data, and risk-of-bias review of each
trial's full report. Until then, check numbers against the original papers before relying on them.

This repository summarizes published research for educational purposes and is not medical advice.

## License

MIT
