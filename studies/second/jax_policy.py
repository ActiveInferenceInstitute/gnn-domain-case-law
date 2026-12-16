"""Pure, batched JAX policies. Kernels consume only observations and disclosed parameters."""

from itertools import product

import jax

import jax.numpy as jnp

from jax import lax

jax.config.update("jax_enable_x64", True)

def as_float(x):
    return jnp.asarray(x, dtype=jnp.float64)

def batched(fn, *inputs):
    """Map observations over the seed axis, holding policy settings fixed."""
    values = jax.jit(jax.vmap(fn))(*inputs)
    return jax.device_get(values).tolist()

def case_law(rows, p, proposed):
    # Encode keys only after the domain has applied the strict release gate.
    size = p["scopes"] * p["rules"]
    packed, keys = [], []
    for o in rows:
        rules = o["rules"]
        lookup = {row["key"]: i for i, row in enumerate(rules)}
        if not rules or len(rules) > size or len(rules) != len(lookup):
            raise ValueError("empty, duplicate or oversize rule roster")
        published = [-1] * size
        successors = list(range(size))
        effective = [p["cutoff"]] * size
        for i, row in enumerate(rules):
            if row["published"] >= p["cutoff"]:
                raise ValueError("unreleased rule")
            if row["series"] == o["scope"]:
                published[i] = row["published"]
        if max(published) < 0:
            raise ValueError("missing in-scope authority")
        for edge in o["notices"]:
            if edge["released"] >= p["cutoff"]:
                raise ValueError("unreleased notice")
            i = lookup[edge["previous"]]
            k = lookup[edge["successor"]]
            if (
                rules[i]["series"] != rules[k]["series"]
                or rules[k]["published"] <= rules[i]["published"]
            ):
                raise ValueError("successor must stay in scope and advance publication time")
            successors[i] = k
            effective[i] = edge["effective"]
        packed.append([published, successors, effective])
        keys.append([row["key"] for row in rules])

    def select(record):
        times, targets, starts = record
        if not proposed:
            return jnp.argmax(times)
        first = jnp.argmin(jnp.where(times < 0, p["cutoff"], times))
        return lax.fori_loop(
            0, size, lambda _, i: jnp.where(starts[i] < p["cutoff"], targets[i], i), first
        )

    indices = batched(select, jnp.asarray(packed, dtype=jnp.int64))
    return [{"selected": labels[i]} for i, labels in zip(indices, keys, strict=True)]

KERNELS = {"case-law": case_law}
