# Methods for the historical retrieval replay

The experiment asks which earlier fictional opinion to open under a document-read budget. It is paired by query. All policies receive the same citation-stripped text and metadata, eligible opinions, graph and read budget for that query. Each policy starts with an empty private read history and sees only observations from its own reads.

## Historical state

A configuration with schema `gnn-precedent/experiment-v1` selects one or more `gnn-precedent/corpus-v1` records, a budget of 3 or 10, and queries with textual aliases. Each query holds out an opinion at a cutoff on or before its decision date. Each corpus record has a canonical ISO decision and publication day. Publication can be unknown. A published opinion may be eligible only if its publication day is strictly before the cutoff. Each dated edge first becomes available on its recorded day. It enters the graph only when that day and both endpoint publication days precede the cutoff. Null dates leave records or edges unavailable. The corpus loader rejects duplicate opinions and edges, unknown endpoints, self-links, and edge dates that precede published endpoints.

For day $t$, let $S_t=\{i:P_i<t\}$ and $E_t=\{(i,j):i,j\in S_t, A_{ij}<t\}$, where $P_i$ and $A_{ij}$ are publication and edge availability days. The builder selects those rows before constructing term sets, in-degrees and visible out-links. It hashes the cutoff and canonical eligible rows with SHA-256 before indexing and caches by that hash. Reordering input rows or adding strictly post-cutoff records leaves the eligible digest invariant. The separately reported configuration and corpus digests bind the full input bytes and can change under future-only augmentation.

The query cleaner removes the supported fictional reporter forms and full aliases declared in the query. It uses case folding, an ASCII letter tokenizer and a fixed stopword set. Alias matching is token-delimited, with longer aliases evaluated first. Text on eligible opinion records is treated as immutable from publication. The opinions in the fixtures avoid embedded citations and keep reference links in dated edge rows. The public view includes query court and terms, candidate identifiers, titles, courts, decision and publication days, lexical scores and historical in-degrees. Candidate topics, opinion text and available out-links are disclosed when the candidate is read. The evaluator alone holds the source identifier and its reference labels. The policy receives a frozen slotted value object, with no access to undeclared fields through its interface. This is an interface contract inside one process.

## Policies and event order

The [registered implementation](../src/gnn_precedent/ranking.py) supports `chronological`, `lexical`, `graph` and `sequential`. Names are case-sensitive. At zero budget, `choose` stops even if `rank` can still order unread opinions. An unknown name raises `ValueError` only when the policy scores an unread candidate. See the [Python API](api/index.md) for the behavior at stop.

For a nonempty set of query terms $Q$, lexical overlap is $L_i=|Q\cap T_i|/|Q|$, where $T_i$ is the eligible opinion's term set. The empty query has zero lexical overlap. Chronological order is publication day descending. Lexical and graph rank by descending $L_i$ and historical in-degree $g_i$, respectively. All score ties use newer publication day first, then descending opinion identifier.

The sequential policy starts each candidate at prior odds of $0.2/0.8$. Define $m_i=1$ for a matching court, otherwise $0$, and count distinct previous reads citing $i$ as $w_i$. Then
$$
O_i=\frac{0.2}{0.8}(1+3L_i)(1+0.25\min(g_i,4))1.25^{m_i}2^{w_i},
\qquad p_i=\frac{O_i}{1+O_i}.
$$
It orders by $p_i+0.60 H(p_i)$, where $H(p)=-p\log p-(1-p)\log(1-p)$ is binary entropy in nats. This is a heuristic probability and one-step priority score. The code uses the first previously read opinion that visibly refers to the winning candidate as the source of a `follow` action. The same candidate would otherwise be retrieved by `read`.

In event order, the generator loads and validates the inputs and model binding, shuffles query order using the isolated seed, selects or reuses the snapshot, strips the query, and creates evaluator labels. At each policy step it serializes the pre-action view, chooses an unseen candidate, charges one read, and appends the observation. Once there are no unread candidates or the budget is exhausted, it emits a zero-cost stop and stores the reason. After stop, the evaluator independently resolves the reported hits and metrics using the realized order. No action changes the calendar cutoff. The seed controls query traversal only. Policies have no random draws.

The evaluator trace also stores the frozen snapshot rows of each query. The independent scorer hashes those rows, checks the digest and cutoff against the public trace, and reconstructs read text, topic and visible references from those rows. It validates each full observation and its ordered replay in subsequent pre-action history before scoring. Exactly one zero-cost stop must end each policy trace, with the stated reason agreeing with the remaining budget and candidates.

## Metrics and limits

