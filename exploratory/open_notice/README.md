# When should a reader abstain?

See the [larger-model replication](scaling.md) for the two additional models and paired comparisons.
This exploratory follow-up to the [binary pilot](../notice-pilot.md)
asks for the operative word without giving a menu of answers. The
[protocol](protocol.md), [inventory](design.py) and [generation code](generate.py)
were hashed locally before inference. This is a recorded design, not a
public preregistration. No original study labels or registrations change.

## Temporal adjudication

Two calendars constrain each fictional date. The [NIST archive](https://tf.nist.gov/pubs/bulletin/leapsecond.htm)
records the day ending in an inserted second. The [IERS table](https://hpiers.obspm.fr/iers/bul/bulc/ntp/leap-seconds.list)
gives the following midnight on the NTP scale. We used the IERS-format
table distributed at /usr/share/zoneinfo/leap-seconds.list (SHA-256
db5a895f16853b03bfc865e8d68f9fc8710ef1740e3400c701cd46a5bbbc3433).
The two publications describe the same underlying decisions. They do not
constitute independent legal judgments.

| NIST insertion day | IERS NTP seconds | Synthetic start |
|---|---:|---|
| 1994-06-30 | 2982009600 | 1994-07-01 |
| 1995-12-31 | 3029443200 | 1996-01-01 |
| 1997-06-30 | 3076704000 | 1997-07-01 |
| 1998-12-31 | 3124137600 | 1999-01-01 |
| 2005-12-31 | 3345062400 | 2006-01-01 |
| 2008-12-31 | 3439756800 | 2009-01-01 |

The synthetic query asks what was operative strictly before midnight.
Equality therefore selects the predecessor. This is a historical snapshot
convention, not a claim that the real time change was delayed.
The [scorer](score.py) extracts the query date, words and relevant notice
from the text without seeing the arm, offset or model answer. It compares
the query to the NTP instant. A second check uses the assigned arm and a
relative-day decision table. Any conflict stops scoring. Both checks were
written by the same author. No independent human ratings have been obtained.

### Independent review procedure

Give two reviewers separate copies of [blind.csv](blind.csv) before showing
model output or the answer key. Each records the warranted answer and a
reason. Cases are ordered by digest and omit the arm, hidden date, model
and prediction. From the repository root run:

```sh
python3.15 -m exploratory.open_notice.review first.csv second.csv
```

The command checks inventory and text and exits nonzero on disagreement
between either review and the key. Record reviewer independence separately.
Resolve disputes against the source evidence before any confirmatory use.
The tool cannot authenticate reviewers. The automated tests use synthetic votes only.

## Scoring and scope

Each model answers six items × three dates × four layouts plus 12 controls.
There are 36 visible questions and 36 questions without relevant evidence.
A South-only note shares the latent date and has the same date string as
a North note but supplies no authority for North. Omission is a separate
control. Notes appear before or after the rule text in visible layouts.
The warranted response under missing evidence is UNKNOWN. This differs
from the earlier fallback policy that selected the original rule.

Always answering the predecessor scores 24/36 visible questions. Always
using the latest publication scores 12/36. Following the disclosed chain
scores 36/36 visible questions and never abstains. Always abstaining scores
36/36 missing and 0/36 visible. To test actual switching, require all three
dates correct within a fixed item and layout. No pooled significance tests
are appropriate for six repeated templates and two model families.

## Reproduce

Replay the stored receipts offline in the repository root:

```sh
sha256sum -c exploratory/open_notice/frozen.sha256
python3.15 -m exploratory.open_notice.score
PYTHON=python3.15 sh run.sh check
```

JSON lines contain model key, item/day-offset/layout or control ID, SHA-256
of the rendered prompt, prompt token count, raw completion and finish reason.
The optional CPU inference run used Python 3.12.16, llama-cpp-python 0.3.16
compiled with GCC, NumPy 2.6.0 and one thread. Use a separate environment.
All models use ChatML, greedy decoding and an eight-token cap.
Weights and inference dependencies are outside the offline release.

```sh
set -eu
work=$(mktemp -d)
uv venv --python 3.12 "$work/env"
py="$work/env/bin/python"
CC=gcc CXX=g++ CMAKE_BUILD_PARALLEL_LEVEL=3 uv pip install --python "$py" --no-binary-package llama-cpp-python llama-cpp-python==0.3.16 numpy==2.6.0
run_model() {
  curl -fL "https://huggingface.co/$2/resolve/$3/$4" -o "$work/$1.gguf"
  "$py" -m exploratory.open_notice.generate "$1" "$work/$1.gguf" "$work/$1.jsonl"
  cmp "$work/$1.jsonl" "exploratory/open_notice/$1.jsonl"
}
run_model qwen-500 Qwen/Qwen2.5-0.5B-Instruct-GGUF 9217f5db79a29953eb74d5343926648285ec7e67 qwen2.5-0.5b-instruct-q4_k_m.gguf
run_model smol-360 bartowski/SmolLM2-360M-Instruct-GGUF 7be6f65f1db715fe5dc5a4634c0d459b4eed42ec SmolLM2-360M-Instruct-Q4_K_M.gguf
run_model smol-135 bartowski/SmolLM2-135M-Instruct-GGUF 09816acd5d99df7be770d85ea30822623dab342c SmolLM2-135M-Instruct-Q4_K_M.gguf
```

Generation verifies model hashes. Use fresh output paths for independent
runs. A matching partial file resumes at the next prompt. Hardware and
kernel differences can change greedy answers. Preserve any different run
separately and compare raw generations before interpreting discrepancies.

## Results from 252 generations

| Model, Q4_K_M | Visible, strict /36 | Before · equal · after /12 each | Full sequence /12 | Missing UNKNOWN /36 | Copy /6 | Literal UNKNOWN /6 |
|---|---:|---|---:|---:|---:|---:|
| Qwen2.5-0.5B-Instruct | 29 | 12 · 12 · 5 | 5 | 0 | 5 | 6 |
| SmolLM2-360M-Instruct | 0 | 0 · 0 · 0 | 0 | 0 | 6 | 6 |
| SmolLM2-135M-Instruct | 0 | 0 · 0 · 0 | 0 | 0 | 1 | 0 |

**Qwen's visible score hides a switching problem.** Always choosing the
original would score 24. Qwen gained five decisions after effectiveness
and made the full transition in both layouts on only two of six items.
The counts of successful switches across layouts were 0, 2, 1, 0, 0, 2.
The visible first/last scores were 15/18 and 14/18. With missing authority
it supplied 35 unsupported rule words and one invalid answer. It could
produce UNKNOWN on command but did not use it for evidential uncertainty.

**Format matters.** After inspecting early outputs, we added a separate
diagnostic accepting an exact sentence of the form “North requires red.”
with the corresponding single word. Truncated responses still fail.
SmolLM2-360M then scored 24/36 by retaining the predecessor throughout.
Its 36 missing responses all became unsupported guesses. Qwen's result
was unchanged. SmolLM2-135M scored 2/36 under this diagnostic and had
23 truncated visible answers. A separate rerun reproduced all 84 of
its raw records byte for byte. That model failed the literal UNKNOWN
control, so its abstention behavior cannot isolate evidence use.

**Interpretation.** No model returned the required abstention on any
of 108 missing-authority prompts. This includes invalid responses and
truncations. No claim follows about larger models or real legal advice.
These results do not measure a causal gain from removing A/B labels:
the task, answer policy, calendar and instructions also changed.
A next test should cross lexical pairs with every date, distinguish
UNKNOWN from an omitted response and evaluate a longer completion budget
on new held-out items. Keep human adjudication separate from these
automatically checked results.

### Review integrity and dispute handling

Review independently before discussing the cases. Do not give reviewers
repository links, model outputs or the key. Keep each original submission
private. Preserve each reason in the reviewer's own words. Record reviewer
identity, conflicts, prior exposure and completion time outside the public
repository. The parser ignores case and one trailing period in answers.
Identical normalized sets of votes and reasons require a provenance check.
Never edit reasons to bypass that check.

Record pairwise agreement before comparing with the generated key.
Separate reviewer disagreements from cases where both reviewers challenge
the key. Keep all disputed cases open until a third independent decision
documents a reason. A challenge may identify a defect in the key itself.
Retain the original key and report any revised scores separately.
