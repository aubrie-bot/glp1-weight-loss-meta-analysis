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

I used Claude (Anthropic) as a research and coding assistant for this project, and want to be clear about the
division of work.

- **My work:** the research question and its framing for health economics and outcomes research (HEOR), the
  decision to treat heterogeneity as the main finding rather than a single pooled number, the choice of
  eligibility criteria and comparisons, and the review of the results and their interpretation.
- **AI-assisted:** locating the trial reports, extracting effect sizes from the published abstracts, writing the
  analysis code and the interactive site, and drafting this README.
- **How the output was checked:** every effect size links to its source and derived values are flagged;
  the statistics were cross-checked against independent implementations; the head-to-head trial serves as an
  external check on the indirect comparison. Before relying on any number for clinical or policy use,
  check it against the original paper.

This repository summarizes published research for educational purposes and is not medical advice.

## License

MIT
