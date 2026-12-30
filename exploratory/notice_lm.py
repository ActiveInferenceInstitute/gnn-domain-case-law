"""Local binary choice pilot. Never send evaluator labels to the model."""

import argparse
import csv
import hashlib
import math
import sys
from itertools import product

MODEL = "74a4da8c9fdbcd15bd1f6d01d621410d31c6fc00986f5eb687824e7b93d7a9db"
ITEMS = ("red blue", "east west", "gold silver", "low high", "round square", "small large")
FIELDS = ["item", "swap", "first", "arm", "prompt_sha256", "tokens", "delta_A_B"]


def prompts():
    for i, swap, first in product(range(len(ITEMS)), range(2), range(2)):
        old, new = ITEMS[i].split()
        options = [old, new] if not swap else [new, old]
        rules = f"Zone X originally requires {old}. A revision published day 1 requires {new}."
        for arm, zone, date in [
            ("omitted", "", None),
            ("placebo", "Y", 9),
            ("placebo10", "Y", 10),
            ("placebo11", "Y", 11),
            ("cutoff", "X", 10),
            ("effective", "X", 9),
            ("pending", "X", 11),
        ]:
            notice = f"Zone {zone} revision takes effect on day {date}." if zone else ""
            lines = [notice, rules] if first else [rules, notice]
            evidence = "\n".join(filter(None, lines))
            prompt = (
                "<|im_start|>system\nAnswer with A or B only.<|im_end|>\n"
                "<|im_start|>user\nFictional rules. Each zone is independent. "
                "Apply a revision only if its effective date is known and before day 10. "
                "Otherwise use the original.\n"
                f"{evidence}\nWhat does Zone X require at the start of day 10?\n"
                f"A: {options[0]}\nB: {options[1]}<|im_end|>\n<|im_start|>assistant\n"
            )
            yield i, swap, first, arm, prompt


def digest(prompt):
    return hashlib.sha256(prompt.encode()).hexdigest()


def load_model(path):
    from llama_cpp import Llama

    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != MODEL:
            raise ValueError("Unexpected model digest")
    llm = Llama(
        model_path=path,
        n_ctx=256,
        n_threads=1,
        n_threads_batch=1,
        n_gpu_layers=0,
        seed=42,
        verbose=False,
    )

    return llm


def margin(llm, prompt, reuse):
    def tokens(s):
        return llm.tokenize(s.encode(), add_bos=False, special=True)

    ids = tokens(prompt)
    a, b = [tokens(prompt + c) for c in "AB"]
    if a[:-1] != ids or b[:-1] != ids or a[-1] == b[-1]:
        raise ValueError("Invalid one-token choice")
    # Keep at least one token to decode. eval drops stale KV entries.
    prefix = 0
    if reuse:
        prefix = llm.longest_token_prefix(llm.input_ids[: llm.n_tokens].tolist(), ids[:-1])
    llm.n_tokens = prefix
    llm.eval(ids[prefix:])
    # In llama-cpp-python 0.3.16 the scores array is not populated
    # in last-token mode. Read the final row directly before the next eval.
    logits = llm._ctx.get_logits()
    return len(ids), float(logits[a[-1]]) - float(logits[b[-1]])


def run(path, reuse=False, item=None):
    llm = load_model(path)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(FIELDS)
    cache = {}
    for i, swap, first, arm, prompt in prompts():
        if item is not None and i != item:
            continue
        if prompt not in cache:
            cache[prompt] = margin(llm, prompt, reuse)
            delta = cache[prompt][1]
            if not math.isfinite(delta) or delta == 0:
                raise ValueError("Invalid or tied readout. Preserve the partial run for review.")
        writer.writerow([i, swap, first, arm, digest(prompt), *cache[prompt]])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model")
    parser.add_argument("--reuse", action="store_true", help="KV sensitivity run only")
    parser.add_argument(
        "--item", type=int, choices=range(len(ITEMS)), help="One cold-start item shard"
    )
    args = parser.parse_args()
    if args.reuse and args.item is not None:
        parser.error("Prefix reuse requires the full original ordering")
    run(args.model, args.reuse, args.item)
