"""Replay time-locked fictional precedent retrieval and write separate traces."""

import argparse
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from gnn_precedent.domain import simulate  # noqa: E402
from gnn_precedent.snapshot import encode  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--seed", type=int, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    destination = args.output
    evaluator = destination.with_suffix(".evaluator.json")
    if evaluator.resolve() == destination.resolve():
        parser.error("Choose distinct public and evaluator output names")

    def git(*args: str) -> str:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True,
        ).stdout.strip()

    public, truth = simulate(
        args.config, args.seed,
        {"revision": git("rev-parse", "HEAD"), "dirty": bool(git("status", "--porcelain"))},
    )
    destination.parent.mkdir(parents=True, exist_ok=True)
    evaluator.write_bytes(encode(truth))
    destination.write_bytes(encode(public))
    print(f"{len(public['queries'])} historical queries written to {destination}")


if __name__ == "__main__":
    main()
