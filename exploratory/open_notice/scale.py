"""2026-12-30 extension. Reuse the frozen 84-prompt design and greedy generator."""

import argparse
import hashlib
import json
from pathlib import Path
from unittest.mock import patch

from exploratory.open_notice import generate
from exploratory.open_notice.score import score, summary

WEIGHTS = {
    "qwen-1500": "6a1a2eb6d15622bf3c96857206351ba97e1af16c30d7a74ee38970e434e9407e",
    "smol-1700": "77665ea4815999596525c636fbeb56ba8b080b46ae85efef4f0d986a139834d7",
}


def validate_prefix(path, model, records):
    """Reject damaged or mismatched shards before opening them for append."""
    if not path.exists():
        return 0
    data = path.read_text(encoding="utf8")
    lines = data.splitlines()
    if len(lines) > len(records) or (data and not data.endswith("\n")):
        raise ValueError("Invalid receipt length or missing newline")
    for index, line in enumerate(lines):
        key, text = records[index]
        row = json.loads(line)
        expected = [model, key, hashlib.sha256(generate.render(text).encode()).hexdigest()]
        if (
            not isinstance(row, list)
            or len(row) != 6
            or row[:3] != expected
            or type(row[3]) is not int
            or not 0 < row[3] <= 248
            or not isinstance(row[4], str)
            or row[5] not in ("stop", "length")
        ):
            raise ValueError(f"Invalid receipt at row {index + 1}")
    return len(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("model", choices=WEIGHTS)
    p.add_argument("output", type=Path)
    p.add_argument("--weights", type=Path, help="Omit to replay recorded responses only")
    p.add_argument("--part", type=int, choices=(0, 1, 2), help="Generate one 28-row shard")
    args = p.parse_args()
    if args.part is not None and not args.weights:
        p.error("Replay requires the complete file")
    if args.weights:
        records = list(generate.cases())
        if args.part is not None:
            records = records[28 * args.part : 28 * (args.part + 1)]
        validate_prefix(args.output, args.model, records)
        with (
            patch.object(generate, "cases", lambda: iter(records)),
            patch.object(generate, "MODELS", WEIGHTS),
        ):
            generate.run(args.model, str(args.weights), args.output)
        if validate_prefix(args.output, args.model, records) != len(records):
            raise ValueError("Incomplete generation")
    if args.part is not None:
        return
    for sentence in (False, True):
        print(
            "sentence" if sentence else "strict",
            summary(score(args.output, args.model, sentence=sentence)),
        )


if __name__ == "__main__":
    main()
