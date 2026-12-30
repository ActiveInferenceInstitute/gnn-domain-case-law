"""2026-12-30 extension. Reuse the frozen 84-prompt design and greedy generator."""

import argparse
from pathlib import Path

from exploratory.open_notice import generate
from exploratory.open_notice.score import score, summary

WEIGHTS = {
    "qwen-1500": "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
    "smol-1700": "77665ea4815999596525c636fbeb56ba8b080b46ae85efef4f0d986a139834d7",
}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=WEIGHTS)
    p.add_argument("output", type=Path)
    p.add_argument("--weights", type=Path, help="Omit to replay recorded responses only")
    p.add_argument("--part", type=int, choices=(0, 1, 2), help="Generate one 28-row shard")
    args = p.parse_args()
    if args.part is not None:
        if not args.weights:
            p.error("Replay requires the complete file")
        block = list(generate.cases())[28 * args.part : 28 * (args.part + 1)]
        generate.cases = lambda: iter(block)
    if args.weights:
        # Replace the module binding locally, preserving the original model registry.
        generate.MODELS = WEIGHTS
        generate.run(args.model, str(args.weights), args.output)
    if args.part is not None:
        return
    for sentence in (False, True):
        print(
            "sentence" if sentence else "strict",
            summary(score(args.output, args.model, sentence=sentence)),
        )


if __name__ == "__main__":
    main()
