# Reproduction and interpretation

This chapter states how to rebuild every measurement and rendering claim in the paper, where each evidence file comes from, and which parts of the argument are formal statements, simulation results or empirical questions left open. The release remains a preprint: the computational checks and independent evaluator replays do not constitute peer review or external replication.

## Held-out archive comparison

The preassigned contrast in [@fig:panel7] subtracts the mean for `historical_bm25` from the mean for `adaptive_purchase` within matched held-out worlds. The endpoints measure net retrieval credits per query on 128 paired synthetic worlds under a seven-credit budget; higher values are preferred. The ordered ledgers retain ties and the scores of all alternative policies. Apparent differences across the opening figures and this comparison may reflect different environments or different outcome definitions, so units, denominators and directions should be read with each figure and table.

![Held-out net retrieval credits per query across 128 paired worlds for historical BM25 (2.03), fixed purchase (5.03) and adaptive purchase (5.63), with ±1.96 SE intervals (left). Paired differences with ±1.96 paired SE intervals (right): adaptive − BM25 +3.6 (SE 0.535), fixed − BM25 +3 (SE 0.565) and adaptive − fixed +0.602 (SE 0.373). The paired comparison is adaptive minus historical BM25 within matched worlds; higher credits are preferred.](figures/panel-7.png){#fig:panel7 width=94% fig-alt="Two-panel held-out evidence chart across 128 paired worlds. Left: mean net retrieval credits per query with ±1.96 SE intervals: historical BM25 2.03 plus or minus 0.79, fixed purchase 5.03 plus or minus 0.86, adaptive purchase 5.63 plus or minus 0.88. Right: paired differences with ±1.96 paired SE intervals: adaptive minus BM25 +3.6 (SE 0.535), fixed minus BM25 +3 (SE 0.565), adaptive minus fixed +0.602 (SE 0.373). Higher values are preferred; all arms share the same 7-credit budget and 14-opinion held-out archive."}

## Quick verification and test matrix

Use Python 3.14 or 3.15 from the repository root with Git and a POSIX shell. The standard-library checks run offline and require no third-party packages:

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

`sh run.sh quick` runs receipt integrity and two world replays; `sh run.sh check` runs the full unit-test discovery, the synthetic reference control and the claim-binding tests. Run both interpreters before treating a source revision as accepted. Generated evidence is checked with `sh run.sh evidence` and a clean-tree guard: running an existing evidence script must leave every tracked file under `evidence/` unchanged (`git diff --exit-code -- evidence`). Do not overwrite evidence to make a manuscript statement fit; if a number changes, regenerate it through the owning script and revise the claim in `docs/claims.md`.

## Evidence and proof map

The mapping from claims to artefacts is explicit in [@tbl:evidence-map]. Each row names the evidence file, the executable that regenerates it and the tests or readers that consume it. The paired contrasts and their denominators are stored in `evidence/generative.json`; join the two trial files `evidence/trials.jsonl` and `evidence/evaluator.jsonl` on phase and seed. Each scenario defines a controlled population, and the results cannot estimate variability across choices of simulator.

| Evidence path | Generator and tests | Role in the paper |
|:---|:---|:---|
| `evidence/pilot.json` | `scripts/paper_data.py`; `tests/test_domain.py`, `tests/test_robustness.py` | Starter and expanded fixed-budget replays; frontmatter plates 1–4 |
| `evidence/robustness.json` | `scripts/robustness.py`; `tests/test_robustness.py` | Read-budget sweep 0–10 and rare-reference coverage; `fig:panel5` |
| `evidence/model-study.json` | `scripts/model_study.py`; `tests/test_model_study.py` | Uniform-sampling baseline and worst-case term-deletion sensitivity |
| `evidence/extension.json` | `scripts/extension.py`; `tests/test_extension.py` | BM25 baseline and look-ahead in-degree arms; `fig:panel6` |
| `evidence/domain-check.json` | `scripts/domain_check.py`; `tests/test_domain_check.py` | Same-day text statistics leakage with fixed candidates |
| `evidence/generative.json`, `evidence/trials.jsonl`, `evidence/evaluator.jsonl` | `scripts/generative.py`; `tests/test_generative.py` | Earlier archive-control paired contrasts and microcase |
| `evidence/primary.json`, `evidence/second.json` | `sh run.sh study verify primary` / `second`; `scripts/register.py`, `scripts/illustrate.py` | Original paired-study ledgers; [@tbl:original-retrieval], [@tbl:original-validity] and [@fig:paired] |
| `evidence/validation-primary.json`, `evidence/validation-second.json`, `evidence/validation-summary.json` | `sh run.sh validate --all`; `studies/primary/`, `studies/second/` | Fresh label draw using the same study model implementation and evaluator (`studies/{key}/validation.py`) as the public protocol |
| `evidence/public-summary.json` | derived from `evidence/public-primary.json` and `evidence/public-second.json`; `sh run.sh round verify --all` replays the public paired ledgers and checks their evidence files, and `scripts/register.py` refreshes `data/measurements.json` | Preregistered public protocol, restoration diagnostics and paired inference |
| `evidence/inference.json` | `tests/test_paired_inference.py`; JAX and RxInfer records | Posterior predictive summaries and seed-level shifts |
| `evidence/report-market.json`, `evidence/acquisition.json` | `scripts/report_market.py`, `scripts/acquisition.py`; `tests/test_report_market.py`, `tests/test_acquisition.py` | Priced reports and optional sensing control in nats |
| `evidence/integration.json` | `scripts/integration.py`; `tests/test_integration.py` | GNN reader/ontology bridge and declared roles |
| `exploratory/primary.json`, `exploratory/second.json`, `exploratory/margins.json` | `exploratory/sensitivity.py`; `exploratory/test_sensitivity.py` | Post hoc two-parameter grids and omission margins; `fig:sensitivity-forest` |
| `formal/Domain.lean`, `formal/Paired.lean`, `formal/PairedRisk.lean`, `formal/PaidRead.lean`, `formal/ReportMarket.lean`, `formal/Integrated.lean`, `formal/Validation.lean` | Separate pinned Lean 4 environment; obligation indexes `formal/obligations.json`, `formal/integrated-obligations.json` | Conditional identities, decision boundaries and threshold statements |
| `docs/claims.md`, `paper/receipt.json` | `scripts/offline.py` and the shared renderer | Claim ledger and offline-edition provenance receipt |

: Evidence, generator and validation map for the manuscript. Every quantitative statement in the paper traces to one of these files or to the associated test output. {#tbl:evidence-map}

## Replaying the paired studies

The GNN graph binds parameters and routes observations; Python operators implement the dynamics. For potential future readings the policy enforces timed access, and a valid graph alone cannot establish that timing is correct. Run `sh run.sh full` to replay the controls and both studies. The identities in `formal/Paired.lean` have a separate Lean check; implementation fidelity and empirical validity require additional evidence.

The versioned GNN reader [@gnnsoftware], ontology export [@ontologyvfive] and finite-law routines [@fepsoftware] are authenticated locally. The round-trip check binds the numerical settings and declared roles in `models/v2.gnn.md` to the experiment. A valid graph can still omit a causal dependency. The linked study model records (`studies/primary/binding.json`, `studies/second/binding.json` and their `model.record.json` files) instead name historical GNN reader commit `65363ceda82a1ee5e048e307bef96078de625829` (version 2026.12.12); that reader is not covered by the current `574a43ed25670d52e1e6c0a8418ab25cb2f47041` pin or local parser hashes and remains an unpinned provenance record. The Lean module `formal/Domain.lean` states the assumptions of the mathematical results; its proofs cover the stated identities and implications. Simulation accuracy, implementation fidelity and correspondence with observations require separate checks. A local rendering environment and the separate proof environment are required only for those additional checks.

The separate comparison of experiments [@blackwell1953] prices a degraded report for logarithmic prediction in nats. Policy rankings under other losses require their own evaluation; the companion guide gives the derivations and separate proofs, and the implementation of each control remains in this repository.

## Posterior replay and inference

The paired inference record (`evidence/inference.json`) preserves arm order, phase counts, predictive probabilities and seed-level shift summaries. The shared implementation uses the Python standard library. The distribution includes separately audited JAX and RxInfer runs, together with their software versions and numerical tolerances. Run `sh run.sh inference primary --sample historical` and repeat with `second`; compare only estimates that share labels, observation rules and prior. The two settings within a sample reuse worlds, so compute the change within each matched world before estimating uncertainty.

## Reproducing the independent comparison

Run the two independent experiments with `sh run.sh validate --all`. With the corresponding JAX or RxInfer environment installed, use `sh run.sh study primary --backend jax` for a batched policy replay or `sh run.sh inference second --sample validation --backend rxinfer` for a fresh factor-graph fit. The study folders contain the protocol and random draw. The two validation ledgers and development diagnostics are stored separately. Mathematical obligations and their assumptions are indexed in `formal/obligations.json`; the additional Lean checks address open budget and rule cutoff. The ontology bridge resolves the hidden state, observation and action roles, while `Outcome` denotes the evaluator output in the executable study graph and the ontology bridge leaves that role undeclared.

## Public protocol and evidence

Access the [public repository](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law). The paper uses simulated observations. The original controls, independent validation and prospective replication have different draw records and must be analysed separately. Results include ties and adverse comparisons. The DOI on the cover identifies this preprint; the public repository retains a dated copy of the original reservation. The frozen v2 primary observation returns clue values for unopened catalogue opinions in its recorded observation and input digest; the current policies read only the selected opinion's clue, so the released numbers are unchanged, but correcting this boundary changes the recorded inputs and therefore requires a new dated protocol rather than an in-place edit to the v2 evidence ([handoff policy](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/blob/main/docs/HANDOFF.md)).

The [registration commit](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/e013ac63b98aeb8aa76fc8a6d3d2bbcd95bf9acd) fixes both protocols. From a full-history checkout, run `sh run.sh round ancestry --all` to check that each registered draw commit is an ancestor of `HEAD` and that the registered sources match, and `sh run.sh round verify --all` to replay and verify the public paired ledgers. `evidence/public-summary.json` summarizes those ledgers, and `python3.15 scripts/register.py` refreshes `data/measurements.json`. Select `--sample registered` for posterior inference. A separate JAX replay checks actions against the reference policy; RxInfer fits the decisive and conditional rates for each setting, and a conditional rate with no decisive outcomes retains its prior.

The public draw records and their evidence ledgers were both introduced in commit `57ec3d12321119aec9d6536efc6b0fb57dae3e32`, after protocol commit `e013ac63b98aeb8aa76fc8a6d3d2bbcd95bf9acd`. Git history alone therefore does not prove that the draw preceded the public result ledger, and the frozen public records must not be rewritten; a future dated registration needs a separate draw-only commit that is an ancestor of the evidence commit. `tests/test_public_round.py` checks the committed public and validation summaries against their ledgers.

## Sensitivity analysis and source access

Use [the versioned source](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/v2026.12.23) to reproduce the results. The `exploratory` directory records the additional post hoc analysis and its labels; the source build regenerates the figures with the pinned renderer environment via `python scripts/illustrate.py` from the renderer virtual environment. The [formal checks](https://github.com/ActiveInferenceInstitute/gnn-research/tree/v2026.12.23.1/formal/recovery-check) separate calculations on recorded scores from conditional statements proved in Lean. The earlier experiments retain their own labels, protocols and numerical checks.

## Authorship and AI assistance

Daniel Ari Friedman is the named author. Codex and Sol assisted with code, numerical analysis, formalization, literature review, figures and writing. This is a preprint. The computational checks do not constitute independent peer review.
