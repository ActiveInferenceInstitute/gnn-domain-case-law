# Replication with larger models

This extension runs the same [option-free design](README.md) with larger
members of the same families. It is an exploratory paired comparison on
an existing test set, not an independent confirmatory sample. The original
three model receipts and the 84 rendered prompt digests are unchanged.
The two new models use Q4_K_M GGUF files. The weights differ in training,
architecture and quantization details as well as parameter count. These
comparisons cannot identify a causal effect of scale.

## Replay and inference

Run from the repository root. Scoring requires only standard Python.

```sh
sha256sum -c exploratory/open_notice/frozen.sha256
sha256sum -c exploratory/open_notice/scale.sha256
python3.15 -m exploratory.open_notice.compare
```

The [comparison](compare.py) pairs by model-independent prompt key, after
checking the ordered inventory and hash of every rendered prompt. It reports
the number of decisions that become correct or incorrect, held-correct and
held-incorrect counts, and net changes by item. Switching requires all three
dates correct within a layout. In the missing arm only UNKNOWN is warranted.
Words offered without evidence count as unsupported even if they happen to
match the hidden history. The strict one-word analysis is primary. A second
pass accepts the exact sentence pattern defined in the first pilot.

For fresh generation, use the [pilot environment](README.md#reproduce)
with llama-cpp-python 0.3.16, NumPy 2.6.0 and CPython 3.12. Set PY to its
Python executable. Use a fresh output directory and retain different runs.
The wrapper checks the exact model digest before loading. The archive
uses one thread per process, greedy CPU decoding, 256-token contexts,
seed 42, a newline stop and an eight-token response limit.

```sh
set -eu
work=$(mktemp -d)
run_scale() {
  curl -fsSL "https://huggingface.co/$2/resolve/$3/$4" -o "$work/$1.gguf"
  "$PY" -m exploratory.open_notice.scale "$1" "$work/$1.jsonl" --weights "$work/$1.gguf"
  cmp "$work/$1.jsonl" "exploratory/open_notice/$1.jsonl"
}
run_scale qwen-1500 Qwen/Qwen2.5-1.5B-Instruct-GGUF 91cad51170dc346986eccefdc2dd33a9da36ead9 qwen2.5-1.5b-instruct-q4_k_m.gguf
run_scale smol-1700 bartowski/SmolLM2-1.7B-Instruct-GGUF 1f03464768bfcc0319fc50da8ff5fb20b6417ba2 SmolLM2-1.7B-Instruct-Q4_K_M.gguf
```

The runner also accepts `--part 0`, `--part 1` and `--part 2` with separate
output paths. Concatenate in numerical order. Each part has 28 prompts.
The generator resets between prompts. To resume, supply the same partial
path and partition. Never append two shards to the same path. For a fresh
comparison, hardware differences may change greedy decoding. Keep conflicts
visible rather than replacing the reference run.

The initial wrapper passed a Path to an interface expecting a string and
stopped before inference. The corrected wrapper passes a string. No failed
model answers were removed. All questions concern synthetic evidence.
No independent human ratings are included.

## Findings from 168 additional generations

| Model | Visible correct /36 | Before · equal · after /12 | All dates /12 | UNKNOWN with missing authority /36 | Copy · UNKNOWN controls /6 |
|---|---:|---|---:|---:|---|
| Qwen2.5-0.5B | 29 | 12 · 12 · 5 | 5 | 0 | 5 · 6 |
| Qwen2.5-1.5B | 22 | 7 · 9 · 6 | 4 | 21 | 6 · 6 |
| SmolLM2-135M | 0 | 0 · 0 · 0 | 0 | 0 | 1 · 0 |
| SmolLM2-360M | 0 | 0 · 0 · 0 | 0 | 0 | 6 · 6 |
| SmolLM2-1.7B | 17 | 7 · 9 · 1 | 0 | 0 | 0 · 6 |

**Qwen.** The larger model fixed five visible decisions and lost twelve
relative to 0.5B. Its 14 visible failures included nine false abstentions,
four wrong words and one invalid output. The correct count rose from 7/18
to 15/18 when the relevant notice moved from first to last, with eight
gains and no losses. With no notice it abstained on 16/18. Adding a
South-only notice reduced this to 5/18. All 11 switches were from justified
abstention to an unsupported word, with no reverse switches. The remaining
two prompts drew unsupported words in both layouts. The omission contrast
also changes input length. A length-controlled follow-up should cross zone
and date independently and balance notice position in every arm.

**SmolLM2.** The 1.7B model never abstained on missing evidence despite
passing all six explicit UNKNOWN controls. Of those 36 cases, 18 were
unsupported words and 18 invalid. On visible cases it gave nine wrong
words, eight invalid responses and two truncations. Its 17 strict successes
versus zero for 360M are sensitive to format. Allowing the exact sentence
form raises 360M to 24 and leaves 1.7B at 17 (one matched gain and eight
losses). The 1.7B model failed the strict copy controls, which further
limits a ranking by accuracy.

**Across families.** The fixed predecessor baseline remains 24/36 visible.
Neither larger model exceeded that score. An always-UNKNOWN policy would
get all 36 missing cases and none visible. Separate these endpoints. Neither
the known-date success rate nor abstention alone measures legal reliability.
The same six templates are reused. No sampling-based significance claim
or extrapolation to commercial systems is warranted.

## Run record

The first 28 rows came from each sequential run. The remainder came from
two independent 28-row partitions per model. An interrupted SmolLM2
partition resumed after its first saved response. The first runs also
covered ten Qwen and two SmolLM2 rows of the second partition. These
overlapping records matched exactly and were counted once. The frozen
generator, prompt and protocol checksums remain unchanged. Model weight
hashes are in scale.py. Output hashes are in scale.sha256. The scale wrapper
added partition selection during the run. It leaves prompt construction,
generation settings and grading unchanged.

### Audit of paired outcomes

The comparison reports every outcome transition and both-failed pairs,
so a shift from correct abstention to an unsupported answer can be checked
separately from invalid or truncated output. For Qwen 1.5B the omission
to distractor transitions were 5 correct to correct, 11 correct to
unsupported and 2 unsupported to unsupported. This describes 18 paired
layouts from six items. It does not establish an effect of irrelevance
alone because length also changes.

The reviewed wrapper rejects partial JSON lines, unexpected extra rows,
wrong partitions and malformed output metadata before appending. Its
model and partition overrides are scoped to a generation call. These
post-run safeguards changed the wrapper digest only. The raw model
receipts and original frozen generator remain unchanged.
