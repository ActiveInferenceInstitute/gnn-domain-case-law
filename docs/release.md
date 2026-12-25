# Reproducing Retrieval and temporal validity in a synthetic case-law archive

The first public commit is a reviewed source snapshot. The preceding development history remains offline. Its historical ledgers and model files are preserved for comparison. The reference to a historical registration commit is a provenance claim that requires the original archive to verify. Subsequent public registrations can be checked directly against Git history.

## Provenance limits

The public draw records and their evidence ledgers were both introduced in commit `57ec3d1`, after protocol commit `e013ac63b98aeb8aa76fc8a6d3d2bbcd95bf9acd`. Git history alone therefore does not prove that the draw preceded the public result ledger, and the frozen public records must not be rewritten. A future dated registration needs a separate draw-only commit that is an ancestor of the evidence commit.

Run `PYTHON=python3.15 sh run.sh check` from the repository root. [Manuscript build instructions](manuscript/README.md) describe the additional rendering dependencies. The preprint is identified by [DOI 10.5281/zenodo.25581338](https://doi.org/10.5281/zenodo.25581338). The 2026.12.23 source release is [v2026.12.23](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/releases/tag/v2026.12.23) and the archived source is [Zenodo record 25581338](https://zenodo.org/records/25581338); the concept DOI is [10.5281/zenodo.25247935](https://doi.org/10.5281/zenodo.25247935). For the current title and contact see [the manuscript configuration](manuscript/config.yaml).

All results concern controlled simulations. State the study, parameter setting, direction of improvement, observation timing and sample with every estimate.

The alphaXiv AI Track discussion page is https://www.alphaxiv.org/abs/2612.case-law-retrieval-temporal-validity.
