# Sources and reading coverage

The paper and released implementation support the study design. The local measurements support its numerical claims. Proposal, paper result and executed result are separate evidence states.

## Central sources

1. Pliatsika, Fonseca, Akhynko, Shevchenko and Stoyanovich, **ShaRP: Explaining Rankings and Preferences with Shapley Values**, arXiv 2401.16744v5, revised 28 July 2025; VLDB 18(11), 4131–4143, 2025. [Official arXiv record](https://arxiv.org/abs/2401.16744), [DOI 10.14778/3749646.3749682](https://doi.org/10.14778/3749646.3749682). Full 30-page extracted text, captions, references and appendices read to EOF, lines 1–1809. Paper PDF license is CC BY-NC-ND 4.0; the PDF stays private. No complete visual audit of every figure is claimed.
2. [DataResponsibly/ShaRP](https://github.com/DataResponsibly/ShaRP/tree/6543226b7c4952aab61a15a977964344cabbf929), pinned commit 6543226b7c4952aab61a15a977964344cabbf929, MIT. Complete upstream tree inventoried; selected implementation, examples and tests read to EOF. The exact paths and SHA256 hashes are in `analysis/reading-and-freeze.json`. Other dependency files were acquired for execution but are not claimed full-read. The implementation was not patched.
3. Fonseca, **CSRankings dataset**, Zenodo, published 21 May 2024, [DOI 10.5281/zenodo.11234896](https://zenodo.org/records/11234896), CC BY 4.0. Official 13,815-byte `csrankings_raw.csv`, MD5 `30396f4608afdd6f568e94d584e53308`, 189 departments. The selected example uses four count features and the released geometric scorer. The snapshot covers 2013–2023, not current institutional merit. The licensed small input is retained for reproducibility.
4. Hwang, Lee, Rosenblatt, Whang and Stoyanovich, **Explanation Multiplicity in SHAP: Characterization and Assessment**, [arXiv 2601.12654v3](https://arxiv.org/abs/2601.12654), revised 7 October 2026, NeurIPS 2026 Evaluations and Datasets. Full 39-page extracted text, references and appendices read to EOF, lines 1–2658. Used for interpretation: different backgrounds can change the estimand, small magnitude differences can change a leading feature, pair comparisons share runs, and reference bands are not automatically confidence intervals. Its models, datasets and code were not reproduced. [Official linked code](https://github.com/Aguno/SHAP_Multiplicity) was identified but not full-read or executed.

## Faculty and project fit

The [current NYU Tandon faculty profile](https://engineering.nyu.edu/faculty/julia-stoyanovich) identifies Julia Stoyanovich as Professor of Computer Science and Engineering, Professor of Data Science, Director of the Center for Responsible AI, and Associate Dean for AI Initiatives. The listed public professional address is stoyanovich@nyu.edu. The older personal biography's Associate Professor wording is stale relative to the official profile. A mentoring-guidelines link does not establish an open position or supervision availability. No admissions or recruiting status was inferred.

The imported [SAFENUDGE lead](https://aclanthology.org/2025.emnlp-main.1010/) is legitimate work involving Stoyanovich, but outside this selected ShaRP study. Its full paper was not read. The portfolio's proposal is not evidence that any reproduction was already complete.

## Acquisition and scope record

Paper text was converted through the requested Reader converter, then read with `pdftotext -layout` to preserve two-column structure. The two PDF hashes, page counts, full text ranges, source-file hashes and exclusions are saved in `analysis/reading-and-freeze.json`.

The author-released CSRankings file avoided a bulk ACS acquisition. OpenML 43141 ACSIncome2018 metadata was inspected as a fallback lead; no ACS rows were downloaded. No gated mirror, private source, resume or correspondence is included.

## Licensing and UI sources

- Source snapshots retain the upstream MIT license in `sources/LICENSE`; they are attribution references, not authored project code.
- [IBM Plex](https://github.com/IBM/plex/blob/master/LICENSE.txt): SIL OFL 1.1; local Latin WOFF2 files served without a font CDN.
- Current local UI skill, Clean Slop and Humanizer guidance; standalone Unslop by Damir Sokolovsky, CC BY 4.0, pinned source620163eedb3529d9cd23a3994ed8d287d06f760d.
- [UI Skills](https://www.ui-skills.com/) through `npx --yes ui-skills@0.2.4`, routing plus `ibelick/fixing-accessibility` and `ibelick/fixing-motion-performance`. Their narrow constraints inform native semantics, focus, reduced motion, offscreen pausing and finite compositor animation. No paid assets or external animation runtime was used.
