"""Primary-study decision policies. Only the GNN observation branch reaches these kernels."""

from itertools import product

import jax

from jax import lax

import jax.numpy as jnp

import numpy as np

jax.config.update("jax_enable_x64", True)

def _batch(fn, *values):
    arrays = jax.jit(jax.vmap(fn))(*(jnp.asarray(v) for v in values))
    return jax.tree.map(lambda v: np.asarray(v).tolist(), arrays)

FAMILIES = (
    (("moor", "berth"), ("filing", "hearing")),
    (("signal", "lantern"), ("map", "boundary")),
    (("lease", "pasture"), ("bridge", "toll")),
    (("mill", "waterwheel"), ("archive", "seal")),
    (("garden", "nursery"), ("rail", "depot")),
    (("harbor", "pilot"), ("treaty", "envoy")),
)

def case_law(rows, p, proposed):
    n = 2 * p["records_per_side"]
    # Pack in reverse lexical order so argmax resolves tied records by name.
    records = np.zeros((len(rows), n, 4), dtype=int)
    names = []
    signal = []
    for i, obs in enumerate(rows):
        query = set(obs["query"])
        negative, positive = FAMILIES[obs["family"]]
        signal.append(len(query.intersection(positive)) - len(query.intersection(negative)))
        docs = sorted(obs["catalogue"], key=lambda record: record["name"], reverse=True)
        names.append([r["name"] for r in docs])
        for j, record in enumerate(docs):
            records[i, j] = (
                1,
                record["side"],
                len(query.intersection(record["words"])),
                record["clue_release"],
            )

    def retrieve(items, initial):
        valid, side, lexical, release = items.T
        quality = p["assumed_accuracy"]

        def choose(carry, _):
            eligible, odds = carry
            if proposed:
                posterior = jnp.where(side == 1, odds, 1.0) / (1 + odds)
                relevance = 0.14 + 0.64 * posterior
                best = jnp.max(jnp.where(eligible, relevance, -1))
                shortlist = eligible & (relevance == best)
            else:
                shortlist = eligible
            index = jnp.argmax(jnp.where(shortlist, lexical, -1))
            allowed = eligible.any()
            after = eligible.at[index].set(False)
            if proposed:
                # Only the opened opinion reveals a clue.
                factor = jnp.where(
                    release[index] == 1, quality / (1 - quality), (1 - quality) / quality
                )
                odds = jnp.where(allowed, odds * factor, odds)
            return (after, odds), jnp.where(allowed, index, -1)

        return lax.scan(
            choose,
            (valid == 1, jnp.exp2(initial.astype(jnp.float64))),
            None,
            length=p["read_budget"],
        )[1]

    choices = _batch(retrieve, records, signal)
    return [
        dict(reads=[names[i][j] for j in sequence if j >= 0]) for i, sequence in enumerate(choices)
    ]

KERNELS = {"case-law": case_law}
