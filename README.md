# Reference Desk

[Interactive review](https://harsh23kashyap.github.io/sharp-reference-desk/upgraded/)

A reproducible ranking-explanation study and a working reference-population audit, built on ShaRP. The primary sampling experiment was inconclusive: mean attribution error fell from 3.669 to 3.075 rank units at 1,024 requested hybrid rows, but the paired empirical 95% interval included zero. Changing the reference question changed the exact leading feature in 18/48 upper-half and 16/48 lower-half comparisons.

The application shows those exact explanations, 5,760 saved sampled outputs and a downloadable audit record. It uses the authors’ historical 2013–2023 CSRankings snapshot and example scorer. It is not a current institutional ranking, measure of merit, admissions recommendation, causal explanation or fairness certificate.

- [Hosted application](https://harsh23kashyap.github.io/sharp-reference-desk/)
- [Findings](FINDINGS.md): results, limits and next experiment
- [Frozen protocol](PROTOCOL.md): research questions, estimands and evaluation before outcomes
- [Source and reading coverage](SOURCES.md)
- [Claims ledger](analysis/CLAIMS.md)

## What was executed

The study fixes a 189-department ranking universe, selects 48 rank-spaced focal departments before evaluation, enumerates all 16 feature coalitions against each eligible background, and checks the actual released ShaRP individual API against that oracle. Native sampled and shared-background estimates use 20 seeds at three prespecified requested-row budgets. The default-cache diagnostic records actual scorer work separately.

The independent checker imports neither ShaRP nor the study implementation. It recomputes all 144,384 exact rank cells from licensed features, calculates Shapley values through permutation averaging, reconstructs every sampled output from saved draw indices, and checks the summaries and paired empirical intervals. The browser-data checker compares every displayed attribution with those saved results.

## Reproduce

Python 3.11 and a free CPU environment are sufficient. No model training, gated data, API key or paid service is needed.


For the commands below, first use the isolated research checkout described in the [reproduction guide](presentation/REPRODUCING.md). This branch also contains maintained website and publishing changes.

```sh
uv venv --python 3.11 .venv
uv pip install --python .venv/bin/python -r requirements.txt
.venv/bin/python scripts/acquire.py
.venv/bin/pytest -q tests
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python scripts/study.py
.venv/bin/python scripts/check_results.py
.venv/bin/python scripts/report.py
.venv/bin/python scripts/check_web.py
python3 website/build.py
python3 -m http.server 8788 --directory website/dist
```

The original measured artifacts are committed. Running the study regenerates timings and numerical outputs; these should be retained as a new run if compared with the published record. Do not overwrite the original protocol or present a later tuning choice as prespecified.

`data/csrankings_raw.csv` is the small licensed source snapshot. `scripts/acquire.py` verifies its recorded hash and obtains the pinned upstream source under the ignored data directory. Paper PDFs, raw dependency checkouts, local environments, logs and private QA fixtures are excluded.

## Application boundaries

All three reference populations are exact and share the same ranking universe. Sampling controls are enabled only for the all-other-departments reference, where the study measured them. A different cohort changes the explanation's estimand. Repeated-seed ranges describe those 20 observed runs; they are not calibrated confidence bands.

The site preserves the released rank path, including score ties and above-all hybrid behavior. Intermediate waterfall steps are additive attribution accounting, not actual rank interventions. Exporting an audit downloads a local JSON record; the application has no backend or analytics.

## Attribution

ShaRP: Venetia Pliatsika, João Fonseca, Kateryna Akhynko, Ivan Shevchenko and Julia Stoyanovich, VLDB 2025, [paper](https://arxiv.org/abs/2401.16744), [code](https://github.com/DataResponsibly/ShaRP), MIT. The historical data were released by João Fonseca, [DOI 10.5281/zenodo.11234896](https://zenodo.org/records/11234896), CC BY 4.0.

Related interpretation: Hwang and colleagues, including Julia Stoyanovich, [Explanation Multiplicity in SHAP](https://arxiv.org/abs/2601.12654), v3. That paper's experimental results are not reproduced here.

IBM Plex fonts are self-hosted under their SIL Open Font License; the license is in `website/fonts/OFL.txt`. The standalone Unslop design guidance is by Damir Sokolovsky (@heydamir), [heydamir/unslop](https://github.com/heydamir/unslop), CC BY 4.0, source commit 620163eedb3529d9cd23a3994ed8d287d06f760d.  This independent project has no faculty affiliation or endorsement.
