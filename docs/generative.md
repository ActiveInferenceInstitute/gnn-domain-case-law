# Purchasing historical reads

The v2 study generates fictional archived opinions, versioned text, released links and a suite of time-locked query replays. Run one world with `PYTHONPATH="$PWD/vendor:$PWD" python3.14 -m scripts.generative --seed 1000 --scenario starter_archive`. Run `python3.14 -m unittest discover -s tests -p test_generative.py` with the same module path.

## Reproduction and scope

- The independent unit is the generated query and its matched archive. Development uses seeds 1000–1063, ten eligible opinions and clue accuracy 0.80. Evaluation uses seeds 50000–50127, fourteen eligible opinions and generative clue accuracy 0.72. The policy retains likelihood 0.80 and prior probability 0.55 for the first issue.
- The time-locked projection admits only opinions published strictly before the cutoff and takes their latest earlier text revision. It filters edges by their availability and the publication of both endpoints. BM25 is computed on the resulting text. Clues do not enter the index, and held-out labels do not appear in policy traces.
- A direct open costs two credits, a follow from a previously opened opinion costs one, and stopping costs zero. Both access routes disclose the opinion's clue and allowed outgoing edges. The budget is seven credits in every arm. `historical_bm25` uses static term weighting and the same cheaper-access option. `fixed_purchase` values hits using its prior alone. `adaptive_purchase` updates from the released clues. The latter two buy only on strictly positive expected incremental value. No multistep planning is assumed.
- Scores are four credits per distinct eligible authored citation recovered, minus access credits spent. Secondary loss is the count of eligible references left unopened. An empty reference set contributes a valid net credit score and zero residual misses, while recall remains undefined. Paired standard errors use adaptive-minus-BM25 or adaptive-minus-fixed differences across worlds.
- Lean verifies `version_selection_invariant` for the strict revision cutoff, `disclosed_link_improves_value` for a cheaper access path with equal reward, and `follow_only_interval` for the threshold at which follow buys while direct access ties or loses. Tests exercise a changed future version, action admissibility, inference based on clues already released and the spending and scoring ledger. This model measures recovery of authored citations on fictional corpora and makes no legal or empirical claims.

## Independent microcase recipe

Begin with a uniform binary issue prior and an 80%-accurate signal of issue zero. Bayes gives 0.4 / (0.4 + 0.1) = 0.8, the `issue_probability_after_clue`. For an opinion in group zero, the hit probability is 0.8 × 0.85 + 0.2 × 0.15 = 0.71. Credit four units for a hit and subtract the one-credit follow cost. The `matched_follow_net_credits` value is 1.84.

Publish an opinion before February 2028, give it a revision containing “mooring permit” on February 1 and a replacement mentioning “judgment” on February 15. For a February 15 cutoff, use the February 1 version. Indicator `cutoff_tokens_withheld` is one because no “judgment” token is in the historical text.
