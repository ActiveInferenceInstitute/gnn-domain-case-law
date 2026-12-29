# Time-locked precedent API

These are checkout-local Python interfaces for the fictional precedent replay, not an installed package. See [Methods](../methods.md) for the study protocol.

## Build a time-locked view

1. [`load_corpus(paths)`](../../src/gnn_precedent/snapshot.py#L114) takes a list of `Path` objects and returns `(opinions_by_id, edges, corpus_sha256)`. It requires `gnn-precedent/corpus-v1` and canonical ISO days. It rejects duplicate IDs, unrecognized courts or topics, publication before decision, and duplicate or self-referential edges, unknown endpoints, and edge dates before a known endpoint publication.
2. [`SnapshotCache().build(opinions, edges, cutoff)`](../../src/gnn_precedent/snapshot.py#L150) validates the ISO cutoff and returns an immutable, hashed `Snapshot`. Only known publication dates strictly before the cutoff qualify; a link is visible only if both endpoints qualify and its known availability date is also strictly before the cutoff. In a held-out replay, use a cutoff on or before the source opinion's decision day; [`simulate`](../../src/gnn_precedent/domain.py#L91) enforces that constraint, not the snapshot builder.
3. Clean the starter text with [`strip_citations(text, aliases)`](../../src/gnn_precedent/snapshot.py#L34), passing a tuple of query-local aliases. Then construct [`View(query_terms, court, cutoff, candidates, reads, reads_left)`](../../src/gnn_precedent/ranking.py#L20). Use the cleaned tuple for `query_terms`, the query court, the same cutoff, and [`snapshot.candidates(query_terms)`](../../src/gnn_precedent/snapshot.py#L97) for the tuple of candidates. Those records contain IDs, titles, courts, dates, lexical overlap and historical incoming-link counts, not opinion text or outgoing links. Start with `reads=()` and a nonnegative integer budget. Give the policy the view, not the snapshot.

## Rank, decide and charge a read

[`rank(policy, view)`](../../src/gnn_precedent/ranking.py#L61) returns a tuple of unread candidate IDs in priority order, even with no reads left. [`choose(policy, view)`](../../src/gnn_precedent/ranking.py#L72) returns a `Decision(kind, candidate, source)`. A `stop` has neither ID and occurs at zero budget or with no unread candidates. A `read` names the top candidate. Only `sequential` can return `follow`, which also names the first prior read that visibly cites the winning candidate.

The supported names are `chronological`, `lexical`, `graph` and `sequential`. An unknown name raises `ValueError` when scoring starts. With no unread candidates, `rank` returns `()` and `choose` returns `Decision("stop")` before checking the name. With unread candidates and zero budget, `rank` still scores them, while `choose` stops immediately. To reject unknown names in every state, check `policy in POLICIES` before calling either function. Import [`POLICIES`](../../src/gnn_precedent/ranking.py) from `gnn_precedent.ranking`.

Only after `read` or `follow`, call [`snapshot.read(candidate)`](../../src/gnn_precedent/snapshot.py#L109) for a `Reading(id, topic, text, references)` with the visible outgoing references. Append it to the history and subtract one from `reads_left`; `stop` costs zero. Neither ranking nor choosing updates the view. [`policy_trace(policy, snapshot, terms, court, cutoff, budget)`](../../src/gnn_precedent/domain.py#L72) runs this loop and returns a dict with `policy`, `events` (pre-action view, decision, cost and any observation), and `terminal` (`budget_exhausted` or `candidates_exhausted`).

## Keep reference labels offline

The policy takes only the public `View`; do not pass it the held-out source ID, full corpus, or evaluator data. [`hidden_truth(source, edges, snapshot)`](../../src/gnn_precedent/evaluate.py#L16) gets the held-out source's references from the full edge list. A reference is eligible if its target is in `snapshot.opinions`; the evaluator does not filter these labels by edge availability date or require the source itself to be visible. The returned `Truth` keeps all source references, the eligible subset, and the eligible rare subset (historical incoming count at most one). After stop, [`outcome(truth, read_order)`](../../src/gnn_precedent/evaluate.py#L23) scores the realized list of read IDs, returning eligibility status, read count, hits, recall, reciprocal rank, and rare recall. Undefined metric values are `None`. `simulate(config_path, seed, execution=None)` returns separate `(public, evaluator)` dictionaries; the evaluator holds labels, outcomes and the frozen snapshot for independent scoring, not for policy input.

## Example: stop with unread opinions

Run this Python source from the repository root using `PYTHONPATH=src python3.14 -B -` (or `python3.15` in place of `python3.14`). It uses only the standard library and checkout code, and reads the synthetic [small configuration](../../fixtures/small.json) and [corpus](../../fixtures/corpus.json) without writing files.

```python
import json
from dataclasses import replace
from pathlib import Path

from gnn_precedent.ranking import View, choose, rank
from gnn_precedent.snapshot import SnapshotCache, load_corpus, strip_citations

path = Path("fixtures/small.json")
config = json.loads(path.read_bytes())
query = next(row for row in config["queries"] if row["id"] == "Q-mooring")
opinions, edges, _ = load_corpus([path.parent / name for name in config["corpora"]])
cutoff = query["cutoff"]
snapshot = SnapshotCache().build(opinions, edges, cutoff)
terms = strip_citations(query["text"], tuple(query["aliases"]))
view = View(terms, opinions[query["source"]].court, cutoff,
            snapshot.candidates(terms), (), config["read_budget"])

assert "FC-06" not in rank("lexical", view)
for _ in range(view.reads_left):
    action = choose("lexical", view)
    assert action.kind == "read" and action.candidate is not None
    view = replace(view, reads=(*view.reads, snapshot.read(action.candidate)),
                   reads_left=view.reads_left - 1)

assert tuple(reading.id for reading in view.reads) == ("FC-01", "FC-04", "FC-05")
remaining = rank("lexical", view)
action = choose("lexical", view)
assert remaining == ("FC-03", "FC-02") and action.kind == "stop"
print(f"{action.kind}; unread: {', '.join(remaining)}")
```

`FC-06` is excluded because it was published on the cutoff day. The example prints `stop; unread: FC-03, FC-02`: the three paid reads exhaust the budget, even though ranking can still order two unread candidates. No evaluator labels are used.
