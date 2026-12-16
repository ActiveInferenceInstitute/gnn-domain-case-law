# Methods

The four query terms are fixed. The archive and hidden issue vary by world. Repeating this wording tests sensitivity to the available opinions, leaving generalization to new search language open.

## Buying reads from a versioned archive

Each query has one of two latent issues and an initially ambiguous term set. Earlier opinion titles expose a group, while the evaluator samples authored citations at rate 0.85 for matching opinions and 0.15 for other opinions. The initial issue probability is 0.55 for the first group. Opening an opinion discloses a noisy issue clue and earlier outgoing links. Conditional on the latent issue, clue draws are independent across opinions and separate from authored-reference draws. The policy assumes clue accuracy 0.80. The development archive has ten eligible opinions. The held-out archive has fourteen and clue accuracy 0.72, while the policy retains its development likelihood. The benchmark ranks candidates by historical BM25 and uses any cheaper disclosed access under the same seven-credit limit. The fixed and adaptive purchase rules share the same initial belief, weights and stop option. The adaptive rule alone updates the issue belief on released clues.

A document enters the snapshot only after publication and uses the latest text revision strictly before the cutoff. The snapshot is projected before computing document frequencies, and an edge enters only when its own availability and both endpoint publication dates precede that cutoff. Each still-unread candidate costs two credits via direct access or one via an already disclosed link. Let $p_i$ be its current probability of matching the issue and $c_i$ its admissible access cost. The expected score increment and realized net retrieval credits are

