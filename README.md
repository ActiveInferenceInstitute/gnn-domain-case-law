# Retrieval and temporal validity in a synthetic case-law archive

[Read the paper](paper/gnn-domain-case-law.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Contribute](docs/HANDOFF.md) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/main)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581338](https://doi.org/10.5281/zenodo.25581338) · [Concept DOI 10.5281/zenodo.25247935](https://doi.org/10.5281/zenodo.25247935) · [Source release v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/tree/v2026.12.23) · [Zenodo record 25581338](https://zenodo.org/records/25581338) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.case-law-retrieval-temporal-validity) · [Exploratory analysis](exploratory/) · [Offline HTML](paper/gnn-domain-case-law.html)

For software citations, use the [GNN release index](https://github.com/ActiveInferenceInstitute/.github/blob/main/standards/gnn-releases.md) and the [core archive](https://doi.org/10.5281/zenodo.25306355). For an exact replay, follow the original engine revisions recorded with each result. The calendar date groups releases and does not override those pins.

## Time-locked retrieval across query families

Does query-family transfer from opened clues improve retrieval under ambiguous fictional vocabularies?

Re-rank eligible opinions using clues released by previous opens under the same reading budget. The score measures net fictional citation credits per query. Higher raw scores are better.

[Design](studies/primary/discussion.md) · [GNN model](studies/primary/model.gnn.md) · [Sequential operators](studies/primary/sequential.py) · [Frozen operators](studies/primary/operators.py) · [Settings](settings/primary.json) · [Earlier results](evidence/primary.json) · [Validation results](evidence/validation-primary.json)

For new policy work, run the [sequential trace](examples/README.md) with `python3.15 examples/trace.py primary`. It exposes a dated catalogue, then releases a clue after each paid open. Each arm has its own input digest.

The frozen replay includes every eligible opinion’s clue in the initial observation, even when the opinion stays unread. The original policies restrict which fields they use, but the shared input digest covers the whole packet. Keep the original commands for reproducing the archived results.

## Historical validity under supersession

Can a time-aware supersession graph recover the operative fictional rule more reliably than recency?

Follow only released and effective successor edges in the query's fictional scope. The score measures retrieval error with invalid-authority penalty. Lower raw scores are better.

[Design](studies/second/discussion.md) · [GNN model](studies/second/model.gnn.md) · [Operators](studies/second/operators.py) · [Settings](settings/second.json) · [Earlier results](evidence/second.json) · [Validation results](evidence/validation-second.json)

[Proposition 5 matched experiment](exploratory/proposition5.md) compares the policies when a successor is pending, effective but undisclosed, or effective and disclosed. It uses separate synthetic fixtures.


[Local language-model pilot](exploratory/notice-pilot.md) compares relevant notices with date-matched distractors and missing evidence under counterbalanced answer labels.
See also the [option-free replication](exploratory/open_notice/README.md) for three local models, missing evidence and abstention.

Both studies use paired synthetic worlds. Keep their units separate. The evaluator can use hidden states when scoring choices. A tied score can arise even when the actions differ.

[Research context](studies/synthesis.md) · [Formal assumptions](formal/README.md) · [Shared methods](https://github.com/ActiveInferenceInstitute/gnn-research) · [Independent checks](https://github.com/ActiveInferenceInstitute/gnn-benchmarks)

## Run the offline checks

Use Python 3.14 or 3.15, Git and a POSIX shell. Run the commands from the repository root. Only execute trusted local study components.

```sh
export PYTHON=python3.15
sh run.sh quick
sh run.sh check
PYTHON=python3.14 sh run.sh check
```

## Compare the same sample across engines

Choose `primary` or `second` and specify the sample explicitly. The `historical` ledgers contain the original study runs. The `validation` ledgers use a fresh label draw over the shared study model implementation and evaluator. The `registered` sample belongs to the subsequent public protocol. Run its full verification after the corresponding draw and evidence have been committed; `sh run.sh round ancestry --all` additionally requires a full-history checkout.

```sh
PYTHON=python3.15 sh run.sh round verify --all
sh run.sh inference primary --sample registered --backend reference
sh run.sh inference second --sample validation --backend reference
sh run.sh inference primary --sample historical --backend reference
```

For the optional native checks, keep the same study and sample. Use a configured CPU JAX environment with 64-bit precision. RxInfer requires Julia and its pinned project dependencies. Install them before an offline run.

```sh
PYTHON=/path/to/jax/bin/python sh run.sh inference primary --sample registered --backend jax
PYTHON=python3.15 sh run.sh inference primary --sample registered --backend rxinfer
```

Compare only estimates that share the same labels, observation rules and prior. The two settings within a sample reuse worlds. Compute the change within each matched world before estimating its uncertainty. These simulations require separate empirical validation.

## Replay the earlier studies

```sh
sh run.sh study plan second
sh run.sh study verify primary
sh run.sh validate --all --quick
sh run.sh full
python3.15 examples/trace.py second
```

The earlier paired studies each use 64 development worlds and 128 worlds in each of two evaluation settings. The [validation summary](evidence/validation-summary.json) covers 512 fresh labels per study under each setting. Preserve the old ledgers when comparing new implementations.

## Earlier controls and reproduction notes

[Study protocol](docs/generative.md) · [Shared methodology](vendor/gnn_research/METHODS.md) · [Claims](docs/claims.md) · [Build the paper](docs/manuscript/README.md) · [License](LICENSE)

The original controls retain their historical model names and file identifiers. The new study protocols use separate records. The [developer guide](docs/README.md) covers the original fixtures.

**Which precedent is worth reading next?**

Replay fictional citation retrieval from the opinions and links available at a historical cutoff. The starter fixture has twelve opinions across two courts and three topics, with a three-read budget. The expanded fixture allows ten reads over a sixteen-opinion corpus.

[Implementation brief](docs/HANDOFF.md) · [Historical GNN model](models/time-locked-precedent.gnn.md) · [Methods](docs/methods.md) · [Manuscript](docs/manuscript/00_abstract.md) · [Evidence](evidence/pilot.json)

### Replay the historical experiment

Use Python 3.14 or newer and the standard library.

```sh
sh run.sh
python3 experiment.py --config fixtures/small.json --seed 17 --output output/run-17.json
python3 tests/independent_score.py output/run-17.json output/run-17.evaluator.json
python3 experiment.py --config fixtures/expanded.json --seed 17 --output output/expanded-17.json
python3 scripts/paper_data.py
```

The public JSON records each pre-action view, read or follow decision, unit cost and terminal reason. The sibling evaluator JSON contains held-out references and scores. On the four starter queries with eligible references, lexical and sequential policies each achieved 91.7% mean recall at three reads. These are fictional retrieval results. Citation supplies evidence that a reference occurred. Its legal value and whether a court endorsed it require separate evidence.

### Replay the synthetic control

```sh
python3 reference.py
```

The [v1 control](models/reference.gnn.md) is a two-step passive filter over a cited precedent versus another opinion. It checks the GNN digest against the stored parser record and emits a `gnn-research/reference-v1` JSON object. The [expected output](tests/expected.json) records the two posterior updates and sequence probability.

[Developer guide](docs/README.md) · [Agent instructions](AGENTS.md) · [Citation](CITATION.cff) · [License](LICENSE)

### Follow-up analysis

How does retrieval coverage change with the read budget on the same frozen queries?

At one read, starter rare-reference recall was 75.0% for lexical ranking and 37.5% for sequential ranking. Both reached full recall at four reads. The fixed queries and citation labels come from authored fictional corpora.

Regenerate just this [analysis](evidence/robustness.json) with `sh run.sh robustness`. The [calculation](scripts/robustness.py) and [tests](tests/test_robustness.py) accompany the results. Run `sh run.sh evidence` for both the original pilot and the follow-up. Use `git diff --exit-code -- evidence` to check the regenerated records.

Reproduce the model comparison with `sh run.sh model`. Use `sh run.sh robustness` for sensitivity analysis. The [extension](evidence/extension.json), [integration checks](evidence/integration.json) and [assumption checks](evidence/domain-check.json) record different parts of the audit. Read the [public baseline and citation notes](docs/release.md) before interpreting them.
