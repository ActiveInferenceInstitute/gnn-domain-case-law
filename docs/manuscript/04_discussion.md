# Interpretation of the original control

The purchasing result combines information from the first read, a different ordering objective and the option to save access credits. The historical BM25 arm may follow disclosed links at the same lower price, while the fixed purchasing comparison isolates updating the issue belief. The residual adaptive gain is smaller than the comparison against BM25. Adaptive purchase forgoes reads with nonpositive expected immediate return, so it can miss a document whose main value is an informative chain of later references. The cue likelihood also changes in the held-out generator, and its loss of calibration is deliberately left uncorrected.

An empirical replication would freeze the publication and availability history, timestamp each document version and graph edge, and prospectively assign cutoff queries to development and evaluation time blocks. The observation budget should distinguish index construction, opening a full text, and following an already disclosed link. Independent annotation should separate authored references, retrieved authority and graded relevance. Test that edits after the cutoff cannot change eligible features. Report paired credit, reads and hit coverage, including queries with no eligible citations, and disclose the historical documents for which version chronology cannot be established.

## Scope of the earlier controls

Lexical and sequential ranking can have the same aggregate recall and still return different references on the first read. Under a one-read limit, lexical ranking finds more rare references in these starter queries. The rare-reference difference disappears at two reads on the same queries. Their action paths diverged. On the expanded query the sequential policy followed a visible citation to an eligible target at read two. Its later follows also reached uncited opinions. These examples make the cost of following a reference explicit. Adding court, degree, and witness terms to lexical ranking affected the path and the early mix of references.

The first version provides a narrow temporal guarantee about its input representation. If historical opinion and edge rows are held fixed, changing exclusively later rows cannot change the eligible view or decisions. It assumes that the input publication days and first-available edge days are valid, that the historical text does not change after publication, and that aliases cover the fictional names embedded in queries. In an actual data source, text revisions, delayed publication and legal citation formats would each require their own evidence and tests. A valid held-out reference specifies that an opinion was cited. Reasons for citation, legal authority and whether it was useful to the reader remain open.

The case count and hand-authored topics preclude estimating population effects or uncertainty. A larger experiment should freeze time-block and court splits and match each policy on the same queries and limits before computing paired differences against lexical retrieval. The within-query sweep holds the historical view fixed, so its increments reflect additional reads on these specific paths. The expanded replay uses a different query and corpus and remains a single example. To test whether following links is useful for rare authorities in a broader setting, a held-out split could compare the policies at the same first-read budget and report how often a one-read rare-coverage deficit persists when later reads are allowed. A future test of early stopping would also need a specified loss for reading and a decision rule with the option to quit while unread candidates remain.

The deletion example makes a distinction between leakage and instability. The wharf snapshot contains exactly the same information under both wordings. A change in the denominator of lexical overlap affects all candidates with retained matches, while removing a specific term can reduce overlap selectively. An independent test should hold court and cutoff fixed, collect paraphrases before revealing citations, and count changes to both read order and recovery. Stable recall paired with unstable read order would support using the system for set coverage more strongly than for choosing the first document.

A score gain from delayed edges can look like an improvement in graph ranking even when the documents returned are entirely historical. In this example the intermediate arms each rely on the same query for the improvement in recall at three. Their different order-change counts also show that a coverage tie does not imply the same reading experience. The label-inclusive intervention goes further by admitting a direct signal from the target opinion. Recovering hidden references in that arm establishes a useful positive control for temporally contaminated evaluation. It supplies no evidence that a historical reader could have recovered them.

The text intervention isolates a different feature path than the graph experiment. Retaining historical candidates, texts and labels while changing corpus frequencies reveals a vulnerability even when no citation-derived statistic is used. The two positive recall changes share the same wharf question and replacement. Repeated words in synthetic side documents probe the mechanism under controlled lengths. They do not approximate an empirical distribution of future text. A time-locked index would need a basis for the availability of collection statistics, with a separate policy for missing publication timestamps and revisions to opinion text.

# Two linked experiments

The first experiment isolates a mechanism in the original problem. The second asks a distinct question with a new observation and decision model. Both use synthetic worlds. The development sample comprises 64 seeds. Two held-out settings reuse 128 new seeds, so estimates across these settings are dependent. Each contrast uses a single paired difference per world. A world containing multiple agents, events or factorial cells contributes one observation.

## Reading fictional archives across time-locked query families