$$
Q_i = 4[0.85p_i+0.15(1-p_i)]-c_i,
\qquad
U=4\,\lvert R\cap G\rvert-\sum_{i\in R}c_i.
$$ {#eq:precedent-purchase-reward}

The purchasing rules choose the highest positive admissible $Q_i$ and stop when every available increment is nonpositive or unaffordable. This is a one-step policy and does not price the option to discover several later links. The evaluator scores distinct opened opinions against authored reference labels. The secondary loss counts eligible references left unopened, while recall is undefined when there are none.

::: {#prop:precedent-revision-purchase .proposition title="Historical revisions and the cheaper access option"}
Adding same-day or later revisions cannot change the list passed to a strictly historical version selector. For an opinion with the same expected reward $r$ under direct and follow access, follow alone strictly improves on stopping exactly when its cost is below $r$ and $r$ does not exceed direct cost. The Lean proofs establish the invariance and threshold under their stated conditions.
:::

## Details of the earlier synthetic controls

The starter corpus contains twelve invented opinions across the courts of Lark and Mica and the topics of moorings, signals and permits. Five query records hold out target opinions at their decision days. Four additional opinions supply an expanded replay with a ten-read budget. Both sets use the same schema and policy parameters. Each opinion has a publication day $P_i$ distinct from its decision day. Each edge has an availability day $A_{ij}$. At query cutoff $t$, the builder forms

$$
S_t=\{i:P_i<t\},\qquad E_t=\{(i,j):i,j\in S_t,\, A_{ij}<t\}.
$$ {#eq:mdcaa6660f036}

Missing dates fail eligibility. Strict inequality withholds same-day opinions and edges because the fixture cannot establish intraday order. The frozen digest includes the canonical eligible rows, eligible edge days and cutoff. The text index and in-degree are computed from those rows.

We strip declared aliases and supported fictional citation strings before tokenization. Let $Q$ be the set of retained query terms and $T_i$ the candidate's term set. The lexical score is $L_i=|Q\cap T_i|/|Q|$, with score zero for $Q=\varnothing$. The chronological, lexical and graph policies rank by publication day, $L_i$ and frozen in-degree $g_i$, respectively. Ties resolve by descending publication day and then descending identifier. A read reveals the candidate's text, topic and visible outgoing edges. Reads and follows both cost one document slot.

Let $m_i$ indicate a matching court and $w_i$ count already-read opinions with visible links to $i$. The sequential policy computes

$$
O_i=\frac{0.2}{0.8}(1+3L_i)(1+0.25\min(g_i,4))1.25^{m_i}2^{w_i},
\qquad p_i=\frac{O_i}{1+O_i}.
$$ {#eq:m17e0a3bb4c06}

The score $p_i+0.60[-p_i\log p_i-(1-p_i)\log(1-p_i)]$ combines propensity and entropy in nats [@shannon1948]. A candidate that wins and is reachable from a previously read opinion produces a follow action. The policies stop at exhaustion of candidates or budget.

Scoring begins with $G$, the references of the held-out opinion whose targets lie in $S_t$. For a set $R$ of read opinions, recall is $|G\cap R|/|G|$ and reciprocal rank is $1/k$ for the first matching read, with zero for a miss. Both are undefined when $G$ is empty. Rare-reference recall uses $G$ restricted to historical in-degree at most one. Each column reports a mean over queries with a defined value. Public traces contain the candidate features, prior observations, chosen actions, costs and stopping status. Evaluator traces contain the labels and outcomes. A separate scorer traverses the emitted actions and computes its own outcomes.

## Read-budget sensitivity

We replay each of the five starter queries and the expanded query at every integer budget from zero through ten. For a given query, each replay uses the same redacted terms, fixed cutoff, eligible snapshot and reference labels. The policy starts with no prior reads at every budget. A requested budget is an upper bound because a query may exhaust its candidates first. The analysis scores the actual ordered reads and computes the arithmetic mean across queries with a defined metric in that cohort. A zero-read run has zero recall when eligible references exist. Queries with an empty denominator remain undefined at every budget.

## Pool size and dependence on wording

The passive control treats topic match and mismatch as two conditionally independent observations about a single fixed candidate. Its posterior odds multiply prior odds by the two emission likelihood ratios. In the retrieval model, a shared query ranks multiple candidates, and a read changes which witnesses are available. Repeating a witness does not create a second source. The ranking weights are stipulated and no fitted emission model links the two exercises.

For query $q$, write $N_q$ for the pool size and $b$ for the budget. Under uniform sampling without replacement each document has the same inclusion probability. Linearity of expectation gives, for a nonempty reference set,

$$
\mathbb{E}[\mathrm{Recall}_q]=\frac{1}{\lvert G_q\rvert}\sum_{i\in G_q}\Pr(i\in R_q)=\frac{\min(b,N_q)}{N_q}.
$$ {#eq:m2d3afb4f1fe6}

We keep the original redacted query and separately drop every occurrence of one distinct retained term at a time. Each replay starts with no reads. We average the minimum recall across variants per query, using only queries with nonempty reference sets. Choosing the minimum uses labels after replay. It measures sensitivity and cannot serve as a retrieval policy.

## What is a second measurement worth?

The readings summarize a topic match for a single historical candidate. Their value says nothing about the downstream availability of a second reference or the quality of legal reasoning.

We use an auxiliary binary model to separate the value of deciding *when* to read from the value of a particular domain policy. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant. Let $b$ be the predicted probability of the first state at the final opportunity, $H$ binary entropy in nats and $c$ the price of the final reading. If $b_y$ denotes the posterior after observing $y$, the minimum expected terminal loss is

$$
V(b)=\min\left\{H(b),\ c+\sum_{y:\,p(y)>0}p(y)H(b_y)\right\}.
$$ {#eq:m8f4953e2faf6}

We compare buying the first reading with skipping it, adding the first fee only on purchase. We integrate over all possible reports and propagate each posterior through the transition before evaluating $V$. A fixed schedule commits to both decisions at the outset. Independent enumeration of hidden paths checks the solution for every fee pair. Both fees scale together from zero through eight times their base values.

## Term weighting and leaked graph features

::: {#def:historical-statistic .definition title="Historically available ranking statistic"}
A ranking statistic is historically available at cutoff $t$ if it is a function of the redacted query and the eligible snapshot $(S_t,E_t)$. For a sequential policy, the statistic may also depend on reads already made from that snapshot.
:::

In BM25, $F_{wi}$ counts occurrences of query term $w$ in opinion $i$, and $n_w$ counts documents containing the term. The mean document length $\bar L$ and corpus size $N$ are computed anew in $S_t$. We use the positive inverse document-frequency variant and parameter values documented for Lucene's BM25Similarity [@lucenebm25]. With the same deduplicated query terms, native tokenizer and deterministic tie breakers as the overlap policy, the new score is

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

We test [@prop:precedent-visibility] by replacing only in-degree while retaining the same eligible pool, visible read payload, labels, cutoff and tie breakers. In the delayed-edge arm, both source and target must belong to $S_t$ but dated edges released on or after $t$ enter the degree counts. In the retrospective arm, a later published source can contribute if it differs from the held-out opinion. The label-inclusive arm also adds edges from the held-out opinion. Filtering the candidate pool first is common to all four arms, including the historical control. Exact paired mean recall differences use the four defined starter queries. We recalculate each mean omitting one query at a time to show which claims depend on a single item.

## Same-day text in corpus statistics

A second intervention keeps the historical candidates, their text, the cutoff and the redacted query fixed. We create four or sixteen side documents dated at the cutoff, when strict visibility withholds them. Each side document has eight copies of a single word. The matched control uses a filler absent from all queries. For the treatment we repeat each distinct redacted query term in turn. Both variants have the same document count and mean length at each injection size. Their document frequency differs for the targeted term. The historical arm recomputes the snapshot after adding the fictitious rows and must return exactly the original digest and ordering. In the two leakage arms the side documents enter the BM25 statistics but cannot be returned. We compare rank and recall with the eligible labels held fixed, retaining undefined recall for the query with no eligible reference.

::: {#prop:precedent-idf-ranking .proposition title="Historical candidates can change rank through external frequencies"}
At a fixed corpus size in [@eq:precedent-bm25], the positive inverse-document-frequency term strictly decreases with document frequency. For two candidates with equal positive saturation factors and disjoint single term matches, their order by score is opposite to their matched terms' order by document frequency. A statistics-only change that reverses that frequency order reverses the score ordering even if both candidates remain historically eligible.
:::

[@prop:precedent-idf-ranking] isolates one sufficient mechanism for a reversal. The fixture also permits multiple query matches and uses the full BM25 comparison. The paired neutral arm holds injection size and document lengths fixed to attribute its contrast to document frequency.

## Independent simulation protocol

The validation protocol separates the aims, data-generating mechanisms, estimands, methods and performance measures [@morris2019simulation]. A second implementation draws each world. Both policies receive the same admissible observations. A second evaluator reconstructs charges and recovery from the realized decisions. The experiment shares model assumptions and policy definitions with the earlier study.

Let $g_{ic}$ be the score gain for world $i$ in condition $c$, oriented so a benefit is positive. Each label is reused across the mechanism and stress conditions. The unit of uncertainty is the paired world. For $n=512$ we estimate the change in effect and its Monte Carlo variance by

$$
d_i = g_{i,S}-g_{i,M}, \qquad
\widehat{\Delta}=\frac{1}{n}\sum_{i=1}^{n}d_i, \qquad
\widehat{\mathrm{Var}}(\widehat{\Delta}) =
\frac{\sum_{i=1}^{n}(d_i-\widehat{\Delta})^2}{n(n-1)}.
$$ {#eq:m5e24285ad9e2}

This estimator retains within-label dependence. Differences between settings can combine several changes to the world law. Sensitivity checks using development labels isolate particular changes. Uncertainty about a real population or a misspecified simulator is outside this calculation.
