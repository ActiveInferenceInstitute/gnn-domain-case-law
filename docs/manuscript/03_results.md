# Results

The primary evidence consists of two preregistered stress contrasts, one per study, each estimated from 512 fresh paired synthetic worlds. Positive oriented gains favour the proposed policy in each study's own units: net fictional citation credits per query for Study I (higher is better) and penalized retrieval error avoided for Study II (higher is better because lower error is better). We report the primary stress contrasts and their uncertainty first, then the earlier archive control and leakage diagnostics, and finally the independent validation and exploratory sensitivity checks. All estimates are Monte Carlo summaries under the stated generators; a tie in a finite simulation does not establish equality on other histories.

## Primary preregistered replication

In the preregistered public protocol, each of the 512 labels was evaluated under mechanism, stress and restored settings, with labels shared across settings. [@tbl:public-retrieval] gives Study I and [@tbl:public-validity] gives Study II. Study I asks whether clue-guided replanning improves net retrieval credits over term ranking. Under the primary stress setting, `clue_replan` gained 1.465 credits per query over `family_term_rank` (paired SE 0.1439; 214 wins, 245 ties, 53 losses; 377 worlds with differing policy outputs, including 110 score ties with differing outputs). The mechanism gain was 2.959 (SE 0.1459; 306 wins, 191 ties, 15 losses), and restoring clue accuracy from 0.64 to 0.84 while the policy's assumed accuracy stayed at 0.82 raised the gain to 2.361 (SE 0.1402; 269 wins, 222 ties, 21 losses). Stress minus mechanism was −1.494 (SE 0.152); restoration minus stress was 0.8965 (SE 0.08403). The recovery endpoint, eligible authored citations left unread, improved relative to the comparator by −0.4883 (SE 0.04797) under stress, meaning fewer eligible citations were left unread; the corresponding mechanism and restored recovery contrasts were −0.9863 (SE 0.04864) and −0.7871 (SE 0.04675).

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 2.959 (0.1459) | 306 | 191 | 15 | 74 |
| Stress | 1.465 (0.1439) | 214 | 245 | 53 | 110 |
| Restored | 2.361 (0.1402) | 269 | 222 | 21 | 92 |

