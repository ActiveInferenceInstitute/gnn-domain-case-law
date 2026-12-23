# Methods

This chapter defines the archive, the policies, the paired estimands and the information boundaries that separate historically available evidence from evaluator-only truth. The four query terms of the archive control (mooring, clearance, permit and notice) are fixed while the archive and hidden issue vary by world; this tests sensitivity to the available opinions and leaves generalisation to new search language open. [@fig:design-protocol] summarises the two linked paired studies, and [@tbl:design-glance] records the design elements and sample sizes that recur throughout the results.

![Design-at-a-glance schematic for the two paired synthetic studies. Study I compares clue-guided replanning with term ranking under a time-locked archive (eligible opinions published before cutoff T, latest earlier text, clues released by reads, evaluator-only labels). Study II compares effective supersession with latest publication when publication p, effectiveness e and notice release r are separate clocks and an edge is visible only when all three precede cutoff T. Counts show development, mechanism and stress worlds, and 512 preregistered labels reused across settings.](figures/design.png){#fig:design-protocol width=96% fig-alt="Two-column protocol schematic. Left: Study I time-locked retrieval flows from cutoff T through eligible opinions (published before T, latest earlier text), opening an opinion (one read costing one credit releases a clue), to updating belief and re-ranking; comparator family_term_rank versus proposal clue_replan; primary outcome net citation credits per query, higher better; sample sizes 64 development, 128 mechanism and 128 stress worlds, and 512 preregistered labels reused across mechanism, stress and restored settings; per world 10 generated records (5 per side), read budget 4, hit reward 3; cutoff 9, families 3, ambiguity 0.24, clue accuracy 0.84, assumed accuracy 0.82. Right: Study II historical validity timeline marks published p, effective e and notice release r before cutoff T, with an edge followed only if p, e and r are all before T; comparator latest_publication versus effective_supersession; primary outcome penalized retrieval error, lower better; 5 rules across 3 scopes, cutoff 10, wrong-rule penalty 2; evaluator truth uses the complete archive."}

| Design element | Study I · Time-locked retrieval | Study II · Historical validity |
|:---|:---|:---|
| Question | Does query-family transfer from opened clues improve retrieval under ambiguous fictional vocabularies? | Can a time-aware supersession graph recover the operative fictional rule more reliably than recency? |
| Unit of analysis | One paired synthetic world: a query and its matched time-locked archive. One paired difference per world. | One paired synthetic world containing several scopes, each with an ordered lineage of rules. One paired difference per world. |
| Arms and policies | `clue_replan` (proposed) against `family_term_rank` (comparator); both use the same access quota and dated catalogue. | `effective_supersession` (proposed) against `latest_publication` (comparator); both select one rule per query. |
| Information boundary | Opinions published strictly before cutoff $T$ with latest earlier text; each read releases a noisy clue and costs one credit; authored labels are evaluator-only. | A policy follows an edge only when endpoints are visible and publication $p<T$, effectiveness $e<T$ and notice release $r<T$; the evaluator uses the complete archive. |
| Primary outcome | Net fictional citation credits per query (higher is better; direction max). Secondary recovery: eligible authored citations left unread (lower is better). | Retrieval error with invalid-authority penalty (lower is better; direction min). Secondary recovery: indicator that the selected rule differs from the operative rule (lower is better). |
| Pairing and uncertainty | Within-world paired difference; Monte Carlo SE from paired differences across worlds; labels reused across mechanism, stress and restored settings are dependent. | Same paired-world estimator and Monte Carlo SE; mechanism, stress and restored settings share labels and are not independent samples. |
| Sample sizes | 64 development worlds; 128 mechanism worlds; 128 stress worlds; preregistered replication of 512 fresh labels evaluated under mechanism, stress and restored settings (512 paired worlds per setting). | 64 development worlds; 128 mechanism worlds; 128 stress worlds; preregistered replication of 512 fresh labels evaluated under mechanism, stress and restored settings (512 paired worlds per setting). |
| Stress perturbation | More query families (6 vs 4), higher cross-issue ambiguity (0.66 vs 0.42), weaker clues (accuracy 0.64 vs 0.84) and an earlier archival cutoff (8 vs 9). | Longer effective-date lag (4 vs 0), an earlier cutoff (9 vs 10) and withheld notices (probability 0.35 vs 0.0). |

: Design at a glance for the two paired synthetic studies. Values come from `studies/primary/design.json`, `studies/second/design.json`, `evidence/primary.json`, `evidence/second.json`, `evidence/generative.json` and `evidence/public-summary.json`. {#tbl:design-glance}

The table makes three commitments explicit. First, the unit of uncertainty is always the paired world, not an individual opening or document. Second, every reported policy contrast is oriented so that a positive gain favours the proposed rule, while the outcome units themselves stay in each study's own scale. Third, the same labels appear in mechanism, stress and restored settings, so settings are compared within label but are not independent replications of one another. The earlier archive control has a separate design: 64 development worlds and 128 held-out worlds, with a seven-credit budget in every arm and paired standard errors computed from adaptive-minus-BM25 and adaptive-minus-fixed differences across worlds.

## Buying reads from a versioned archive

Each query has one of two latent issues and an initially ambiguous term set. Earlier opinion titles expose a group, while the evaluator samples authored citations at rate 0.85 for matching opinions and 0.15 for other opinions. The initial issue probability is 0.55 for the first group. Opening an opinion discloses a noisy issue clue and earlier outgoing links. Conditional on the latent issue, clue draws are independent across opinions and separate from authored-reference draws. The policy assumes clue accuracy 0.80. The development archive has ten eligible opinions. The held-out archive has fourteen and generative clue accuracy 0.72, while the policy retains its development likelihood. The benchmark ranks candidates by historical BM25 and uses any cheaper disclosed access under the same seven-credit limit. The fixed and adaptive purchase rules share the same initial belief, weights and stop option; the adaptive rule alone updates the issue belief on released clues.

A document enters the snapshot only after publication and uses the latest text revision strictly before the cutoff. The snapshot is projected before computing document frequencies, and an edge enters only when its own availability and both endpoint publication dates precede that cutoff. Each still-unread candidate costs two credits via direct access or one via an already disclosed link. Let $p_i$ be its current probability of matching the issue and $c_i$ its admissible access cost. By [@eq:precedent-purchase-reward], the expected score increment of opening candidate $i$ is $Q_i$, while the realized net retrieval credits $U$ subtract the actual access costs from four credits per distinct recovered eligible reference:

$$
Q_i = 4[0.85p_i+0.15(1-p_i)]-c_i,
\qquad
U=4\,\lvert R\cap G\rvert-\sum_{i\in R}c_i.
$$ {#eq:precedent-purchase-reward}

The purchasing rules choose the highest positive admissible $Q_i$ and stop when every available increment is nonpositive or unaffordable. This is a one-step policy and does not price the option to discover several later links. The evaluator scores distinct opened opinions against authored reference labels; the secondary loss counts eligible references left unopened, while recall is undefined when there are none.

::: {#ex:precedent-microcase .example title="A worked matched-follow purchase"}
With a uniform binary issue prior and a symmetric 80%-accurate clue of issue zero, Bayes' rule gives posterior probability 0.8 for the matching issue. A candidate in the matching group then has hit probability $0.8\cdot 0.85 + 0.2\cdot 0.15 = 0.71$, so a matching-group follow costing one credit yields $4\cdot 0.71 - 1 = 1.84$ net credits by [@eq:precedent-purchase-reward]. This reproduces the `microcase` record in `evidence/generative.json`, including `issue_probability_after_clue` 0.8 and `matched_follow_net_credits` 1.84.
:::

[@ex:precedent-microcase] shows how the reward equation prices the cheaper follow route: at hit probability 0.71, a follow costing one credit yields 1.84 net credits, whereas a direct open at cost two would still be positive but leave only $4\cdot 0.71-2=0.84$ credits. [@prop:precedent-revision-purchase] gives the formal condition under which follow alone is profitable while direct access is not.

::: {#prop:precedent-revision-purchase .proposition title="Historical revisions and the cheaper access option"}
Adding same-day or later revisions cannot change the list passed to a strictly historical version selector. For an opinion with the same expected reward $r$ under direct and follow access, follow alone strictly improves on stopping exactly when its cost is below $r$ and $r$ does not exceed direct cost. The Lean proofs establish the invariance and threshold under their stated conditions.
:::

## Details of the earlier synthetic controls

The starter corpus contains twelve invented opinions across the courts of Lark and Mica and the topics of moorings, signals and permits. Five query records hold out target opinions at their decision days. Four additional opinions supply an expanded replay with a ten-read budget. Both sets use the same schema and policy parameters. Each opinion has a publication day $P_i$ distinct from its decision day, and each edge has an availability day $A_{ij}$. At query cutoff $t$, the builder forms the eligible opinion set $S_t$ and eligible edge set $E_t$ of [@eq:mdcaa6660f036]:

$$
S_t=\{i:P_i<t\},\qquad E_t=\{(i,j):i,j\in S_t,\, A_{ij}<t\}.
$$ {#eq:mdcaa6660f036}

Missing dates fail eligibility. Strict inequality withholds same-day opinions and edges because the fixture cannot establish intraday order. The frozen digest includes the canonical eligible rows, eligible edge days and cutoff; the text index and in-degree are computed from those rows.

We strip declared aliases and supported fictional citation strings before tokenisation. Let $Q$ be the set of retained query terms and $T_i$ the candidate's term set. The lexical score is $L_i=|Q\cap T_i|/|Q|$, with score zero for $Q=\varnothing$. The chronological, lexical and graph policies rank by publication day, $L_i$ and frozen in-degree $g_i$, respectively. Ties resolve by descending publication day and then descending identifier. A read reveals the candidate's text, topic and visible outgoing edges; reads and follows both cost one document slot.

Let $m_i$ indicate a matching court and $w_i$ count already-read opinions with visible links to $i$. By [@eq:m17e0a3bb4c06], the sequential policy converts these features into odds $O_i$ and a probability $p_i$:

$$
O_i=\frac{0.2}{0.8}(1+3L_i)(1+0.25\min(g_i,4))1.25^{m_i}2^{w_i},
\qquad p_i=\frac{O_i}{1+O_i}.
$$ {#eq:m17e0a3bb4c06}

The score $p_i+0.60[-p_i\log p_i-(1-p_i)\log(1-p_i)]$ combines propensity and binary entropy in nats [@shannon1948]. A candidate that wins and is reachable from a previously read opinion produces a follow action; the policies stop at exhaustion of candidates or budget.

Scoring begins with $G$, the references of the held-out opinion whose targets lie in $S_t$. For a set $R$ of read opinions, recall is $|G\cap R|/|G|$ and reciprocal rank is $1/k$ for the first matching read, with zero for a miss. Both are undefined when $G$ is empty. Rare-reference recall restricts $G$ to historical in-degree at most one. Each column reports a mean over queries with a defined value. Public traces contain the candidate features, prior observations, chosen actions, costs and stopping status; evaluator traces contain the labels and outcomes. A separate scorer traverses the emitted actions and computes its own outcomes.

## Read-budget sensitivity

We replay each of the five starter queries and the expanded query at every integer budget from zero through ten. For a given query, each replay uses the same redacted terms, fixed cutoff, eligible snapshot and reference labels. The policy starts with no prior reads at every budget. A requested budget is an upper bound because a query may exhaust its candidates first. The analysis scores the actual ordered reads and computes the arithmetic mean across queries with a defined metric in that cohort. A zero-read run has zero recall when eligible references exist; queries with an empty denominator remain undefined at every budget.

## Pool size and dependence on wording

The passive control treats topic match and mismatch as two conditionally independent observations about a single fixed candidate. Its posterior odds multiply prior odds by the two emission likelihood ratios. In the retrieval model, a shared query ranks multiple candidates, and a read changes which witnesses are available; repeating a witness does not create a second source. The ranking weights are stipulated and no fitted emission model links the two exercises.

For query $q$, write $N_q$ for the pool size and $b$ for the budget. Under uniform sampling without replacement each document has the same inclusion probability. Linearity of expectation gives, for a nonempty reference set, the expected recall in [@eq:m2d3afb4f1fe6]:

$$
\mathbb{E}[\mathrm{Recall}_q]=\frac{1}{\lvert G_q\rvert}\sum_{i\in G_q}\Pr(i\in R_q)=\frac{\min(b,N_q)}{N_q}.
$$ {#eq:m2d3afb4f1fe6}

We keep the original redacted query and separately drop every occurrence of one distinct retained term at a time. Each replay starts with no reads. We average the minimum recall across variants per query, using only queries with nonempty reference sets. Choosing the minimum uses labels after replay; it measures sensitivity and cannot serve as a retrieval policy.

## What is a second measurement worth?

The readings summarise a topic match for a single historical candidate. Their value says nothing about the downstream availability of a second reference or the quality of legal reasoning.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss in [@eq:m8f4953e2faf6] is:

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

We compare buying the first reading with skipping it, adding the first fee only on purchase. We integrate over all possible reports and propagate each posterior through the transition before evaluating $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair; both fees scale together from zero through eight times their base values.

## Term weighting and leaked graph features

::: {#def:historical-statistic .definition title="Historically available ranking statistic"}
A ranking statistic is historically available at cutoff $t$ if it is a function of the redacted query and the eligible snapshot $(S_t,E_t)$. For a sequential policy, the statistic may also depend on reads already made from that snapshot.
:::

Under [@def:historical-statistic], a statistic computed from a full retrospective graph fails the requirement even if the candidate pool is filtered afterwards. In BM25, $F_{wi}$ counts occurrences of query term $w$ in opinion $i$, and $n_w$ counts documents containing the term. The mean document length $\bar L$ and corpus size $N$ are computed anew in $S_t$. We use the positive inverse document-frequency variant and parameter values documented for Lucene's BM25Similarity [@lucenebm25]. With the same deduplicated query terms, native tokenizer and deterministic tie breakers as the overlap policy, the BM25 score is [@eq:precedent-bm25]:

$$
B_i=\sum_{w\in Q}
\log\!\left(1+\frac{N-n_w+1/2}{n_w+1/2}\right)
\frac{F_{wi}(k_1+1)}
{F_{wi}+k_1(1-b+bL_i/\bar L)},
\qquad k_1=1.2,\ \ b=0.75 .
$$ {#eq:precedent-bm25}

::: {#prop:precedent-visibility .proposition title="Filtering candidates does not restore historical features"}
Under [@def:historical-statistic], adding future documents and edges leaves a historical ranking invariant if they leave the snapshot and query unchanged. The deterministic score and tie breakers then receive identical inputs. For a sequential policy, the same first action reveals the same first read, and induction gives identical subsequent actions. If an in-degree feature is built from later edges before scoring, fixing the eligible candidates does not recover the property. One later edge can raise a candidate's degree above a tie threshold without introducing a new candidate.
:::

We test [@prop:precedent-visibility] by replacing only in-degree while retaining the same eligible pool, visible read payload, labels, cutoff and tie breakers. In the delayed-edge arm, both source and target must belong to $S_t$ but dated edges released on or after $t$ enter the degree counts. In the retrospective arm, a later published source can contribute if it differs from the held-out opinion. The label-inclusive arm also adds edges from the held-out opinion. Filtering the candidate pool first is common to all four arms, including the historical control. Exact paired mean recall differences use the four defined starter queries; we recalculate each mean omitting one query at a time to show which claims depend on a single item.

## Same-day text in corpus statistics

A second intervention keeps the historical candidates, their text, the cutoff and the redacted query fixed. We create four or sixteen side documents dated at the cutoff, when strict visibility withholds them. Each side document has eight copies of a single word. The matched control uses a filler absent from all queries. For the treatment we repeat each distinct redacted query term in turn. Both variants have the same document count and mean length at each injection size; their document frequency differs for the targeted term. The historical arm recomputes the snapshot after adding the fictitious rows and must return exactly the original digest and ordering. In the two leakage arms the side documents enter the BM25 statistics but cannot be returned. We compare rank and recall with the eligible labels held fixed, retaining undefined recall for the query with no eligible reference.

::: {#prop:precedent-idf-ranking .proposition title="Historical candidates can change rank through external frequencies"}
At a fixed corpus size in [@eq:precedent-bm25], the positive inverse-document-frequency term strictly decreases with document frequency. For two candidates with equal positive saturation factors and disjoint single term matches, their order by score is opposite to their matched terms' order by document frequency. A statistics-only change that reverses that frequency order reverses the score ordering even if both candidates remain historically eligible.
:::

[@prop:precedent-idf-ranking] isolates one sufficient mechanism for a reversal. The fixture also permits multiple query matches and uses the full BM25 comparison. The matched neutral-filler arm holds injection size and document lengths fixed, attributing its contrast to document frequency.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world, both policies receive the same admissible observations, and a second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

::: {#def:paired-contrast .definition title="Paired world contrast and Monte Carlo standard error"}
For a study, a paired world $i$ supplies one outcome under each policy on the same generated problem. Let $g_{i,c}$ be the oriented score gain in condition $c$ (proposal minus comparator when higher is better, comparator minus proposal when lower is better). For $n$ worlds in one condition, the mean gain is the sample mean of $g_{i,c}$ and its Monte Carlo variance is $\sum_i(g_{i,c}-\bar g_c)^2/[n(n-1)]$. For two conditions, the change in effect uses $d_i=g_{i,c'}-g_{i,c}$ with the sample-mean and variance formulas of [@eq:m5e24285ad9e2]. A secondary recovery contrast uses the same pairing and formula on its own endpoint; labels shared across conditions are dependent and are not treated as independent samples.
:::

By [@def:paired-contrast], each label enters a single paired difference per condition. Let $g_{i,c}$ be the oriented score gain for world $i$ in condition $c$, so a benefit is positive. Each label is reused across the mechanism and stress conditions, and the unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by [@eq:m5e24285ad9e2]:

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law; sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
