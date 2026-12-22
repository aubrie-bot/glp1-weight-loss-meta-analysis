# GLP-1-based Therapies for Weight Loss: a Meta-analysis of Phase 3 Trials

**Live site:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/
**Cost-effectiveness model:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/cost-effectiveness.html ([details below](#cost-effectiveness-model))
**Patient out-of-pocket cost:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/patient-cost.html ([details below](#patient-out-of-pocket-cost))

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

## Cost-effectiveness model

**Page:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/cost-effectiveness.html

What does each drug cost per quality-adjusted life year (QALY) gained, compared with lifestyle support alone, at public
US prices? The model takes the weight loss from this meta-analysis (trials without diabetes) and follows a cohort
like the SURMOUNT-1 and STEP 1 populations (age 45, BMI 38, no diabetes) over a lifetime.

```
extra weight loss (meta-analysis) -> BMI -> quality of life      (-0.006 utility per BMI unit, ICER 2025)
                                         -> type 2 diabetes risk (16% lower per kg lost, DPP)
                                         -> mortality            (HR 1.29 per 5 BMI units, Global BMI Mortality Collaboration)
                                         -> medical costs        ($253 per BMI unit above 30, Ward 2021)
```

Yearly cycles, US health-care payer perspective, 3% discounting, half-cycle correction. Year-1 dropouts are inside
the trial estimate; from year 2, 15% stop each year, stop paying, and regain the weight (two-thirds within a year,
as in the STEP 1 extension).

### Base case (estimated net prices)

| | Annual price | Net extra cost | QALYs gained | Cost per QALY | Price for $100k/QALY | T2D avoided per 1,000 at 10 y |
|---|---|---|---|---|---|---|
| Tirzepatide | $7,973 | $36,141 | 0.531 | **$68,089** | $11,010 | 185 |
| Semaglutide 2.4 mg | $6,830 | $33,114 | 0.366 | **$90,389** | $7,462 | 151 |
| Orforglipron | $3,638* | $16,748 | 0.292 | **$57,305** | $5,880 | 130 |

\*No published net price; the self-pay price ($299 per 30 tablets, December 2026) stands in for it here.

On the efficiency frontier (all options compared together), orforglipron comes first ($57,305 per QALY vs
lifestyle), then tirzepatide ($81,303 per QALY vs orforglipron); semaglutide is extendedly dominated. This rests on the meta-analysis's indirect drug-vs-drug comparison
and on comparing a self-pay price with net prices.

**Price drives the answer.** Cost per QALY by price scenario:

| | Net (ICER/SSR Health) | List 2026 | Announced list 2027 | Manufacturer self-pay |
|---|---|---|---|---|
| Tirzepatide | $68,089 | $132,667 | $132,667 | $45,642 |
| Semaglutide 2.4 mg | $90,389 | $253,186 | $119,962 | $55,525 |
| Orforglipron | $57,305 (self-pay price) | $138,407 | $138,407 | $57,305 |

### Sensitivity analyses

- **One-way (tornado):** the biggest levers are counting the full cost of diabetes on top of the BMI cost
  (tirzepatide becomes roughly cost-neutral, but this double counts and is shown only as an upper bound),
  time horizon (10 years: $113,816), how much of the observational BMI-mortality link weight loss really removes
  (none: $98,750), baseline BMI, and the pooled weight-loss estimate.
- **Probabilistic (2,000 draws):** probability of being cost-effective against lifestyle at $100,000/QALY:
  tirzepatide 96%, orforglipron 98%, semaglutide 59%. At $150,000/QALY all are at or above 99%.

### Validation

ICER's December 2025 model, at the same net prices, gives $57,779/QALY for tirzepatide and $66,355 for semaglutide.
This model is higher, as expected, because it leaves out cardiovascular, kidney and liver benefits (ICER uses the
SELECT trial's 20% cardiovascular reduction for semaglutide, which is why the gap is larger for semaglutide). The two
models agree on the ranking, and this model's $100k/QALY prices sit near the low end of ICER's health-benefit price
benchmarks ($11,700–$16,100 tirzepatide; $9,100–$12,500 semaglutide).

### Every assumption, in one place

All inputs, with value, sensitivity bounds, distribution, source link and whether each one is published, derived,
from this meta-analysis or an assumption, are in [`data/cea_parameters.json`](data/cea_parameters.json) and in the
table on the page, where each can be edited. The ones that are **assumptions** (no single source):

| Assumption | Base | Range tested |
|---|---|---|
| Year-1 average effect as a share of the plateau | 0.60 | 0.45–0.80 |
| Annual discontinuation from year 2 | 15% | 5–40% |
| Effect left in year 2 after stopping | 0.17 | 0–0.33 |
| Utility lost with type 2 diabetes | 0.04 | 0.02–0.07 |
| Survival benefit realised from weight loss | 100% of the observational gradient | 0–100% |
| Extra T2D cost beyond the BMI cost | $0 (avoids double counting) | $0–$12,022 |
| Monitoring and visits on treatment | $250/year | $0–$600 |
| Reference BMI for age norms and life table | 29.5 | — |
| Time horizon | lifetime (to age 100) | 10 years |

**What the model leaves out:** cardiovascular, kidney, liver, sleep-apnoea and joint disease as separate states;
side-effect costs; inflation adjustment of costs (2019–2026 dollars as published); productivity. It is a transparent
portfolio model, not a reimbursement submission.

**Checks:** hand-calculable tests in `tests/test_cea.py`; the browser engine (`site/cea_engine.js`) reproduces
every base-case and tornado number from the Python model (`scripts/check_cea_js.py`, largest relative difference
about 1e-13).

## Patient out-of-pocket cost

**Page:** https://aubrie-bot.github.io/glp1-weight-loss-meta-analysis/patient-cost.html

What does a US patient paying cash spend, and what do they get for it? Prices checked 21-22 December 2026.
Base case: refills on time, temporary offers excluded, $250 a year for clinician visits.

| | Year 1 | Share of median household income ($87,460) | Paid per percentage point of weight lost (95% CI of the trial effect) |
|---|---|---|---|
| Zepbound 15 mg | $5,952 | 6.8% | $467 (431-510) |
| Wegovy pen 2.4 mg | $4,787 | 5.5% | $505 (467-544) |
| Wegovy pill 25 mg | $3,628 | 4.1% | $397 (325-503) |
| Foundayo 17.2 mg | $3,628 | 4.1% | $563 (504-637) |

The effect comes from one pivotal trial per drug (SURMOUNT-1, STEP 1, OASIS 4, ATTAIN-1), so these are indirect comparisons.

**Compounded tirzepatide** is costed but gets no cost-per-outcome figure: it is not FDA-approved and no trial shows what
these products achieve. A community list of 64 telehealth plans gives $1,096-$2,596 for the first year (median $1,829).
Of the 64 plans, 15 match a provider site or price tracker, 11 are partly consistent, 1 differs and 37 could not be confirmed.
Each plan's check result is in [`data/oop_parameters.json`](data/oop_parameters.json).

**Checks:** hand-calculable tests in `tests/test_oop.py`; `scripts/check_oop_js.py` confirms the browser matches Python.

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
- One outcome only in the meta-analysis: tolerability, discontinuation and cardiometabolic outcomes are not pooled.
  Costs are handled by the separate, simpler cost-effectiveness model above.
- All trials were manufacturer-funded.

## Repo layout

```
data/trials.csv            extracted trial data, with the source link for every row
data/risk_of_bias.json     risk-of-bias notes
data/published_meta_analyses.json  published estimates used for comparison, with sources
data/cea_parameters.json   every cost-effectiveness input, with source and sensitivity range
data/us_life_table_2022.csv  US life table (NVSR vol. 74 no. 2), background mortality
analysis/meta_analysis.py  the analysis           -> results/results.json
analysis/cea_model.py      cost-effectiveness     -> results/cea_results.json
site/cea_engine.js         the same model in JavaScript, used by the page
data/oop_parameters.json   cash prices, their check status and the patient-cost assumptions
analysis/oop_model.py      patient out-of-pocket cost -> results/oop_results.json
site/oop_engine.js         the same model in JavaScript
scripts/check_oop_js.py    checks it against Python (needs Node.js)
tests/test_oop.py          hand-calculable checks of the patient-cost model
scripts/build_site.py      builds the three pages in docs/
site/tabs.js, tabs.css     topic tabs and phone layout, shared by the three pages
scripts/check_cea_js.py    checks the JavaScript model against Python (needs Node.js)
tests/test_cea.py          hand-calculable checks of the cost-effectiveness model
docs/                      the interactive site (GitHub Pages)
```

```bash
pip install -r requirements.txt
python analysis/meta_analysis.py
python analysis/cea_model.py
python tests/test_cea.py
python scripts/check_cea_js.py
python analysis/oop_model.py
python tests/test_oop.py
python scripts/check_oop_js.py
python scripts/build_site.py
```

## How this was built (AI assistance)

This project was done with Claude (Anthropic) as research and coding assistant. The split of work, stated plainly:

**Cynthia L.**
- Chose the topic and the approach: an evidence synthesis of GLP-1-based weight-loss trials, in the style of a
  meta-analysis, as a health economics and outcomes research (HEOR) portfolio piece.
- Asked for the comparison with published meta-analyses and for an explanation of why results differ, after
  reviewing the first version, which had no such comparison.
- Asked for a cost-effectiveness extension built on the meta-analysis, using public prices and efficacy, with a
  simple ICER, sensitivity analyses and every assumption listed openly.
- Asked for a patient out-of-pocket analysis, supplied the community price list it starts from, and asked for its
  figures to be checked.
- Reviews the results and decides what the project claims.

**Claude (AI assistant)**
- Proposed the eligibility criteria, the one-comparison-per-trial rule and the statistical design (REML random
  effects, Hartung-Knapp intervals, meta-regression, sensitivity analyses, the SURMOUNT-5 external check).
- Located the trial reports and the published meta-analyses, and extracted the effect sizes from abstracts.
- Wrote the analysis code, the interactive site and this README, and made the partial risk-of-bias judgements.
- For the cost-effectiveness model: chose the model structure, found the prices and other inputs, set the values
  marked "assumption", wrote the model in Python and JavaScript, and wrote the tests and the page.
- For the patient-cost page: checked the prices, chose the method and assumptions, and wrote the model, tests and page.

**How the output was checked:** every effect size links to its source and derived values are flagged; the
estimators were cross-checked against independent implementations; the in-browser results reproduce the Python
results; the head-to-head trial and the published meta-analyses serve as external checks.

**Not yet done by a person:** independent double extraction of the trial data, risk-of-bias review of each
trial's full report, and a review of the cost-effectiveness inputs, especially those marked "assumption", and a
re-check of the cash prices, which were read by the AI assistant. Until then, check numbers against the original papers before relying on them.

This repository summarizes published research for educational purposes and is not medical advice.

## License

MIT
