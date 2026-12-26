"""Run shared protocol checks in a subprocess with the integrated Execute import."""

import hashlib, json, os, shutil, subprocess, sys, tempfile, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class PublicRound(unittest.TestCase):
    def run_command(self, *args, ok=True):
        p = subprocess.run(
            args,
            cwd=ROOT,
            text=True,
            capture_output=True,
            env={
                **os.environ,
                "PYTHON": sys.executable,
                "PYTHONPATH": "public_core:vendor:.",
                "PYTHONDONTWRITEBYTECODE": "1",
            },
        )
        self.assertEqual(p.returncode == 0, ok, p.stderr[-550:])
        return p.stdout

    def test_reference(self):
        out = self.run_command(
            sys.executable, "-B", "-m", "unittest", "gnn_round.test_round"
        )
        self.assertEqual(out, "")

    def test_native_records(self):
        out = self.run_command("sh", "run.sh", "round", "nativecheck", "--all")
        self.assertEqual(
            [json.loads(s)["verified"] for s in out.splitlines()], [True, True]
        )

    def test_explicit_sample(self):
        self.run_command("sh", "run.sh", "inference", "primary", ok=False)
        values = [
            json.loads(
                self.run_command("sh", "run.sh", "inference", "primary", "--sample", s)
            )
            for s in ["registered", "historical", "validation"]
        ]
        self.assertEqual(len({r["ledger"] for r in values}), 3)

    def test_intervention(self):
        out = self.run_command("sh", "run.sh", "round", "smoke", "--all")
        self.assertTrue(
            all(json.loads(line)["development"] for line in out.splitlines())
        )

    def test_kernel_bindings(self):
        for key in ("primary", "second"):
            x = json.loads((ROOT / "evidence" / f"jax-{key}.json").read_bytes())
            self.assertEqual(
                x["kernel"],
                hashlib.sha256(
                    (ROOT / "studies" / key / "jax_policy.py").read_bytes()
                ).hexdigest(),
            )

    def test_public_summary_matches_ledgers(self):
        summary = json.loads((ROOT / "evidence/public-summary.json").read_bytes())
        derived = {"studies": {}}
        for key in ("primary", "second"):
            ledger = json.loads((ROOT / f"evidence/public-{key}.json").read_bytes())
            derived["studies"][key] = {
                **{
                    field: ledger[field]
                    for field in (
                        "study",
                        "labels",
                        "protocol",
                        "schema",
                        "shift",
                        "restoration",
                    )
                },
                "phases": {
                    phase: entry["summary"] for phase, entry in ledger["phases"].items()
                },
            }
        self.assertEqual(summary, derived)

    def test_validation_summary_matches_ledgers(self):
        summary = json.loads((ROOT / "evidence/validation-summary.json").read_bytes())
        derived = {}
        for key in ("primary", "second"):
            raw = (ROOT / f"evidence/validation-{key}.json").read_bytes()
            ledger = json.loads(raw)
            derived[key] = {
                "ledger_sha256": hashlib.sha256(raw).hexdigest(),
                "phases": {
                    phase: entry["summary"] for phase, entry in ledger["phases"].items()
                },
                "shift": ledger["shift"],
                "study": ledger["study"],
            }
        self.assertEqual(summary, derived)

    def test_ancestry_rejects_nonancestor_commit(self):
        git_env = {
            **{key: value for key, value in os.environ.items() if not key.startswith("GIT_")},
            "GIT_CONFIG_GLOBAL": os.devnull,
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_CONFIG_COUNT": "1",
            "GIT_CONFIG_KEY_0": "core.excludesFile",
            "GIT_CONFIG_VALUE_0": os.devnull,
            "GIT_AUTHOR_NAME": "Test",
            "GIT_AUTHOR_EMAIL": "test@example.com",
            "GIT_COMMITTER_NAME": "Test",
            "GIT_COMMITTER_EMAIL": "test@example.com",
        }
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def git(*args):
                return subprocess.run(
                    [
                        "git",
                        "-C",
                        str(root),
                        "-c",
                        "commit.gpgsign=false",
                        "-c",
                        "core.autocrlf=false",
                        *args,
                    ],
                    check=True,
                    text=True,
                    capture_output=True,
                    env=git_env,
                ).stdout.strip()

            ignore = shutil.ignore_patterns("__pycache__", "*.pyc")
            for rel in ("public_core", "src", "settings", "studies/primary"):
                shutil.copytree(ROOT / rel, root / rel, ignore=ignore)
            for rel in (
                "domain.json",
                "round.lock.json",
                "methods.lock.json",
                "run.sh",
                "scripts/generative.py",
                "docs/registration.md",
            ):
                target = root / rel
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / rel, target)
            draw_path = root / "studies/primary/public-draw.json"
            draw = json.loads(draw_path.read_bytes())
            draw_path.unlink()
            git("init", "--object-format=sha1", "-q")
            git("add", "-A")
            git("commit", "-q", "-m", "preregister")
            draw["commit"] = git("rev-parse", "HEAD")
            draw_path.write_text(json.dumps(draw, sort_keys=True) + "\n")
            git("add", "studies/primary/public-draw.json")
            git("commit", "-q", "-m", "draw")
            env = {
                **git_env,
                "PYTHONPATH": os.pathsep.join(
                    [str(ROOT / "public_core"), str(ROOT / "vendor")]
                ),
                "PYTHONDONTWRITEBYTECODE": "1",
            }

            def ancestry():
                return subprocess.run(
                    [sys.executable, "-m", "gnn_round", "ancestry", "--key", "primary"],
                    cwd=root,
                    env=env,
                    text=True,
                    capture_output=True,
                )

            ok = ancestry()
            self.assertEqual(ok.returncode, 0, ok.stderr[-550:])
            self.assertEqual(json.loads(ok.stdout), {"labels": 512})
            tree = git("rev-parse", draw["commit"] + "^{tree}")
            draw["commit"] = git("commit-tree", tree, "-m", "unrelated")
            draw_path.write_text(json.dumps(draw, sort_keys=True) + "\n")
            rejected = ancestry()
            self.assertNotEqual(rejected.returncode, 0)
            self.assertIn("merge-base", rejected.stderr)