Time-locked retrieval tests whether a citation can be recovered from the information available when a query is issued. The parent experiment uses a versioned fictional archive and a compact pair of issues. This extension expands the query vocabulary across families of fictional disputes and studies how lexical ambiguity affects a bounded reading policy. Every catalogue, query, label, and clue is generated for this experiment.

A world draws a query family and a target issue within that family. Eligible opinions have two issue groups and can acquire later text revisions. Both arms index only opinions published strictly before the query date and use the latest eligible text for each opinion. They see the same question, dated catalogue, and group metadata. Opening an opinion incurs a charge and releases a noisy clue about the target issue. Authored citation labels are evaluator data. Given the clue $c$ and nominal clue accuracy $q$, the posterior odds for issue one become

$$
O_{\mathrm{next}} =
O_{\mathrm{prior}}
\left(\frac{q}{1-q}\right)^{2c-1}.
$$ {#eq:m0b53ae6223d9}
The term-ranking arm fixes its priority by token overlap and uses the same access quota. The clue-based arm initializes odds from issue vocabulary, updates its estimate only after each open, and prioritizes opinions by estimated hit probability with a lexical tie break. Scoring awards credits for distinct authored citations read and subtracts charges. The residual count records eligible citations left unread.

Matched conditions expand the number of query families and increase lexical overlap between groups. The stress condition combines more ambiguity with weaker clues and an earlier archival boundary. Clue-based replanning should be useful when early reads resolve enough ambiguity to redirect later reads. Increasing the number of lexical families alone does not establish transfer beyond the provided issue dictionaries.

The authored labels measure retrieval against a designed benchmark. A subsequent validation would commission independent writers to construct unseen fictional disputes, release their opinion histories with timestamped revisions, and obtain blinded reference judgments. Query families would be held out as groups, with coverage, budget use, and misses reported per family.

### Paired estimates

The comparator is family term rank. The proposed rule is clue replan. The score measures net fictional citation credits per query, with higher scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 0.4062 | 4.203 | 3.797 | 0.4132 | 18 |
| Mechanism | 128 | 0.7891 | 3.391 | 2.602 | 0.2628 | 48 |
| Stress | 128 | 1.547 | 2.672 | 1.125 | 0.2824 | 54 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 51 stress worlds and worsens it in 23. Stored decision records differ in 102 worlds. The recovery measure is defined as follows. Eligible authored citations that were left unread. Its stress means are 1.57 for the comparator and 1.195 for the proposal.

Fictional authorship labels encode a designed retrieval target with no legal interpretation.

## Fictional precedent validity and delayed supersession

A catalogue can contain a successor opinion before the date on which it replaces an earlier rule. The visibility of the successor opinion and the visibility of its effective-date notice are separate events. This study tests how those dates interact when an investigator must return the operative fictional rule at a historical cutoff. Each world contains several independent scopes and an ordered lineage of fictional rules within each scope.

The evaluator constructs the operative rule by starting with the initial rule and applying the longest consecutive prefix of changes that have taken effect. An edge carries the successor's publication date $p$, the effective date $e$, and the date $r$ when the notice is released into the public archive. A policy at cutoff $T$ can follow an edge only when its endpoints are visible and

$$
p<T,\qquad e<T,\qquad r<T.
$$ {#eq:m23aa3c6f2012}
The most-recent-publication policy returns the latest published opinion in the requested scope. The supersession policy follows only the visible, effective prefix. It stops when the next transition is absent or not yet effective. Evaluator truth depends on publication and effectiveness, including effective changes whose notices have not yet appeared in the archive.

The matched mechanism control makes effectiveness and notice release coincide with publication. The stress setting introduces longer effective-date delays and makes more notices unavailable at the queried date. Supersession-aware retrieval should help when a visible opinion is scheduled to supersede later. It can return a stale rule when an effective change is unobservable. Both arms incur the same penalty for returning a rule other than the evaluator's operative answer.

The authored lineages exclude branching authority, competing jurisdictions, and ambiguity about what a notice changes. An empirical validation of the workflow could use a separately maintained fictional archive with independently authored successor relationships and release times. Blinded adjudicators would build the operative timeline independently of the policy, and held-out scoring would stratify errors by future effectiveness, delayed notices, and chain length.

### Paired estimates

The comparator is latest publication. The proposed rule is effective supersession. The score measures retrieval error with invalid-authority penalty, with lower scores preferred. The difference subtracts the comparator from the proposed rule. The last column counts identical scores.

| Setting | Worlds | Comparator | Proposed | Difference | Paired SE | Ties |
|:---|---:|---:|---:|---:|---:|---:|
| Development | 64 | 1 | 0.75 | -0.25 | 0.1809 | 30 |
| Mechanism | 128 | 0 | 0 | 0 | 0 | 128 |
| Stress | 128 | 1.469 | 1.172 | -0.2969 | 0.1237 | 63 |

Under stress the mean favors the proposed rule. The proposed rule improves the score in 42 stress worlds and worsens it in 23. Stored decision records differ in 117 worlds. The recovery measure is defined as follows. Indicator that the selected rule differs from the operative rule. Its stress means are 0.7344 for the comparator and 0.5859 for the proposal.

One ordered lineage per scope and no ambiguity in authored supersession statements.

## Interpreting the contrasts

In [@fig:paired], a positive value favors the proposed policy after orienting each outcome to its preferred direction. Intervals describe Monte Carlo uncertainty under each specified generator. Reusing a seed across settings need not preserve every draw when program branches change. The intervals do not address model misspecification, repeated comparisons or uncertainty about real population parameters. A tie in a finite simulation leaves open differences on other histories.

![Squares show the original 128 pairs and circles the 512 new pairs. Whiskers extend 1.96 paired standard errors either side of each mean. Panels use different units.](figures/paired.png){#fig:paired width=100% fig-alt="Original and independently generated estimates under mechanism and stress. Positive differences favor the proposed rule."}

## How the advantage changes under stress

A score improvement counts as a win. We estimate the chance of a decisive pair and, conditional on a difference, the chance of a win. Both probabilities have independent symmetric beta priors with half-unit shapes. The table gives the posterior predictive probability of a win in a fresh simulation under each setting. When every pair ties, the conditional win probability stays at its prior.

For the magnitude comparison we orient each score difference $g$ so positive favors the proposal. We keep the same seed label $i$ across the two settings and calculate

$$
s_i=g_{i,\mathrm{stress}}-g_{i,\mathrm{mechanism}}.
$$ {#eq:md0883ca386be}

Shift is the mean of these changes in each study’s own score units. SD is the posterior standard deviation of the mean under uniform simplex weights on the observed seed labels. It describes sensitivity to their relative weights and cannot capture outcomes absent from the simulations.

| Study | Mechanism | Stress | Shift | SD |
|:---|---:|---:|---:|---:|
| Retrieval | 0.574 | 0.3966 | −1.477 | 0.3447 |
| Validity | 0.001938 | 0.327 | 0.2969 | 0.1227 |

The retrieval advantage contracts when the query mix changes. In the validity experiment the two rules tie throughout the mechanism setting. They separate under delayed effective dates. A retrospective evaluation would need the text visible to a reader on the query date, including notices released later, with those later records reserved for scoring.

JAX computes the paired moments and predictive probabilities [@jaxteam]. RxInfer independently fits both probability factors [@bagaev2023]. Both use the same outcome records. Agreement checks the computations, while the simulation assumptions require separate validation.

# Independent validation

Replanning improved retrieval. The second comparison depends on whether effective changes are visible. The simulation supplies no legal conclusions. In the following table, study I measures net citation credits and study II measures penalized retrieval error. A positive gain favors the proposed policy. Each row has 512 paired comparisons. SE denotes the Monte Carlo standard error.

| Study and setting | Gain | SE | Wins | Ties | Losses |
|:---|---:|---:|---:|---:|---:|
| I · mechanism | 3.111 | 0.1423 | 314 | 187 | 11 |
| I · stress | 1.371 | 0.1326 | 220 | 233 | 59 |
| II · mechanism | 0 | 0 | 0 | 512 | 0 |
| II · stress | 0.2305 | 0.06234 | 160 | 251 | 101 |

## Study I. Time-locked retrieval across query families

The Okapi experiments at TREC-3 investigated query expansion and term selection after relevance feedback [@robertson1994okapi]. In this archive an opened record instead releases a probabilistic clue about an issue group. The investigator can revise the next reading choice while the evaluator retains the relevance labels until scoring.

Adding families with interchangeable vocabulary tests relabeling invariance. A separate transfer experiment fits a relevance table on 256 development queries from four families, then ranks records for 128 queries drawn from two disjoint families. The table uses revision status, query length and lexical overlap. Each cell starts with one success and one failure. No test labels or family identifiers enter its estimates.

With literal document vocabulary the transferred ranker earns 2.859 more credits per query than overlap alone (paired standard error 0.295). Replacing one term from each issue group with a document-only alias changes the difference to −0.539 (0.143). A separate ablation holds the clue likelihood at one half. Restoring the clue updates adds 0.586 credits over this prior-only policy under literal wording and 0.539 under aliases. The latter policies retain the authored group metadata, which gives them an advantage when surface terms differ.

An archive evaluation should hold out entire vocabulary families and issue dates, audit which group labels are available at query time and obtain independent relevance judgments before scoring. These fictional credits measure retrieval alone.

Stress changed the mean gain by -1.74 (paired SE 0.1577). The complete policy outputs differed in 404 mechanism worlds and 390 stress worlds. The recovery endpoint was eligible authored citations that were left unread. Its proposed-minus-comparator contrast was -1.037 under the mechanism and -0.457 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.4291 to 0.4284.

## Study II. Historical validity under supersession

LegisSearch encodes amendments as graph edges and uses publication dates to recover versions of legislative text [@colombo2025legissearch]. In the fictional archive the publication of a successor, the effective date of a change and the release of its notice can differ. Separating these events makes it possible to measure errors due to an incomplete record in a single ordered lineage.

An independent evaluator follows the chain of published and effective changes using the complete archive. The policy receives only notices released before the cutoff. Four states per change distinguish unpublished successors, published but pending successors, effective successors with withheld notices and effective successors with visible notices. Enumerating the 256 state sequences of a four-edge lineage yields population error probabilities for both policies.

At cutoff ten and a maximum lag of two, ranking by recency has error probability 0.500. The graph makes no errors with full notice disclosure, but its error rises to 0.773 when each notice has a 0.35 withholding probability. At maximum lag four and the same withholding probability the graph error is 0.701 against 0.790 for recency. Delayed effectiveness creates a role for the graph while omitted notices can sever an otherwise valid chain. With immediate effectiveness and complete disclosure the policies coincide.

A retrospective retrieval benchmark should reconstruct separate publication and release clocks from version histories. Independent annotators would establish the cutoff-specific reference lineage using a complete archive. Evaluate withheld notices by scope and date before testing more complex branching histories.

Stress changed the mean gain by 0.2305 (paired SE 0.06234). The complete policy outputs differed in 0 mechanism worlds and 481 stress worlds. The recovery endpoint was indicator that the selected rule differs from the operative rule. Its proposed-minus-comparator contrast was 0 under the mechanism and -0.1152 under stress.

Changing the symmetric beta shape from one half to one changed the predicted probability of a stress win from 0.3123 to 0.312.

# Prospective replication and sensitivity

We committed each protocol and the executable scoring rules to the public repository before drawing any labels for this replication. We used 512 fresh labels per study. Each label defines a matched comparison under the mechanism and stress settings. A diagnostic run restores one factor in the stress setting to its mechanism value. It shares that label and contributes no extra independent observation.

The primary estimate is the mean gain under stress. A positive gain favors the proposed policy in the study’s own units. Write $g_i(s)$ for the signed gain on label $i$ in setting $s$. If $r$ restores a single factor of the stress setting $s$, the paired sensitivity estimate and its Monte Carlo standard error are

$$
d_i = g_i(r)-g_i(s), \qquad
\bar d=\frac{1}{n}\sum_i d_i, \qquad
\mathrm{SE}(\bar d)=\sqrt{\frac{\sum_i(d_i-\bar d)^2}{n(n-1)}}.
$$ {#eq:pairedrestore}

The effect in [@eq:pairedrestore] measures how the policy comparison changes. A positive value can arise even when both policies deteriorate. Parentheses below give paired standard errors. A tie means equal utility on one label. The last column counts ties on which the full reference outputs differ, including differences in reported probabilities.

## Time-locked retrieval across query families

Can better opened clues compensate for an expanded vocabulary of competing query families? The diagnostic changes `clue_accuracy` from 0.64 to 0.84. We measure gain in net fictional citation credits per query.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 2.959 (0.1459) | 306 | 191 | 15 | 74 |
| Stress | 1.465 (0.1439) | 214 | 245 | 53 | 110 |
| Restored | 2.361 (0.1402) | 269 | 222 | 21 | 92 |

Stress minus mechanism was −1.494 (0.152). Restoration minus stress was 0.8965 (0.08403). The recovery endpoint was eligible authored citations that were left unread. Its stress difference, proposed minus baseline, was −0.4883 (0.04797).

Restoring clue accuracy recovered some of the advantage lost under lexical ambiguity. Distinct reading sequences often recovered the same amount of relevant material. A path difference alone overstates how often the score changed.

**Decision boundary.** Within the remaining read budget, additional eligible reads raise utility exactly when the reward for newly discovered relevant records exceeds the number of added reads. At equality, recall can improve while utility stays fixed.

## Historical validity under supersession

How much temporal error persists after removing reporting delay while some updates remain withheld? The diagnostic changes `lag` from 4 to 0. We measure gain in retrieval error with invalid-authority penalty.

| Setting | Gain (SE) | Wins | Ties | Losses | Changed ties |
|:---|---:|---:|---:|---:|---:|
| Mechanism | 0 (0) | 0 | 512 | 0 | 0 |
| Stress | 0.1523 (0.06377) | 154 | 243 | 115 | 203 |
| Restored | −1.512 (0.03801) | 0 | 125 | 387 | 0 |

Stress minus mechanism was 0.1523 (0.06377). Restoration minus stress was −1.664 (0.0566). The recovery endpoint was indicator that the selected rule differs from the operative rule. Its stress difference, proposed minus baseline, was −0.07617 (0.03189).

Removing lag while leaving some updates withheld reversed the ranking. A rule that respects the visible graph can be confidently wrong when the graph omits an effective successor. These claims concern the fictional archive only.

**Decision boundary.** For one visible successor of the active rule with no later change, the latest publication incurs the wrong-rule penalty whenever its effective date is at or beyond the cutoff. An effective but withheld notice can instead make the disclosed chain select the obsolete rule.

## Limits of the comparison

The two studies use different labels. The three settings within a study reuse labels, and the paired errors preserve this dependence. The restoration changes one parameter at the stressed values of all others. Its effect can differ at another point in the model. The Lean results establish conditional statements. The matching executable checks test their boundaries on constructed examples. Neither step establishes that the assumed data-generating process holds in the field.


# Exploratory sensitivity of the comparisons

We chose the following diagnostics after examining the registered outcomes. All calculations reuse the public labels. The comparisons describe what happens inside the simulators and supply no independent replication.

## Changing two assumptions together

Write $g_i(a,b)$ for the oriented gain on label $i$. The registered parameter moves from the stressed value $a_0$ to the restored value $a_1$. We repeat that comparison after changing a second parameter from $b_0$ to $b_1$. For each label we calculate

$$
I_i = [g_i(a_1,b_1)-g_i(a_0,b_1)]-[g_i(a_1,b_0)-g_i(a_0,b_0)].
$$ {#eq:twofactors}

The interaction in [@eq:twofactors] has the units of gain. We average it over 512 labels and calculate the standard error from the paired interactions. A small interaction can coexist with different gains throughout the grid. In a sequential simulation the same random stream can yield a different event sequence after the first parameter change.

## Citation credits

Does a less confident retrieval rule still exploit more accurate clues?

The proposal `clue_replan` competes with `family_term_rank`. Gain is measured in net fictional citation credits per query. The two gain columns vary `assumed_accuracy`.

| Clue accuracy | Original 0.82, gain (SE) | Alternate 0.64, gain (SE) |
| --- | --- | --- |
| 0.64 | 1.4648 (0.1439) | 1.793 (0.15058) |
| 0.69 | 1.7754 (0.14315) | 2.0156 (0.14801) |
| 0.74 | 2.0098 (0.14381) | 2.1445 (0.14819) |
| 0.79 | 2.1855 (0.14501) | 2.2969 (0.14696) |
| 0.84 | 2.3613 (0.14025) | 2.4141 (0.14106) |

The original endpoint change was 0.89648 (0.084033). The alternative change was 0.62109 (0.068412). Their paired interaction was **-0.27539 (0.055233)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 398 labels, the pair of policy outputs for 162 and the pair of scores for 119. The gain changed for 119 labels. The winning policy switched strictly for 7. A policy output can include a probability even when the terminal action stays the same.

More accurate clues favor replanning across the grid. Smaller assumed accuracy starts with a larger advantage but captures less incremental value from improving the clues. Count which records were opened as well as final retrieval credits before interpreting this response.

## Authority loss avoided

Does eliminating delay suffice when every notice is released?

The proposal `effective_supersession` competes with `latest_publication`. Gain is measured in retrieval error with invalid-authority penalty. The two gain columns vary `withheld_rate`.

| Lag | Original 0.35, gain (SE) | Alternate 0.0, gain (SE) |
| --- | --- | --- |
| 4 | 0.15234 (0.063775) | 1.3945 (0.040649) |
| 3 | -0.17188 (0.064275) | 1.1719 (0.043579) |
| 2 | -0.52734 (0.062243) | 0.87109 (0.043868) |
| 1 | -1 (0.05502) | 0.48047 (0.037799) |
| 0 | -1.5117 (0.038007) | 0 (0) |

The original endpoint change was -1.6641 (0.056602). The alternative change was -1.3945 (0.040649). Their paired interaction was **0.26953 (0.030212)** in the same units.

At the original setting of the second parameter, moving between endpoints changed the released observations for 512 labels, the pair of policy outputs for 106 and the pair of scores for 357. The gain changed for 357 labels. The winning policy switched strictly for 69. A policy output can include a probability even when the terminal action stays the same.

With withholding, one less period of delay already reverses the mean ranking. With every notice released, removing delay brings the rules to identical outputs. Publication speed and the availability of supersession notices are separate conditions for temporal retrieval in this fictional archive.

The two cover panels show these gains in their respective units. Bars represent one paired standard error within a cell. A line joins evaluated settings to guide the eye. It does not specify an interpolation law.

## What is recovery worth?

Let $g$ denote mean gain and $r$ the proposed policy’s mean recovery loss minus the baseline’s. A nonnegative weight $t$ converts recovery units into score units. For this hypothetical tradeoff,

$$
U(t)=g-tr,\qquad
(\forall t\geq 0,\ U(t)>0)\ \Longleftrightarrow\ (g>0\ \land\ r\leq 0).
$$ {#eq:recoverysign}

The equivalence in [@eq:recoverysign] follows by testing zero and allowing arbitrarily large weights. Recovery may already contribute to the primary score. The weight measures an additional preference and needs a separate justification before practical use.

## How concentrated is a strict lead?

Orient individual contributions $x_i$ toward the leading arm. For any threshold $z\geq 0$, removing a set $D$ of at most $k$ labels discards a total bounded by

$$
\sum_{i\in D} x_i\ \leq\ kz+\sum_i\max(0,x_i-z).
$$ {#eq:omitpairs}

Each term is at most its capped part plus the positive excess. Sorting contributions from largest to smallest attains the worst removal. We report the smallest prefix that can erase the lead while retaining at least one label. A zero denotes an initial tie. If every pair favors one policy, no such prefix exists. The bound in [@eq:omitpairs] holds regardless of the probability that a particular pair goes missing.

| Setting | Study I omissions | Study II omissions |
|:---|---:|---:|
| Mechanism | 287 | 0 |
| Stress | 138 | 39 |
| Restored | 238 | 387 |

The stress advantage for citation retrieval survives any 137 omissions, whereas the authority selection advantage survives any 38. After restoration the baseline leads on authority selection and 387 targeted omissions are needed to erase that lead. The calculation holds the synthetic case distribution fixed apart from the removed pairs.

The accompanying Lean development proves the conditional inequalities and checks recorded comparisons. The proofs do not establish field validity or the appropriateness of any recovery weight.

## Finding a document and establishing its temporal status

LegisSearch evaluates retrieval in an interconnected collection of Italian legislation [@colombo2025legissearch]. That task provides a useful comparison for following links between texts. A retrieval gain on legislation leaves a separate question for a case archive. Was a document available to the reader at the time of the query, and did its later treatment apply within the specified scope? The fictional notices here make both answers observable to the evaluator.

The two simulations suggest different failure modes. An opened clue can direct attention to a useful document, but it can also repeat vocabulary already favored by the ranking function. In a prospective replay, match the reading budget and randomly exchange clues between opinions with similar lexical scores within each query family. Hold out complete families. If the improvement survives the exchange, the interpretation based on information specific to a newly opened opinion would be doubtful.

For temporal retrieval, freeze historical snapshots before annotating outcomes. Record the date an update took effect separately from its first appearance in the archive. Have two readers independently label the scope of each link and retain a separate unresolved category. Compare the system on independently verified chains, deliberately delayed notices and missing notices. Faster delivery can expose an incomplete chain sooner. A reversal confined to incomplete chains would support that mechanism. A reversal on complete, correctly dated chains would instead direct attention to the traversal rule. No fictional score establishes the current legal status of an actual opinion.
