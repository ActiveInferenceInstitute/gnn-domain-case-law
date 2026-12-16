# Exploratory sensitivity to a second assumption

This exercise reuses the 512 recorded labels for each study. We chose the alternative settings after the original analyses. These comparisons give no new independent replication or empirical validation. All parameters outside the two named controls remain at their registered stress values. Each row reports the average paired gain and its standard error. Positive gain favors the proposal. The interaction is the change in gain from the first row to the last under the alternative assumption minus the same change under the original assumption. We form both differences within each label before taking their mean and standard error.

Run from a trusted domain checkout with Python 3.14 or 3.15. Each command replays both contexts, compares the two original endpoint ledgers exactly and checks the complete exploratory output.

```sh
python3.15 -I -B exploratory/sensitivity.py . primary --check exploratory/primary.json
python3.15 -I -B exploratory/sensitivity.py . second --check exploratory/second.json
python3.15 -I -B exploratory/test_sensitivity.py
```

The diagnostic counts exact changes in generated state, released observation, the pair of complete policy outputs, the pair of scores and the oriented gain. A policy output may include probabilities, timing or an internal record alongside a physical decision. A matched label reuses the random stream, while a changed generator parameter can change which events consume it. The two contexts share labels, so subtracting marginal standard errors is invalid. The tables are descriptive. We made no correction for inspecting multiple cells.

## Study I

Does a less confident retrieval rule still exploit more accurate clues?

The proposal `clue_replan` competes with `family_term_rank`. Gain is measured in net fictional citation credits per query. The two columns vary `assumed_accuracy`.

| `clue_accuracy` | Original 0.82, gain (SE) | Alternative 0.64, gain (SE) |
| --- | --- | --- |
| 0.64 | 1.4648 (0.1439) | 1.793 (0.15058) |
| 0.69 | 1.7754 (0.14315) | 2.0156 (0.14801) |
| 0.74 | 2.0098 (0.14381) | 2.1445 (0.14819) |
| 0.79 | 2.1855 (0.14501) | 2.2969 (0.14696) |
| 0.84 | 2.3613 (0.14025) | 2.4141 (0.14106) |

The original endpoint change was 0.89648 (0.084033). The alternative change was 0.62109 (0.068412). Their paired interaction was **-0.27539 (0.055233)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 463 | 398 | 162 | 119 | 119 | 7 |

More accurate clues favor replanning across the grid. Smaller assumed accuracy starts with a larger advantage but captures less incremental value from improving the clues. Count which records were opened as well as final retrieval credits before interpreting this response.

[Machine-readable grid](primary.json) · [Original protocol](../studies/primary/protocol.json) · [Source model](../studies/primary/operators.py) · [Independent generator and scoring](../studies/primary/validation.py)

## Study II

Does eliminating delay suffice when every notice is released?

The proposal `effective_supersession` competes with `latest_publication`. Gain is measured in retrieval error with invalid-authority penalty. The two columns vary `withheld_rate`.

| `lag` | Original 0.35, gain (SE) | Alternative 0.0, gain (SE) |
| --- | --- | --- |
| 4 | 0.15234 (0.063775) | 1.3945 (0.040649) |
| 3 | -0.17188 (0.064275) | 1.1719 (0.043579) |
| 2 | -0.52734 (0.062243) | 0.87109 (0.043868) |
| 1 | -1 (0.05502) | 0.48047 (0.037799) |
| 0 | -1.5117 (0.038007) | 0 (0) |

The original endpoint change was -1.6641 (0.056602). The alternative change was -1.3945 (0.040649). Their paired interaction was **0.26953 (0.030212)** in the same units.

| Original context, first versus last row | Generated state | Observation | Policy output | Score | Gain | Strict preference reversal |
| --- | --- | --- | --- | --- | --- | --- |
| Labels changed out of 512 | 512 | 512 | 106 | 357 | 357 | 69 |

With withholding, one less period of delay already reverses the mean ranking. With every notice released, removing delay brings the rules to identical outputs. Publication speed and the availability of supersession notices are separate conditions for temporal retrieval in this fictional archive.

[Machine-readable grid](second.json) · [Original protocol](../studies/second/protocol.json) · [Source model](../studies/second/operators.py) · [Independent generator and scoring](../studies/second/validation.py)
