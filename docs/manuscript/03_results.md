# Results

## Adaptive purchasing against historical BM25

All scores are net credits per query. Fixed and adaptive refer to the two purchasing rules. The last column subtracts historical BM25 from adaptive purchasing, with the paired standard error in parentheses.

| Regime | Queries | BM25 | Fixed | Adaptive | Gain (SE) |
|---|---:|---:|---:|---:|---:|
| Development | 64 | 1.625 | 6.000 | 7.094 | +5.469 (0.778) |
| Held-out | 128 | 2.031 | 5.031 | 5.633 | +3.602 (0.535) |

Adaptive minus fixed purchase averaged $+1.094$ credits (SE 0.436) in development and $+0.602$ (0.373) in held-out retrieval. This comparison isolates updating the clue likelihood from the costing and stopping rule. In the larger held-out archive, adaptive purchase left 4.00 references unopened per query versus 4.13 for fixed buying and 4.84 for BM25. The joint change in archive size and cue accuracy does not separate their effects. The hand control gives posterior 0.8 from a symmetric 80%-accurate clue and a uniform prior. A matching-group follow has value $4(0.8\cdot0.85+0.2\cdot0.15)-1=1.84$ credits. A separate mutation verifies that a same-day text replacement cannot displace the earlier version.

## Earlier fixed-budget retrieval experiments

The starter replay had four distinct cutoffs and five queries, with one to ten eligible candidates per query. Four queries had eligible reference labels, and each of those had at least one rare reference. Each policy spent three reads on each defined query. On the fifth query it exhausted the candidate set after one read, and its recall remained undefined.

| Policy | R@3 | MRR@3 | Rare R@3 | R@10 |
|:---|---:|---:|---:|---:|
| Chronological | .125 | .125 | .250 | .667 |
| Lexical | .917 | 1.000 | .875 | 1.000 |
| Graph | .208 | .375 | .000 | .667 |
| Sequential | .917 | 1.000 | .875 | 1.000 |

The first three metric columns average four defined starter queries. The final column describes one expanded query over fifteen eligible opinions. R is eligible-reference recall. MRR is mean reciprocal rank. Values are rounded to three decimals.

The lexical and sequential policies each found seven of eight eligible reference instances. On the other three defined starter queries they recovered all eligible references. On the permit query the sequential policy used its third read to follow the old beacon opinion. On the wharf query it missed the same third reference, FC-07, as the lexical policy. On the expanded query, both policies found all three references, with first hit at rank two. Chronological and graph each found two references and started with a hit, putting first-hit rank and total recall in different orders.

## Coverage by read budget

The first two recall rates cover all eligible references. The last two restrict recall to rare references, using the same lexical and sequential policies.

| Budget | Lexical | Sequential | Rare lexical | Rare sequential |
|--:|--:|--:|--:|--:|
| 1 | 58.3% | 58.3% | 75.0% | 37.5% |
| 2 | 91.7% | 91.7% | 87.5% | 87.5% |
| 3 | 91.7% | 91.7% | 87.5% | 87.5% |
| 4 | 100% | 100% | 100% | 100% |

The table averages the four defined starter queries. At four reads both text-aware policies recover FC-07 on the wharf query, the only eligible reference either missed at three. The fifth starter query remains undefined because its eligible reference set is empty and its only eligible document is exhausted after one read. On the separate expanded query the two policies tie on overall recall after two reads at $1/3$. Lexical ranking has found one of the two rare references, while sequential ranking has found zero. Both find all three eligible references by five reads on this fixed snapshot.

The test suite also evaluates corruptions whose result is known by construction. A full-graph in-degree calculation would promote FC-03 above the historically highest-ranked FC-02 when future citation rows are added. Rebuilding the strictly filtered view with those same rows left all four full policy traces unchanged. A September edge between already published endpoints entered the graph the day after its recorded availability. The independent replay agreed with the built-in scorer on all twenty starter policy-query outcomes and four expanded outcomes.

## Query perturbations at fixed cost

The uniform baseline averaged 45.8% expected recall at three reads. Both text-aware policies retained 91.7% mean recall under their worst individual term deletion or the original wording, whichever scored lower for each query. The tie concealed a directional change. Removing “warning” from the wharf query left lexical retrieval unchanged but displaced FC-02 with FC-07 at the third sequential read. The sequential policy then found every eligible reference for this query. The two earlier reads and the historical candidate pool were unchanged.



## Optional sensing control

At the base fees the best fixed schedule scored 0.406899 nats and the conditional rule scored 0.391205 nats. The largest reduction on the fee grid was 0.015694 nats at a multiplier of 1. These scores concern prediction of the binary state under the specified channels. They cannot be converted to the domain outcome.

![Lexical ranking leads on rare references at one read and both policies tie by two reads.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="mean rare recall (percent). Lexical 1 75, Sequential 1 37.5, Lexical 2 87.5, Sequential 2 87.5, Lexical 3 87.5, Sequential 3 87.5, Lexical 4 100, Sequential 4 100."}

## A stronger text baseline and a matched leakage comparison

BM25 changed the top-three order in three of four defined starter queries relative to lexical overlap. Each query retained identical first- and third-read recall between those text baselines. On the one expanded query, BM25 recovered two of three eligible references by three reads, compared with one for both overlap and sequential ranking. All three methods recovered all three references by ten reads. The expanded query supplies a worked comparison within a different corpus and budget.

For the starter set we compare recall at three with the historical graph in percentage points and count changes in the first three positions.

| In-degree | Recall | Change | Orders |
|---|---:|---:|---:|
| Historical edges | 20.8% | 0.0 | 0 of 4 |
| Include delayed edges from eligible opinions | 45.8% | +25.0 | 2 of 4 |
| Include later opinions except the target | 45.8% | +25.0 | 3 of 4 |
| Include edges from the target | 58.3% | +37.5 | 4 of 4 |

The increment for either of the two intermediate arms ranges from zero to 33.3 percentage points across leave-one-query-out comparisons. The corresponding range for the label-inclusive arm is 16.7 to 50.0 percentage points. These are sensitivity ranges over the four authored queries.

::: {#ex:precedent-delayed-edge .example title="A delayed edge moves an eligible document onto the reading list"}
For Q-mooring the historical graph misses the sole eligible reference, FC-01, in the first three reads. In the delayed-edge arm FC-01 gains one incoming edge and becomes the third read. In the label-inclusive arm its degree rises to five and it ranks first. Every arm ranks the same eligible document IDs, illustrating [@prop:precedent-visibility].
:::

The matched rankings and metrics (`evidence/extension.json`) include the degree maps and per-query paths for all arms.

![Every ranking uses the same historical candidates. Later opinions exclude edges from the target opinion until the final arm.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="recall at three, percent. Historical 20.833, Delayed edges 45.833, Later opinions 45.833, Target edges 58.333."}

## Candidate filtering leaves a text leakage path

Adding same-day rows left every historical snapshot digest and correct BM25 order unchanged. Using those rows for corpus statistics while retaining the historical candidates changed the first choice in two of 52 scored query-term perturbations relative to equal-length filler. Recall at three changed in two, with both increases equal to one third. All four changes in first choice or recall involved the wharf query. Another perturbation changed the full order without moving either endpoint. Sixteen documents repeating “chain” replaced FC-11 with the eligible reference FC-07 in the third position; repeating “mooring” caused the same change. Repeating “fixture” moved FC-06 into first place in both injection sizes without changing the three-read coverage. The fixed candidate pool therefore masks changes to both reading order and apparent performance through the path described by [@prop:precedent-idf-ranking].
