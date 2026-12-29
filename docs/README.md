# Developer guide

[Project entry](../README.md) · [Working agreement](../AGENTS.md) · [Implementation brief](HANDOFF.md) · [Methods](methods.md) · [Python API](api/index.md)

Run the offline checks from the root with `PYTHON=python3.15 sh run.sh check` and `PYTHON=python3.14 sh run.sh check`. Git and a POSIX shell are required. The reference path works from this checkout alone. See [the paper](../paper/gnn-domain-case-law.pdf) and [the build guide](manuscript/README.md) for the separate rendering prerequisites. The [study descriptions](../studies/synthesis.md) explain the paired comparisons. Use `--sample` to select the dataset independently of the backend. The original control and its fixtures are documented below.

| Path | Responsibility |
|:---|:---|
| `reference.py` | Run the original two-observation filter against its separate regression fixture. |
| `fixtures/small.json` | Configure five historical queries with three reads per policy. |
| `fixtures/expanded.json` | Add a ten-read query over a larger corpus. |
| `src/gnn_precedent/snapshot.py` | Validate corpus data, redact query citations, freeze eligible text and links. |
| `src/gnn_precedent/ranking.py` | Define the public policy interface, ranks and decisions. |
| `src/gnn_precedent/domain.py` | Bind the domain model and replay the discrete event sequence. |
| `src/gnn_precedent/evaluate.py` | Store reference labels and score each policy after stop. |
| `tests/independent_score.py` | Independently calculate scores from the saved public/evaluator pair. |
| `scripts/paper_data.py` | Execute both pilot configurations and regenerate the committed evidence. |

The replay CLI writes compact canonical JSON. Repeat comparisons omit the public `execution` field, which records the local Git revision and dirty state. The evaluator trace is identical on a deterministic replay and refers to the remaining public bytes by SHA-256. It includes the hashed frozen snapshot so the independent scorer can reconstruct each read, check the ordered history and require a final stop. Regenerate older trace pairs if their evaluator files lack a frozen snapshot.

The historical GNN source is `models/time-locked-precedent.gnn.md`. Its domain binding compares the source digest and checked runtime parameters at startup. Model or ranking parameter changes require updating both the source and the binding, and regenerating the pilot through its script. The v1 source binding remains under `.github/GNN.md`.

## Reproduction and publication

[Study methods](methods.md) · [Paper and build instructions](manuscript/README.md) · [Release checklist](release.md) · [Pilot data](../evidence/pilot.json) · [Change log](../CHANGELOG.md)
