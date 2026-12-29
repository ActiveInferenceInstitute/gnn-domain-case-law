# Inspect a single world

Run `python3.15 examples/trace.py primary` from the root. The default trace uses the stress setting and seed 60000. It exposes a dated catalogue, then releases a clue after each paid open.

In [the sequential implementation](../studies/primary/sequential.py), `observe(world, p)` constructs the initial public view. The evaluator calls `play(world, p, arm)` separately for each arm. Each invocation of `decide` receives an independent copy of the public history so far. The catalogue includes only opinions published strictly before the cutoff and revisions available strictly before that day. The ordered `opened` pairs show the name and clue for each charged read. Citation labels stay with the evaluator.

The `primary-trace/v2` output includes each arm's observation, decision, score and recovery. Each arm's `inputs` is the SHA-256 digest of its own canonical observation transcript. Its `action` digest uses the original decision encoding. Keep the simulator seed and evaluator outputs outside the policy interface.

## Replay the original ledgers

Use `python3.15 examples/trace.py primary --historical` or `python3.15 examples/trace.py second` to compare the original stress row with the corresponding ledger. The frozen primary observation includes the clues of all eligible opinions, including unread ones. Its single shared input hash has a different meaning from the sequential hashes.

The sequential trace is a diagnostic on an existing synthetic world. Registered and native replays still use the frozen implementation. A new prospective result requires a separate dated protocol and draw.