: Study I time-locked retrieval in the preregistered public protocol: gain in net fictional citation credits per query (higher is better), paired standard error, outcome counts and ties whose full policy outputs differed; 512 paired worlds per setting, labels reused across settings. {#tbl:public-retrieval}

Study II asks whether a time-aware supersession graph beats recency. In the mechanism control the two rules tied in all 512 worlds (gain 0, SE 0; 0 wins, 512 ties, 0 losses). Under stress, `effective_supersession` avoided 0.1523 units of penalized retrieval error relative to `latest_publication` (paired SE 0.06377; 154 wins, 243 ties, 115 losses; 472 worlds with differing policy outputs, including 203 score ties with differing outputs). Removing effective-date lag from 4 to 0 while notices remained withheld reversed the comparison: the restored mean gain fell to −1.512 (SE 0.03801; 0 wins, 125 ties, 387 losses). Stress minus mechanism was 0.1523 (SE 0.06377); restoration minus stress was −1.664 (SE 0.0566). The recovery endpoint, the indicator that the selected rule differs from the operative rule, improved by −0.07617 (SE 0.03189) under stress (fewer wrong-rule selections by the proposal); the mechanism contrast was 0 and the restored contrast was 0.7559 (SE 0.0190), favouring the comparator. These values are summarised in [@tbl:public-validity]; the reversal is the central boundary result of the paper.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0 (0) | 0 | 512 | 0 | 0 |
| Stress | 0.1523 (0.06377) | 154 | 243 | 115 | 203 |
| Restored | −1.512 (0.03801) | 0 | 125 | 387 | 0 |

: Study II historical validity in the preregistered public protocol: gain in penalized retrieval error avoided (higher is better), paired standard error, outcome counts and ties whose full policy outputs differed; 512 paired worlds per setting, labels reused across settings. {#tbl:public-validity}

Both stress contrasts are positive but differ sharply in precision: the Study I stress gain is about ten paired standard errors, while the Study II stress gain is about 2.4 paired standard errors; both are accompanied by many ties. The detailed win/tie/loss counts in [@tbl:public-retrieval] and [@tbl:public-validity] make that structure visible rather than hiding it behind a mean. The next sections describe the earlier archive control, the leakage diagnostics and the independent validation that precede the public protocol.

## Caveats across the process

A score improvement counts as a win; ties are pairs with equal utility, and the last column of each replication table counts ties whose full policy outputs differed, including differences in reported probabilities. The paired inference records for the original 128-world runs (`evidence/inference.json`) and the independent validation (`evidence/validation-summary.json`) are stored separately; in the independent validation, changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.4291 to 0.4284 in Study I and from 0.3123 to 0.312 in Study II. We revisit posterior probabilities and shared-label dependence in the Discussion.

## Adaptive purchasing against historical BM25

All scores in [@tbl:purchase-regimes] are net credits per query. Fixed and adaptive refer to the two purchasing rules; the last column subtracts historical BM25 from adaptive purchasing, with the paired standard error in parentheses. Development contains 64 paired worlds and the held-out archive 128.

| Regime | Queries | BM25 | Fixed | Adaptive | Gain (SE) |
|---|---:|---:|---:|---:|---:|
| Development | 64 | 1.625 | 6.000 | 7.094 | +5.469 (0.778) |
| Held-out | 128 | 2.031 | 5.031 | 5.633 | +3.602 (0.535) |

: Adaptive purchasing against historical BM25 in the earlier archive control; net fictional citation credits per query, higher is better, with within-world paired standard errors. {#tbl:purchase-regimes}

Adaptive minus fixed purchase averaged $+1.094$ credits (SE 0.436) in development and $+0.602$ (SE 0.373) in held-out retrieval. This comparison isolates updating the clue likelihood from the costing and stopping rule. In the larger held-out archive, adaptive purchase left 4.00 references unopened per query versus 4.13 for fixed buying and 4.84 for BM25. The joint change in archive size and cue accuracy does not separate their effects. The hand control in [@ex:precedent-microcase] gives posterior 0.8 from a symmetric 80%-accurate clue and a uniform prior; a matching-group follow has value $4(0.8\cdot0.85+0.2\cdot0.15)-1=1.84$ credits. A separate mutation verifies that a same-day text replacement cannot displace the earlier version.

## Earlier fixed-budget retrieval experiments

The starter replay had four distinct cutoffs and five queries, with one to ten eligible candidates per query. Four queries had eligible reference labels, and each of those had at least one rare reference. Each policy spent three reads on each defined query. On the fifth query it exhausted the candidate set after one read, and its recall remained undefined. [@tbl:starter-policies] reports the policy means; [@fig:panel1], [@fig:panel2] and [@fig:panel3] show the recall, reciprocal-rank and rare-reference recall comparisons on the same four defined starter queries.

| Policy | R@3 | MRR@3 | Rare R@3 | R@10 |
|:---|---:|---:|---:|---:|
| Chronological | .125 | .125 | .250 | .667 |
| Lexical | .917 | 1.000 | .875 | 1.000 |
| Graph | .208 | .375 | .000 | .667 |
| Sequential | .917 | 1.000 | .875 | 1.000 |

: Fixed-budget retrieval on the fictional archive. The first three metric columns average four defined starter queries at three reads; the final column describes the single expanded query Q-upper over fifteen eligible opinions at ten reads. R is eligible-reference recall, MRR is mean reciprocal rank, and values are rounded to three decimals. {#tbl:starter-policies}

The lexical and sequential policies each found seven of eight eligible reference instances. On the other three defined starter queries they recovered all eligible references. On the permit query the sequential policy used its third read to follow the old beacon opinion. On the wharf query it missed the same third reference, FC-07, as the lexical policy. On the expanded query [@fig:panel4], both policies found all three references, with first hit at rank two. Chronological and graph ranking each found two references and started with a hit, putting first-hit rank and total recall in different orders.

## Coverage by read budget

The first two columns of [@tbl:read-budget] cover all eligible references; the last two restrict recall to rare references, using the same lexical and sequential policies. [@fig:panel5] displays the budget profile and the paired lexical-minus-sequential contrast.

| Budget | Lexical | Sequential | Rare lexical | Rare sequential |
|--:|--:|--:|--:|--:|
| 1 | 58.3% | 58.3% | 75.0% | 37.5% |
| 2 | 91.7% | 91.7% | 87.5% | 87.5% |
| 3 | 91.7% | 91.7% | 87.5% | 87.5% |
| 4 | 100% | 100% | 100% | 100% |

: Mean recall by read budget over four defined starter queries: all eligible references in the first two columns and rare references in the last two columns. Higher is better; the fifth starter query remains undefined because its eligible reference set is empty. {#tbl:read-budget}

The table averages the four defined starter queries. At four reads both text-aware policies recover FC-07 on the wharf query, the only eligible reference either missed at three. The fifth starter query remains undefined because its eligible reference set is empty and its only eligible document is exhausted after one read. On the separate expanded query the two policies tie on overall recall after two reads at $1/3$. Lexical ranking has found one of the two rare references, while sequential ranking has found zero. Both find all three eligible references by five reads on this fixed snapshot.

![Rare-reference recall by read budget for lexical (teal circles) and sequential (accent diamonds) ranking over four defined starter queries: at one read lexical leads 75.0% to 37.5%, the policies tie at 87.5% at two and three reads, and both reach 100% at four reads (top; whiskers ±1 SE across queries). The bottom panel shows the paired lexical − sequential difference with intervals of ±1.96 paired SE; n = 4 defined queries at each budget.](figures/panel-5.png){#fig:panel5 width=94% fig-alt="Two-panel chart. Top: mean rare-reference recall in percent over budgets 1–4 for lexical and sequential ranking; lexical is 75.0 at budget 1 and 87.5 at budgets 2–3; sequential is 37.5 at budget 1 and 87.5 at budgets 2–3; both are 100 at budget 4. A fifth query is undefined because it has no eligible reference. Bottom: paired lexical minus sequential difference in percentage points at each budget with ±1.96 paired-SE intervals; positive at budget 1 (+37.5 points, SE 23.9) and zero at budgets 2–4."}

The test suite also evaluates corruptions whose result is known by construction. A full-graph in-degree calculation would promote FC-03 above the historically highest-ranked FC-02 when future citation rows are added. Rebuilding the strictly filtered view with those same rows left all four full policy traces unchanged. A September edge between already published endpoints entered the graph the day after its recorded availability. The independent replay agreed with the built-in scorer on all twenty starter policy-query outcomes and four expanded outcomes.

## Query perturbations at fixed cost

The uniform baseline averaged 45.8% expected recall at three reads. Both text-aware policies retained 91.7% mean recall under their worst individual term deletion or the original wording, whichever scored lower for each query. The tie concealed a directional change. Removing “warning” from the wharf query left lexical retrieval unchanged but displaced FC-02 with FC-07 at the third sequential read. The sequential policy then found every eligible reference for this query. The two earlier reads and the historical candidate pool were unchanged.

## Optional sensing control

At the base fees the best fixed schedule scored 0.406899 nats and the conditional rule scored 0.391205 nats. The largest reduction on the fee grid was 0.015694 nats at a multiplier of 1. These scores concern prediction of the binary state under the specified channels; they cannot be converted to the domain outcome. The comparison is an exact enumeration under the model of [@eq:m8f4953e2faf6], so it has no sampling error.

## A stronger text baseline and a matched leakage comparison

BM25 changed the top-three order in three of four defined starter queries relative to lexical overlap. Each query retained identical first- and third-read recall between those text baselines. On the one expanded query, BM25 recovered two of three eligible references by three reads, compared with one for both overlap and sequential ranking. All three methods recovered all three references by ten reads. The expanded query supplies a worked comparison within a different corpus and budget.

For the starter set [@tbl:graph-lookahead] compares recall at three with the historical graph in percentage points and counts changes in the first three positions. [@fig:panel6] visualises the same matched arms. The example in [@ex:precedent-delayed-edge] traces one query through them and illustrates [@prop:precedent-visibility].

| In-degree | Recall | Change | Orders |
|---|---:|---:|---:|
| Historical edges | 20.8% | 0.0 | 0 of 4 |
| Include delayed edges from eligible opinions | 45.8% | +25.0 | 2 of 4 |
| Include later opinions except the target | 45.8% | +25.0 | 3 of 4 |
| Include edges from the target | 58.3% | +37.5 | 4 of 4 |

: Graph recall at three reads under look-ahead leakage with the same eligible candidate pool, text, labels, cutoff and tie breakers in every arm; percentage-point change from historical in-degree and number of first-three reading orders changed out of four defined starter queries. {#tbl:graph-lookahead}

The increment for either of the two intermediate arms ranges from zero to 33.3 percentage points across leave-one-query-out comparisons. The corresponding range for the label-inclusive arm is 16.7 to 50.0 percentage points. These are sensitivity ranges over the four authored queries.

::: {#ex:precedent-delayed-edge .example title="A delayed edge moves an eligible document onto the reading list"}
For Q-mooring the historical graph misses the sole eligible reference, FC-01, in the first three reads. In the delayed-edge arm FC-01 gains one incoming edge and becomes the third read. In the label-inclusive arm its degree rises to five and it ranks first. Every arm ranks the same eligible document IDs, illustrating [@prop:precedent-visibility].
:::

The matched rankings and metrics (`evidence/extension.json`) include the degree maps and per-query paths for all arms.

![Recall at three reads across the four matched look-ahead arms on the four defined starter queries (mean percent; all arms rank the same historical candidates): historical 20.8%, delayed edges 45.8% (+25.0 points), retrospective later opinions 45.8% (+25.0 points), label-inclusive target edges 58.3% (+37.5 points). Direct labels report how many of the four first-three reading orders changed (0, 2, 3 and 4); n = 4 defined starter queries.](figures/panel-6.png){#fig:panel6 width=94% fig-alt="Horizontal lollipop chart of recall at three reads in percent for four look-ahead arms using the same eligible candidate pool: historical edges 20.8 percent (baseline; 0 of 4 orders changed), delayed edges 45.8 percent (+25.0 points; 2 of 4 orders changed), later opinions excluding target 45.8 percent (+25.0 points; 3 of 4 orders changed), target edges 58.3 percent (+37.5 points; 4 of 4 orders changed). Leave-one-query-out ranges are 0 to 33.3 points for the intermediate arms and 16.7 to 50.0 points for the label-inclusive arm; n = 4 defined starter queries."}

## Candidate filtering leaves a text leakage path

Adding same-day rows left every historical snapshot digest and correct BM25 order unchanged. Using those rows for corpus statistics while retaining the historical candidates changed the first choice in two of 52 scored query-term perturbations relative to equal-length filler. Recall at three changed in two, with both increases equal to one third. All four changes in first choice or recall involved the wharf query. Another perturbation changed the full order without moving either endpoint. Sixteen documents repeating “chain” replaced FC-11 with the eligible reference FC-07 in the third position; repeating “mooring” caused the same change. Repeating “fixture” moved FC-06 into first place in both injection sizes without changing the three-read coverage. The fixed candidate pool therefore masks changes to both reading order and apparent performance through the path described by [@prop:precedent-idf-ranking].

## Original paired study estimates

Before the independent validation and public replication, the two linked studies were evaluated on 64 development worlds and 128 worlds in each of two held-out settings. [@tbl:original-retrieval] reports Study I and [@tbl:original-validity] reports Study II. In Study I the comparator is family term rank and the proposed rule is clue replan; the score measures net fictional citation credits per query with higher scores preferred, and the difference subtracts the comparator from the proposed rule. In Study II the comparator is latest publication and the proposed rule is effective supersession; the score measures retrieval error with invalid-authority penalty with lower scores preferred, and the difference again subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.4062 | 4.203 | 3.797 | 0.4132 | 18 |
| Mechanism | 128 | 0.7891 | 3.391 | 2.602 | 0.2628 | 48 |
| Stress | 128 | 1.547 | 2.672 | 1.125 | 0.2824 | 54 |

: Original Study I paired estimates for time-locked retrieval across query families: comparator family term rank, proposed clue replan, net fictional citation credits per query (higher is better), paired standard error and ties. {#tbl:original-retrieval}

Under stress the mean favours the proposed rule in Study I: it improves the score in 51 stress worlds and worsens it in 23, while stored decision records differ in 102 worlds. The recovery measure is eligible authored citations left unread; its stress means are 1.57 for the comparator and 1.195 for the proposal.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 1 | 0.75 | −0.25 | 0.1809 | 30 |
| Mechanism | 128 | 0 | 0 | 0 | 0 | 128 |
| Stress | 128 | 1.469 | 1.172 | −0.2969 | 0.1237 | 63 |

: Original Study II paired estimates for historical validity under supersession: comparator latest publication, proposed effective supersession, retrieval error with invalid-authority penalty (lower is better), paired standard error and ties. {#tbl:original-validity}

Under stress the mean favours the proposed rule in Study II: it improves the score in 42 stress worlds and worsens it in 23, while stored decision records differ in 117 worlds. The recovery measure is the indicator that the selected rule differs from the operative rule; its stress means are 0.7344 for the comparator and 0.5859 for the proposal. Fictional authorship labels encode a designed retrieval target with no legal interpretation, and the authored lineages use one ordered lineage per scope with no ambiguity in authored supersession statements.

## Independent validation contrasts

The independent validation uses the same study model implementation and evaluator (`studies/{key}/validation.py`) as the preregistered public protocol, with a fresh label draw and its own two-setting protocol; the public protocol additionally runs the restored setting. Its paired gains over 512 fresh worlds per setting are reported in [@tbl:validation-gains]; a positive gain favours the proposed policy. Study I measures net citation credits and Study II measures penalized retrieval error avoided. SE is the Monte Carlo standard error. The original 128-world development and held-out estimates and the independent replication are compared in [@fig:paired].

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 3.111 | 0.1423 | 314 | 187 | 11 |
| I · stress | 1.371 | 0.1326 | 220 | 233 | 59 |
| II · mechanism | 0 | 0 | 0 | 512 | 0 |
| II · stress | 0.2305 | 0.06234 | 160 | 251 | 101 |

: Independent validation of the two paired studies: oriented paired gain over 512 fresh worlds per setting, Monte Carlo standard error, and win/tie/loss counts. Both studies use their own units and labels. {#tbl:validation-gains}

### Study I. Time-locked retrieval across query families

The Okapi experiments at TREC-3 investigated query expansion and term selection after relevance feedback [@robertson1994okapi]. In this archive an opened record instead releases a probabilistic clue about an issue group. The investigator can revise the next reading choice while the evaluator retains the relevance labels until scoring. Given the clue $c$ and nominal clue accuracy $q$, the posterior odds for issue one become [@eq:m0b53ae6223d9]:

$$
O_{\mathrm{next}} =
O_{\mathrm{prior}}
\left(\frac{q}{1-q}\right)^{2c-1}.
$$ {#eq:m0b53ae6223d9}

Adding families with interchangeable vocabulary tests relabeling invariance. A separate transfer experiment fits a relevance table on 256 development queries from four families, then ranks records for 128 queries drawn from two disjoint families. The table uses revision status, query length and lexical overlap; each cell starts with one success and one failure, and no test labels or family identifiers enter its estimates.

With literal document vocabulary the transferred ranker earns 2.859 more credits per query than overlap alone (paired standard error 0.295). Replacing one term from each issue group with a document-only alias changes the difference to −0.539 (0.143). A separate ablation holds the clue likelihood at one half: restoring the clue updates adds 0.586 credits over this prior-only policy under literal wording and 0.539 under aliases. The latter policies retain the authored group metadata, which gives them an advantage when surface terms differ.

An archive evaluation should hold out entire vocabulary families and issue dates, audit which group labels are available at query time and obtain independent relevance judgments before scoring. These fictional credits measure retrieval alone.

Stress changed the mean gain by −1.74 (paired SE 0.1577). The complete policy outputs differed in 404 mechanism worlds and 390 stress worlds. The recovery endpoint was eligible authored citations that were left unread; its proposed-minus-comparator contrast was −1.037 under the mechanism and −0.457 under stress. The posterior predictive stress-win probability under the half-unit beta prior is 0.4291, changing to 0.4284 when the symmetric shape is changed from one half to one.

### Study II. Historical validity under supersession

LegisSearch encodes amendments as graph edges and uses publication dates to recover versions of legislative text [@colombo2025legissearch]. In the fictional archive the publication of a successor, the effective date of a change and the release of its notice can differ. Separating these events makes it possible to measure errors due to an incomplete record in a single ordered lineage. An edge carries the successor's publication date $p$, the effective date $e$, and the date $r$ when the notice is released into the public archive; a policy at cutoff $T$ can follow an edge only when its endpoints are visible and the three conditions of [@eq:m23aa3c6f2012] hold:

$$
p<T,\qquad e<T,\qquad r<T.
$$ {#eq:m23aa3c6f2012}

An independent evaluator follows the chain of published and effective changes using the complete archive. The policy receives only notices released before the cutoff. Four states per change distinguish unpublished successors, published but pending successors, effective successors with withheld notices and effective successors with visible notices. Enumerating the 256 state sequences of a four-edge lineage yields population error probabilities for both policies.

At cutoff ten and a maximum lag of two, ranking by recency has error probability 0.500. The graph makes no errors with full notice disclosure, but its error rises to 0.773 when each notice has a 0.35 withholding probability. At maximum lag four and the same withholding probability the graph error is 0.701 against 0.790 for recency. Delayed effectiveness creates a role for the graph while omitted notices can sever an otherwise valid chain. With immediate effectiveness and complete disclosure the policies coincide.

A retrospective retrieval benchmark should reconstruct separate publication and release clocks from version histories. Independent annotators would establish the cutoff-specific reference lineage using a complete archive. Evaluate withheld notices by scope and date before testing more complex branching histories.

Stress changed the mean gain by 0.2305 (paired SE 0.06234). The complete policy outputs differed in 0 mechanism worlds and 481 stress worlds. The recovery endpoint was the indicator that the selected rule differs from the operative rule; its proposed-minus-comparator contrast was 0 under the mechanism and −0.1152 under stress. The posterior predictive stress-win probability under the half-unit beta prior is 0.3123, changing to 0.312 when the symmetric shape is changed from one half to one.

## Advantage shifts and posterior summaries

For the magnitude comparison we orient each score difference $g$ so positive favours the proposal and keep the same seed label $i$ across the two original settings: [@eq:md0883ca386be] defines the within-label shift $s_i$. Shift is the mean of these changes in each study's own score units; SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Retrieval | 0.574 | 0.3966 | −1.477 | 0.3447 |
| Validity | 0.001938 | 0.327 | 0.2969 | 0.1227 |

: Posterior predictive summary and seed-level advantage shift from mechanism to stress in the original paired studies; mechanism and stress entries are the predictive win probabilities under the half-unit beta prior, shift is the mean within-label change in each study's own units, and SD is the posterior standard deviation of the mean under uniform simplex weights. {#tbl:shift}

The retrieval advantage contracts when the query mix changes. In the validity experiment the two rules tie throughout the mechanism setting and separate under delayed effective dates. A retrospective evaluation would need the text visible to a reader on the query date, including notices released later, with those later records reserved for scoring.

JAX computes the paired moments and predictive probabilities [@jaxteam]; RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

## Prospective replication and restoration sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value; it shares that label and contributes no extra independent observation. The primary estimate is the mean gain under stress, and a positive gain favours the proposed policy in the study's own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are given by [@eq:pairedrestore].

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. The restored rows in [@tbl:public-retrieval] and [@tbl:public-validity] show two asymmetric responses. In Study I, restoring clue accuracy from 0.64 to 0.84 recovered part of the advantage lost under lexical ambiguity (restoration minus stress 0.8965, SE 0.08403), although distinct reading sequences often recovered the same amount of relevant material, so a path difference alone overstates how often the score changed. In Study II, restoring effective-date lag from 4 to 0 while notices remained withheld reversed the ranking (restoration minus stress −1.664, SE 0.0566; restored mean gain −1.512, SE 0.03801, with 0 wins, 125 ties and 387 losses). A rule that respects the visible graph can be confidently wrong when the graph omits an effective successor. These claims concern the fictional archive only. The held-out archive comparison appears in [@fig:panel7] in the reproducibility chapter.

## Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication. [@fig:sensitivity-forest] plots the two-factor grids.

### Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate the interaction in [@eq:twofactors].

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

### Citation credits

Does a less confident retrieval rule still exploit more accurate clues? The proposal `clue_replan` competes with `family_term_rank`, gain is measured in net fictional citation credits per query, and [@tbl:exploratory-clue-grid] varies `assumed_accuracy`.

| Clue accuracy | Assumed 0.82, gain (SE) | Assumed 0.64, gain (SE) |
| --- | --- | --- |
| 0.64 | 1.4648 (0.1439) | 1.793 (0.15058) |
| 0.69 | 1.7754 (0.14315) | 2.0156 (0.14801) |
| 0.74 | 2.0098 (0.14381) | 2.1445 (0.14819) |
| 0.79 | 2.1855 (0.14501) | 2.2969 (0.14696) |
| 0.84 | 2.3613 (0.14025) | 2.4141 (0.14106) |

: Exploratory two-factor sensitivity grid for Study I: net fictional citation credits per query (paired SE) across clue accuracy and assumed accuracy, reusing 512 public labels per cell. {#tbl:exploratory-clue-grid}

The original endpoint change was 0.89648 (0.084033); the alternative change was 0.62109 (0.068412). Their paired interaction was **−0.27539 (0.055233)** in the same units. At the original setting of the second parameter, moving between endpoints changed the released observations for 398 labels, the pair of policy outputs for 162 and the pair of scores for 119. The gain changed for 119 labels, and the winning policy switched strictly for 7. A policy output can include a probability even when the terminal action stays the same.

More accurate clues favour replanning across the grid. Smaller assumed accuracy starts with a larger advantage but captures less incremental value from improving the clues. Count which records were opened as well as final retrieval credits before interpreting this response.

### Authority loss avoided

Does eliminating delay suffice when every notice is released? The proposal `effective_supersession` competes with `latest_publication`, gain is measured in retrieval error avoided, and [@tbl:exploratory-lag-grid] varies `withheld_rate`.

| Lag | Withheld 0.35, gain (SE) | Withheld 0.0, gain (SE) |
| --- | --- | --- |
| 4 | 0.15234 (0.063775) | 1.3945 (0.040649) |
| 3 | −0.17188 (0.064275) | 1.1719 (0.043579) |
| 2 | −0.52734 (0.062243) | 0.87109 (0.043868) |
| 1 | −1 (0.05502) | 0.48047 (0.037799) |
| 0 | −1.5117 (0.038007) | 0 (0) |

: Exploratory two-factor sensitivity grid for Study II: penalized retrieval error avoided (paired SE) across effective-date lag and withheld rate, reusing 512 public labels per cell. {#tbl:exploratory-lag-grid}

The original endpoint change was −1.6641 (0.056602); the alternative change was −1.3945 (0.040649). Their paired interaction was **0.26953 (0.030212)** in the same units. At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 106 and the pair of scores for 357. The gain changed for 357 labels, and the winning policy switched strictly for 69. A policy output can include a probability even when the terminal action stays the same.

With withholding, one less period of delay already reverses the mean ranking. With every notice released, removing delay brings the rules to identical outputs. Publication speed and the availability of supersession notices are separate conditions for temporal retrieval in this fictional archive. The two panels of [@fig:sensitivity-forest] show the plotted grid in each study's own units. Error bars represent ±1.96 paired SE intervals within a cell; a line joins evaluated settings to guide the eye and does not specify an interpolation law.

### What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy's mean recovery loss minus the baseline's. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff, [@eq:recoverysign] states the sign equivalence.

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

### How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, [@eq:omitpairs] bounds the total discarded by removing a set $D$ of at most $k$ labels.

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. [@tbl:omission-counts] reports the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie; if every pair favours one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 287 | 0 |
| Stress | 138 | 39 |
| Restored | 238 | 387 |

: Targeted omission counts needed to erase the observed mean lead in each study and setting; zero denotes an initial tie, and the calculation holds the synthetic case distribution fixed apart from the removed pairs. {#tbl:omission-counts}

The stress advantage for citation retrieval survives any 137 omissions, whereas the authority selection advantage survives any 38. After restoration the baseline leads on authority selection and 387 targeted omissions are needed to erase that lead. The calculation holds the synthetic case distribution fixed apart from the removed pairs. The accompanying Lean development proves the conditional inequalities and checks recorded comparisons; the proofs do not establish field validity or the appropriateness of any recovery weight.

## What the evidence supports—and what it does not

The evidence supports four bounded conclusions. First, in the synthetic archive, an adaptive reader can exploit clues released by opened opinions to improve net retrieval credits over a term-ranking comparator under both mechanism and stress conditions, and the gain shrinks when ambiguity and clue error increase ([@tbl:public-retrieval]; [@tbl:validation-gains]). Second, a supersession graph that follows only visible, effective and released edges reduces penalized error when delayed effectiveness makes recency unreliable, but it does not help when publication, effectiveness and release coincide ([@tbl:public-validity]). Third, candidate filtering alone does not secure historical validity: future in-degree and same-day corpus statistics change ranking features and measured recall in controlled interventions ([@tbl:graph-lookahead]; [@prop:precedent-visibility]; [@prop:precedent-idf-ranking]). Fourth, the direction of the validity comparison is conditional on notice availability: removing delay while some notices remain withheld reverses the ranking ([@tbl:public-validity]; [@eq:pairedrestore]).

The evidence does not support claims that these fictional credits measure legal relevance, authority, endorsement or real-world retrieval performance; that the simulator's generative assumptions hold for an empirical archive; or that results generalise across populations of courts, queries or jurisdictions. The exploratory two-factor grids reuse the same 512 labels and were chosen after examining registered outcomes, so they describe simulator behaviour rather than provide independent replication. Negative and null findings — the Study II mechanism tie, the near-equality of policies on some aggregate metrics, and the reversal under withheld notices — are as important as the positive contrasts for defining when these mechanisms should be expected to operate. The Discussion turns to the interpretation, limitations and falsifiable next tests that follow from this boundary.
