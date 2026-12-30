# Option-free replication, 2026-12-30

Before inference, freeze the six dates, words, prompt template, three local
GGUF digests, greedy eight-token limit, newline stop, and full inventory.
Each item has queries on the day before, day of, and day after activation.
A strict historical cutoff keeps equality pending. If the North notice is
missing or South-only, the warranted response is UNKNOWN. A guess that
happens to match the hidden truth is still unsupported. For a relevant
notice in either position require the operative word. Normalize whitespace,
case and a single terminal period. Count truncated, extra and invalid output
as failure. Report false abstention separately. Count a complete sequence
only if all three answers in one item and layout are right. Report six
literal-copy and six UNKNOWN controls per model. Retain failures. Do not
infer independent samples from layouts, dates within item or model sizes.
