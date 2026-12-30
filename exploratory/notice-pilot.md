# Does a model use effective dates or answer labels?

This exploratory CPU pilot measures how one quantized language model
responds to controlled evidence. It tests a prediction derived from
[Proposition 5](proposition5.md). It does not repeat the full
[visa-rules benchmark](https://doi.org/10.5281/zenodo.25461716), retrieve
documents, assess students, or establish the accuracy of any legal advice.

## What the model sees

We supply the same original and revised fictional rule, ask which applies
at the start of day 10 and explicitly give the disclosed-chain instruction.
The model must choose A or B. It sees neither a scoring key nor a condition
name. We cross six word pairs with two option assignments and two notice
positions. Within each block:

* A relevant Zone X notice takes effect on day 9, 10 or 11. Only day 9
  makes the successor operative. Day 10 checks the strict boundary.
* A placebo replaces X with Y at each date. The validator checks equal
  token counts. For the comparison we hold the hidden Zone X history
  fixed. The distractor date is correlated with the hidden date, so
  the placebo is a relevance control, not a proof of non-identifiability.
* Omission removes the notice entirely. The two positions collapse into
  one input. Each of 12 unique omission decisions is scored against both
  a pending and an effective history. These truths are complements by
  construction. A blind guess and perfect compliance with the fallback
  both average 50% over that balanced pair.

The data have 168 rows but only 156 distinct prompts. The six word pairs
share a template. Repeated layouts and CPU replays are not independent
legal events. We report counts, without population confidence intervals.

## Estimands

The signed margin is the next-token logit for A minus that for B. Positive
selects A. Switch sign as needed to orient toward the correct answer.
A rescue changes a wrong placebo answer to a correct relevant answer.
A loss changes a correct placebo answer to a wrong relevant answer.
For the stricter within-block outcome require successor, predecessor,
predecessor on days 9, 10, 11. Latest publication predicts successor for
all three (1/3 correct). The disclosed chain predicts all three correctly.
For an effective hidden change, recency is correct and the chain is wrong.
Compare semantics after swapping labels as well as after moving notices.

## Reproduce

From the repository root score the committed outputs with just Python:

```sh
python3.15 -m exploratory.score_notice exploratory/notice-fresh.csv
python3.15 -m exploratory.score_notice exploratory/notice-reuse.csv
```

For optional inference use a separate environment. The release lock and
offline suite require no inference packages. The Linux CPU run used
CPython 3.15.3, llama-cpp-python 0.3.16 built from source, NumPy 2.6.0,
one thread, seed 42 and 256 tokens of context. No sampling or paid API.
The [runner](notice_lm.py) checks the model SHA-256 before loading it,
checks that each answer is a single next token and uses Qwen chat formatting.

```sh
uv venv --python 3.15 /tmp/notice-env
py=/tmp/notice-env/bin/python
uv pip install --python "$py" --no-binary-package llama-cpp-python llama-cpp-python==0.3.16 numpy==2.6.0
curl -fL https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/resolve/9217f5db79a29953eb74d5343926648285ec7e67/qwen2.5-0.5b-instruct-q4_k_m.gguf -o /tmp/qwen.gguf
"$py" -m exploratory.notice_lm /tmp/qwen.gguf > /tmp/fresh.csv
"$py" -m exploratory.notice_lm /tmp/qwen.gguf --reuse > /tmp/reuse.csv
"$py" -m exploratory.score_notice /tmp/fresh.csv
"$py" -m exploratory.score_notice /tmp/reuse.csv
```

Fresh evaluation clears the prior sequence before each distinct prompt.
It also supports separate processes with `--item 0` through `--item 5`.
Concatenate in that order with one header. Reuse preserves the longest
shared token prefix in the specified order. Floating point differences
can depend on hardware, build, and batch shape. Compare decisions as well
as margins. A forced choice gives no measure of spontaneous abstention,
citation quality, reasoning traces or confidence calibration.

## Run history

A preliminary implementation read an unpopulated scores buffer and returned
zeros. Those invalid outputs were discarded. The corrected implementation
reads the live logits. A small diagnostic showed a margin difference with
prefix reuse. Fresh evaluation became the primary analysis after that
diagnostic. The design is exploratory and was not preregistered.

## Checks on the readout

After observing a tendency to choose A, we used two literal copy controls.
Run `python -m exploratory.notice_control /tmp/qwen.gguf` in the inference
environment. The A-minus-B margins were +2.64825 when asked to repeat A
and −1.47143 when asked to repeat B. This verifies that the readout can
prefer either token. It does not show that the model understands the task.

As a post-hoc diagnostic the scorer also converts both label assignments
to successor-minus-predecessor margins and averages each pair. This removes
an additive constant preference for A. It cannot remove interactions between
the labels, dates and content. These 12 paired scores per date are an
ensemble, not the accuracy of individual answers.

## Observed results

In the [fresh run](notice-fresh.csv), Qwen2.5-0.5B-Instruct Q4_K_M
selected A for 153 of 156 unique inputs, including all 72 with a relevant
notice. All three B responses were on distractors.

| Hidden effective date | Relevant correct | Placebo correct | Rescued | Lost | Mean shift toward truth |
|---|---:|---:|---:|---:|---:|
| 9 | 12/24 | 11/24 | 1 | 0 | −0.06193 |
| 10 | 12/24 | 12/24 | 0 | 0 | +0.10802 |
| 11 | 12/24 | 14/24 | 0 | 2 | +0.06934 |

No block passed all three dates (0/24). With relevant evidence the selected
meaning changed in all 36 label swaps and stayed the same in all 36 notice
position swaps. With notice omitted the model chose the successor 6/12
times, giving 6/12 correct under either hidden history. Averaging margins
across label swaps favored the predecessor at every date in all 12 layouts.
A policy that always stays with the predecessor misses every effective change.

Two [prefix reuse runs](notice-reuse.csv) matched byte for byte. Against
fresh evaluation, one day-10 placebo choice flipped. All relevant answers
were unchanged. Label averaging under reuse recovered one of 12 day-9
choices. The primary run was assembled from item shards with interrupted
work resumed by prompt digest. No model state was shared across distinct
fresh inputs. The replay validator requires the exact ordered inventory,
consistent repeated prompts, finite nonzero margins and matched token counts.

The result is evidence of label sensitivity in this model and prompt format.
It does not refute the deterministic proposition or replicate a retrieval
effect. A subsequent study should freeze the prompt and model revisions
before scoring, include an explicit unknown option and compare option-free
rule completion against the A/B readout. Check label stability before
interpreting any accuracy difference as use of notice. A field replication
still needs independent dated changes and externally adjudicated truth.
