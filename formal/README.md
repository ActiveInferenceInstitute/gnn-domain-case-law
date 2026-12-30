# Scope of the Lean check

Can same-day text change historical BM25 via document frequencies with fixed candidates and lengths?

The paper-specific module `Domain.lean` uses `FepSketches.finite_probability`. The checked declarations are `score_order`, `statistics_can_reverse_order`, `same_day_and_future_hidden`, `fixed_view_same_ranking`.

The empirical scope of the executable check is narrower than a claim about real-world performance. Text injections are synthetic single-term repetitions. Perturbations reuse the same fictional queries and do not estimate real leakage prevalence or legal relevance.

## Reproduction

Run `python3 scripts/domain_check.py` from the repository root and compare `evidence/domain-check.json` to the committed version. Run `python3 -m unittest discover -s tests -p test_domain_check.py` for independent boundary cases.

For the earlier Lean 4.36 audit, use the original versioned release and its pinned dependencies. The new decision checks below require the separate Lean 4.37 packet.

## Terminal reports

`PaidRead.lean` proves the last-reading rule under Bayes logarithmic loss and the inclusion result for fixed plans. `ReportMarket.lean` prices a postprocessed report and a decoder supported on all possible truths. Its strict purchase condition compares with both the fine experiment and the option to skip. A zero threshold requires recoverability on prior support and calibration on occupied signals.

In `scripts/report_market.py` the fixed quarter-swap channel preserves any third label. Exact integer weights witness garbling. A rational separating payoff rules out reverse simulation for the tested pairs. The binary error comparison uses a different loss and is checked independently by summing the smaller joint mass in each report column. The log scores use floating point with a direct cross-entropy check. The Lean theorems do not certify those computations or the domain simulator.

## Integrated decision checks

[Two new arguments](Integrated.lean) accompany the paired experiments. The [source record](integrated-obligations.json) binds each claim to the model, parameters, intervention, evaluator and policy code.

- Within the remaining read budget, additional eligible reads raise utility exactly when the reward for newly discovered relevant records exceeds the number of added reads. At equality, recall can improve while utility stays fixed.
- For one visible successor of the active rule with no later change, the latest publication incurs the wrong-rule penalty whenever its effective date is at or beyond the cutoff. An effective but withheld notice can instead make the disclosed chain select the obsolete rule.

For a standalone numerical check, run the [boundary cases](https://github.com/ActiveInferenceInstitute/gnn-research/tree/main/formal/decision-check) from a matching research checkout. With the two repositories side by side, run this from the domain directory.

~~~sh
python3.15 -I -B ../gnn-research/formal/decision-check/controls.py .
~~~

Follow the packet instructions to compile the decision bridge and all domain modules. The statements are conditional reductions. The numerical cases test particular boundaries of the executable models.

## Proposition 5 bridge

[MatchedBridge.lean](MatchedBridge.lean) imports the original Integrated module
and [MatchedNotice.lean](MatchedNotice.lean). It identifies both error bits
with the decisions in Integrated.Archive, recovers both costs for arbitrary
real penalties, uses second_latest and second_withheld for the strict reversal,
and proves joint zero loss on timely disclosure. Only the reversal requires
a strictly positive penalty. This does not verify the model pilot.

With elan installed, use gnn-research at
`fd07acdf4940eaa3377fb0627d3b8ea41589a24b` as a sibling and run:

```sh
(cd ../gnn-research/formal/decision-check/upstream/lean && lake exe cache get)
sh formal/check-matched.sh ../gnn-research
```

This checks the case-law slice with Lean 4.37.0. The runner compares the
export of Integrated.lean with the pinned packet before compilation.
The [original CI log](https://github.com/ActiveInferenceInstitute/gnn-domain-case-law/actions/runs/52678650266/job/163027089810)
records the axiom checks. The standalone Std tests remain usable without Lake.