Let $G$ be the held-out opinion's references to eligible records and $R$ the set of distinct reads. Recall is $|R\cap G|/|G|$. Reciprocal rank is $1/k$ for the first hit at position $k$, or zero when a query with at least one positive label has no hit. Each is undefined when $G$ is empty. Rare-reference recall restricts $G$ to historical in-degree at most one and is undefined when that subset is empty. All three metrics are fractions. The pilot reports macro averages over defined queries for each metric and retains undefined results as JSON null.

Only explicit links are counted. Relevant but uncited opinions can receive no credit, and a citation supplies neither a relevance grade nor an endorsement. Aliases are supplied by the fixture author, publication dates have only day precision, prior multipliers are fixed manually, and no real-world conclusion follows from these fixtures. The sequential policy spends its budget whenever eligible unread opinions remain. A stopping criterion based on expected usefulness, richer clocks or versioned text would require additional observations and evaluation.

## Independent GNN reader check

For the source check, set `GNN` to the standalone Generalized Notation Notation checkout at `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. Run `python3 -I bind.py "$GNN"` for the original v1 control and `python3 -I scripts/verify_model.py "$GNN"` for the new domain declaration. Each command authenticates the parser files against the repository pin before loading them. The domain record in `models/domain-reader.json` captures source digest, declared axes, parameter names and connection count. Parsing establishes the declared graph structure. Tests and independent calculations separately exercise the executable semantics.

The linked study model records (`studies/primary/binding.json`, `studies/second/binding.json` and their matching `model.record.json` files) were produced with GNN reader commit `65363ceda82a1ee5e048e307bef96078de625829` (version 2026.12.12). This is a historical record-reader revision, not the current v6.0.0 repository pin `574a43ed25670d52e1e6c0a8418ab25cb2f47041`; its parser subset is not covered by `models/binding.json`. Because those records are frozen in both prospective protocols, re-parsing them under the current pin would change binding and model hashes and require a new dated protocol. They remain documented provenance records rather than first-class checks under the current pin.

## From a binary filter to a retrieval decision

The reference filter updates one fixed state using independent topic observations. The historical model instead ranks a finite set of opinions. Candidate odds multiply a lexical factor, capped incoming links, a court factor and unique witnesses from already disclosed references. Repeated mention by one witness never adds another multiplier. The ranking score includes entropy and need not preserve the order of the odds. The two models share an odds update, with different inputs and meanings.

The [term deletion study](../scripts/model_study.py) replays every distinct retained starter term omission and the intact text at the original three-read budget. Snapshot membership, dates and labels remain fixed. The comparison with random reading is exact because each eligible record has inclusion probability equal to reads divided by pool size. Null rows stay in the evidence but cannot contribute to a mean. The minimum over omissions is computed independently for each policy and query after scoring.

## Optional sensing and the domain experiment

The readings summarize a topic match for a single historical candidate. Their value says nothing about the downstream availability of a second reference or the quality of legal reasoning. The reference emission channel is offered once on either side of its state transition. Each observation has an illustrative base fee of 0.05 nats. A skipped read leaves the belief unchanged at that instant.

[The model](../models/acquisition.gnn.md) extends the [frozen control](../models/reference.gnn.md). Its reader receipt records the graph variables and edges. [The executable solver](../scripts/acquisition.py) evaluates all 6 deterministic policies, including schedules that ignore the first outcome. It checks the optimum against a separate recursion. The input prior and observation parameters come from the source-bound reference record. Each loss combines terminal log loss and read fees in nats. A positive saving measures the value of waiting for information before committing to a second purchase.

| Multiplier | Early fee | Late fee | Fixed loss | Conditional loss | Saving |
|---:|---:|---:|---:|---:|---:|
| 0 | 0.0000 | 0.0000 | 0.306899 | 0.306899 | 0.000000 |
| 0.5 | 0.0250 | 0.0250 | 0.356899 | 0.356899 | 0.000000 |
| 1 | 0.0500 | 0.0500 | 0.406899 | 0.391205 | 0.015694 |
| 2 | 0.1000 | 0.1000 | 0.422709 | 0.422709 | 0.000000 |
| 4 | 0.2000 | 0.2000 | 0.422709 | 0.422709 | 0.000000 |
| 8 | 0.4000 | 0.4000 | 0.422709 | 0.422709 | 0.000000 |

At the base fees the best fixed schedule scored 0.406899 nats and the conditional rule scored 0.391205 nats. The largest reduction on the fee grid was 0.015694 nats at a multiplier of 1. The [branch probabilities and latent-path scores](../evidence/acquisition.json) are reproducible with `python3 scripts/acquisition.py`. Check the regression against the v1 likelihoods in [the reduction test](../tests/test_acquisition.py). The model comparison uses exact enumeration, so the fee grid has no sampling error. Its conclusions depend on the stated channels and prices.
