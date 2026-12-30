# When does the better policy switch?

Exploratory protocol, 2026-12-29. Based on [Proposition 5](https://doi.org/10.5281/zenodo.25581338)
and [the original Lean statements](../formal/Integrated.lean). This deterministic
diagnostic uses [Study II operators](../studies/second/operators.py) unchanged.
It adds no labels or observations to the registered samples.

## Matched design

One predecessor (published at 0) and one successor (published at 1) are visible
in the queried scope. There is no later change. Fix the query cutoff at 10.
Independently vary effective date E and release date R over 9, 10, 11.
All comparisons are strict. A notice can announce a future change.
The evaluator uses the full world. The policies receive only the filtered view.

For each pair repeat with and without a released notice in an unrelated
scope whose rule records are always present. This gives 18 rows. Compare
(E=9, R=9, placebo=0) with (9,10,1) to hold visible notice count constant
while changing relevance. Compare (9,10,0) with (11,10,0) for identical
observations and opposite truths. Compare (9,10,0) with (9,9,0) to isolate
disclosure alone. None of these comparisons changes the rule texts or publication order.

## Predictions and reproduced results

0 selects the predecessor, 1 the successor. Gain is latest loss minus chain
loss, with a penalty of 2 per wrong selection. Positive favors the chain.

| Condition | Rows | Truth | Latest | Chain | Gain |
|---|---:|---:|---:|---:|---:|
| E ≥ 10, either release state | 12 | 0 | 1 | 0 | +2 |
| E < 10, R ≥ 10 | 4 | 1 | 1 | 0 | −2 |
| E < 10, R < 10 | 2 | 1 | 1 | 1 | 0 |

The reversal requires changing effectiveness while disclosure is absent.
Restoring the notice for an effective successor produces a tie. Moving
release alone cannot produce the full reversal. The distractor never
changes the selected rule. Cell counts reflect the boundary grid, not
population frequencies. No pooled effect, confidence interval or claim
about actual readers follows from these deliberately repeated fixtures.

## Reproduce from the repository root

Use Python 3.14 or 3.15 and Lean 4.34.1 on PATH. No model calls or network
access are needed. The explicit Lean command is required for verification.
The Python suite skips the cross-check if Lean is absent.

```sh
set -eu
lean -DwarningAsError=true formal/MatchedNotice.lean
out=$(mktemp -d)
for v in 3.14 3.15; do
  python$v -B -m exploratory.proposition5 > "$out/$v.csv"
  PYTHON=python$v sh run.sh check
done
cmp "$out/3.14.csv" "$out/3.15.csv"
sha256sum "$out/3.14.csv"
```

Expected SHA-256 on Linux (UTF-8, LF):
`26eef193180190a32e9aad86abb8705aa490b2960386cba2844d5e1b3d57fbd2`.
The [runner](proposition5.py) emits evaluator dates for audit only.
The [tests](../tests/test_proposition5.py) inspect exact observation equality,
exercise 162 combinations of dates, placebo, cutoff and penalty, and check
both error bits and signed gain against Lean for every CSV row.

[MatchedNotice.lean](../formal/MatchedNotice.lean) proves the binary error
partition for arbitrary natural dates, reversal for positive integer penalties,
and recovery on release. It also shows why any deterministic choice based
solely on the identical missing-notice input must fail in at least one of
two worlds. The other visible fields are fixed by design. This standalone
Std proof specializes the real-valued loss in Integrated.lean. It does not
verify Python, model distractor processing, or recompile the Mathlib packet.

See the [Mathlib bridge](../formal/README.md#proposition-5-bridge) for the real-valued proof and the [local language-model pilot](notice-pilot.md) for the separate empirical test.

## Transfer to a retrieval benchmark

The [visa-rules benchmark](https://doi.org/10.5281/zenodo.25461716) motivates
the pending branch. Supplying evidence of postponement differs from disclosing
an effective change. To test transfer, pair an independently adjudicated
effective change with a pending one, freeze each as-of corpus, and compare
omitted, relevant and token-matched irrelevant passages in counterbalanced
positions. Score rule choice separately from citation and abstention.
Report paired differences by independent change, grouping repeated questions
and model runs. A retrieval miss alone establishes neither archival absence
nor deliberate suppression. This protocol makes no empirical claim about
language models or legal advice.
