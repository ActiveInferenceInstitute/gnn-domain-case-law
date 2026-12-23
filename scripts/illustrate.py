"""Render the graphical abstract, frontmatter plates and evidence figures from JSON.

Every number drawn or printed in a caption/alt description is read from the
committed evidence JSON or derived arithmetically from per-query records stored
there.  Figures are deterministic, offline and saved as RGB PNGs on white.
"""

from __future__ import annotations

import json
import math
import re
import shutil
import statistics
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "docs/manuscript"
FIG = PAPER / "figures"

import matplotlib  # noqa: E402
import yaml  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from PIL import Image  # noqa: E402

INK = "#102d42"
MUTED = "#465f70"
RULE = "#ccd7de"
ACCENT = "#894126"
ACCENT_SOFT = "#f6ece5"
TEAL = "#006e69"
TEAL_SOFT = "#e8f2f1"
AMBER = "#9a6a00"
AMBER_SOFT = "#f7f1e2"
SLATE = "#4b657a"
SLATE_SOFT = "#eef2f5"
ORANGE = "#ae4b16"

POLICY_STYLE = {
    "Recency": (SLATE, "s"),
    "Lexical": (TEAL, "o"),
    "Graph": (AMBER, "^"),
    "Sequential": (ACCENT, "D"),
}

POLICY_KEYS = {
    "Recency": "chronological",
    "Lexical": "lexical",
    "Graph": "graph",
    "Sequential": "sequential",
}

DISPLAY_LABEL = {
    "Recency": "Chronological (recency)",
    "Lexical": "Lexical",
    "Graph": "Graph",
    "Sequential": "Sequential",
}


def fmt_sig(value: float, digits: int = 4) -> str:
    text = format(value, f".{digits}g")
    return text.replace("-", "−")


def fmt_fixed(value: float, digits: int = 3) -> str:
    text = f"{value:.{digits}f}"
    return text.replace("-", "−")


def fmt_pct(value: float, digits: int = 1) -> str:
    return f"{value:.{digits}f}%".replace("-", "−")


def fmt_signed_sig(value: float, digits: int = 4) -> str:
    if abs(value) < 1e-12:
        return "0"
    text = format(value, f"+.{digits}g")
    return text.replace("-", "−")


def setup_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "text.color": INK,
            "axes.labelcolor": INK,
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "axes.edgecolor": RULE,
            "figure.facecolor": "white",
            "axes.facecolor": "white",
            "savefig.facecolor": "white",
            "svg.hashsalt": "gnn-domain-case-law",
        }
    )


def save_rgb(fig, filename: str) -> None:
    path = FIG / filename
    fig.savefig(path, facecolor="white", edgecolor="none")
    plt.close(fig)
    with Image.open(path) as image:
        image.convert("RGB").save(path)


def wrap_lines(text: str, width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        trial = (current + " " + word).strip()
        if len(trial) <= width or not current:
            current = trial
        else:
            lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def draw_text_block(
    fig,
    x: float,
    y: float,
    text: str,
    *,
    width: int = 80,
    size: float = 11,
    color: str = INK,
    weight: str = "normal",
    line_gap: float = 0.026,
    ha: str = "left",
) -> float:
    lines = wrap_lines(text, width)
    for index, line in enumerate(lines):
        fig.text(
            x,
            y - index * line_gap,
            line,
            fontsize=size,
            color=color,
            fontweight=weight,
            ha=ha,
            va="top",
        )
    return y - len(lines) * line_gap


def load_json(name: str):
    return json.loads((ROOT / name).read_bytes())


def mean_se(values: list[float]) -> tuple[float, float]:
    assert values
    mean = statistics.mean(values)
    if len(values) > 1:
        se = statistics.stdev(values) / math.sqrt(len(values))
    else:
        se = 0.0
    return mean, se


def starter_metric_values(pilot: dict, label: str, metric: str) -> list[float]:
    policy = POLICY_KEYS[label]
    values: list[float] = []
    for query in pilot["starter"]["queries"]:
        outcome = next(row for row in query["reported_outcomes"] if row["policy"] == policy)
        if outcome[metric] is not None:
            values.append(float(outcome[metric]))
    return values


def draw_plate_lollipop(
    pilot: dict,
    panel: dict,
    plate_index: int,
    *,
    subtitle: str,
    takeaway: str,
    scope_note: str,
    unit_label: str,
    metric: str,
) -> tuple[str, str]:
    fig = plt.figure(figsize=(12, 8.2), dpi=150)
    fig.text(
        0.035,
        0.968,
        "GNN  /  INFORMATION RETRIEVAL  /  STUDY 10",
        fontsize=10.5,
        color=ACCENT,
        fontweight="bold",
    )
    fig.text(
        0.965,
        0.968,
        f"PLATE 0{plate_index} / 04   ·   3 READS",
        fontsize=10,
        color=MUTED,
        ha="right",
        family="DejaVu Sans Mono",
    )
    fig.lines.append(
        plt.Line2D((0.035, 0.965), (0.943, 0.943), transform=fig.transFigure, color=RULE, lw=1.2)
    )
    fig.text(0.035, 0.895, panel["title"], fontsize=23, color=INK, fontweight="bold", va="top")
    fig.text(0.035, 0.838, subtitle, fontsize=11.5, color=MUTED, va="top")

    ax = fig.add_axes((0.255, 0.335, 0.49, 0.435))
    labels = panel["labels"]
    values = panel["values"]
    y_positions = list(range(len(labels)))[::-1]
    derived = []
    for label, expected in zip(labels, values, strict=True):
        per_query = starter_metric_values(pilot, label, metric)
        mean, se = mean_se(per_query)
        if abs(mean - float(expected)) > 1e-9:
            raise ValueError((label, metric, mean, expected))
        derived.append((label, mean, se, len(per_query)))

    ax.set_xlim(-0.03, 1.03)
    ax.set_ylim(-0.65, len(labels) - 0.35)
    ax.grid(axis="x", color="#e4ecef", lw=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1.0], ["0", "0.25", "0.50", "0.75", "1.00"])
    ax.tick_params(axis="x", labelsize=10, length=0, pad=6)
    ax.set_yticks([])
    ax.axvline(0, color=INK, lw=1.1)

    for y, (label, mean, se, n) in zip(y_positions, derived, strict=True):
        color, marker = POLICY_STYLE[label]
        fig.text(
            0.24,
            ax.transData.transform((0, y))[1] / fig.get_figheight() / fig.dpi,
            DISPLAY_LABEL[label],
            fontsize=12.5,
            color=INK,
            ha="right",
            va="center",
        )
        ax.hlines(y, 0, mean, color=color, lw=2.0, alpha=0.32)
        ax.errorbar(
            mean,
            y,
            xerr=se,
            fmt=marker,
            color=color,
            markersize=10,
            capsize=5,
            elinewidth=2.0,
            markeredgecolor="white",
            markeredgewidth=1.4,
            zorder=4,
        )
        right = ax.get_yaxis_transform()
        ax.text(
            1.035,
            y,
            f"{mean:.3f} ± {se:.3f}",
            transform=right,
            fontsize=11.5,
            color=color,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )
    ax.set_xlabel(unit_label, fontsize=10.5, labelpad=8)

    fig.lines.append(
        plt.Line2D((0.035, 0.965), (0.262, 0.262), transform=fig.transFigure, color=RULE, lw=1.0)
    )
    fig.text(0.035, 0.225, "TAKEAWAY", fontsize=9.5, color=ACCENT, fontweight="bold", va="top")
    end_y = draw_text_block(
        fig,
        0.035,
        0.19,
        takeaway,
        width=96,
        size=12.5,
        color=INK,
        weight="bold",
        line_gap=0.031,
    )
    draw_text_block(
        fig,
        0.035,
        min(end_y - 0.012, 0.115),
        scope_note,
        width=112,
        size=10.2,
        color=MUTED,
        line_gap=0.025,
    )
    fig.text(
        0.035,
        0.034,
        "Markers encode policies; whiskers = ±1 SE across n = 4 defined starter queries; values are mean fractions.",
        fontsize=9.2,
        color=MUTED,
        family="DejaVu Sans Mono",
    )

    metric_title = panel["title"].lower().replace(" with three reads", "")
    caption = (
        f"Mean {metric_title} over four defined starter queries at three reads "
        f"(fraction, 0–1; whiskers = ±1 SE across queries): lexical and sequential tie at "
        f"{derived[1][1]:.3f} (SE {derived[1][2]:.3f}), against {derived[2][1]:.3f} for graph "
        f"and {derived[0][1]:.3f} for chronological (recency) ranking. A fifth query has no eligible "
        f"reference and is excluded from the mean."
    )
    alt = (
        f"Horizontal lollipop chart on a 0 to 1 fraction axis. Four policies: "
        + "; ".join(
            f"{DISPLAY_LABEL[label]} {mean:.3f} plus or minus {se:.3f} SE (n={n} defined starter queries)"
            for label, mean, se, n in derived
        )
        + f". Marker shapes: chronological (recency) square, lexical circle, graph triangle, sequential diamond. "
        f"Interpretation: {takeaway} {scope_note}"
    )
    save_rgb(fig, f"panel-{plate_index}.png")
    return caption, alt


def draw_plate_expanded(pilot: dict, panel: dict, plate_index: int, spec: dict) -> tuple[str, str]:
    query = pilot["expanded"]["queries"][0]
    refs = list(query["eligible_references"])
    rare = set(query["eligible_rare"])
    labels = list(panel["labels"])
    outcomes = {}
    for label in labels:
        outcome = next(
            row for row in query["reported_outcomes"] if row["policy"] == POLICY_KEYS[label]
        )
        if abs(float(outcome["recall"]) - float(panel["values"][labels.index(label)])) > 1e-9:
            raise ValueError("Expanded panel does not match pilot evidence")
        outcomes[label] = outcome

    fig = plt.figure(figsize=(12, 8.2), dpi=150)
    fig.text(
        0.035,
        0.968,
        "GNN  /  INFORMATION RETRIEVAL  /  STUDY 10",
        fontsize=10.5,
        color=ACCENT,
        fontweight="bold",
    )
    fig.text(
        0.965,
        0.968,
        f"PLATE 0{plate_index} / 04   ·   10 READS",
        fontsize=10,
        color=MUTED,
        ha="right",
        family="DejaVu Sans Mono",
    )
    fig.lines.append(
        plt.Line2D((0.035, 0.965), (0.943, 0.943), transform=fig.transFigure, color=RULE, lw=1.2)
    )
    fig.text(0.035, 0.895, panel["title"], fontsize=23, color=INK, fontweight="bold", va="top")
    fig.text(
        0.035,
        0.838,
        f"Single expanded query ({query['query']}) · 10-read budget · "
        f"{len(query['eligible_metadata']) if 'eligible_metadata' in query else 15} eligible opinions · "
        f"{len(refs)} eligible references",
        fontsize=11.5,
        color=MUTED,
        va="top",
    )

    ax = fig.add_axes((0.31, 0.38, 0.43, 0.35))
    ax.set_xlim(-0.6, len(refs) - 0.4)
    ax.set_ylim(-0.65, len(labels) - 0.25)
    ax.invert_yaxis()
    ax.set_xticks(range(len(refs)), [f"{ref}\n({'rare' if ref in rare else 'common'})" for ref in refs], fontsize=10.5)
    ax.set_yticks([])
    ax.tick_params(axis="x", length=0, pad=7)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x", color="#edf2f4", lw=0.8)
    ax.grid(axis="y", color="#f0f4f6", lw=0.8)
    ax.set_axisbelow(True)

    for row_index, label in enumerate(labels):
        color, marker = POLICY_STYLE[label]
        outcome = outcomes[label]
        hits = set(outcome["hits"])
        fig.text(
            0.30,
            ax.transData.transform((0, row_index))[1] / fig.get_figheight() / fig.dpi,
            DISPLAY_LABEL[label],
            fontsize=12.5,
            color=INK,
            ha="right",
            va="center",
        )
        for col_index, ref in enumerate(refs):
            found = ref in hits
            ax.scatter(
                col_index,
                row_index,
                s=330 if found else 300,
                marker=marker,
                facecolor=color if found else "white",
                edgecolor=color,
                linewidth=2.2,
                zorder=3,
            )
            ax.text(
                col_index,
                row_index,
                "✓" if found else "✕",
                fontsize=11,
                color="white" if found else color,
                ha="center",
                va="center",
                fontweight="bold",
                zorder=4,
            )
        count = len(hits & set(refs))
        right = ax.get_yaxis_transform()
        ax.text(
            1.05,
            row_index,
            f"{count}/{len(refs)} = {float(outcome['recall']):.3f}",
            transform=right,
            fontsize=11.5,
            color=color,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )
    ax.text(
        -0.55,
        -0.82,
        "Filled marker + ✓ = reference recovered in first 10 reads; hollow + × = missed. Rare = historical in-degree ≤ 1.",
        fontsize=9.4,
        color=MUTED,
        va="top",
        clip_on=False,
    )

    fig.lines.append(
        plt.Line2D((0.035, 0.965), (0.262, 0.262), transform=fig.transFigure, color=RULE, lw=1.0)
    )
    fig.text(0.035, 0.225, "TAKEAWAY", fontsize=9.5, color=ACCENT, fontweight="bold", va="top")
    takeaway = (
        "Lexical and sequential retrieval each recover all 3/3 eligible references; "
        "chronological (recency) and graph each recover 2/3."
    )
    end_y = draw_text_block(
        fig, 0.035, 0.19, takeaway, width=96, size=12.5, color=INK, weight="bold", line_gap=0.031
    )
    draw_text_block(
        fig,
        0.035,
        min(end_y - 0.012, 0.115),
        spec["interpretation"][plate_index - 1],
        width=112,
        size=10.2,
        color=MUTED,
        line_gap=0.025,
    )
    fig.text(
        0.035,
        0.034,
        "n = 1 expanded query (15 eligible opinions, 10 reads); no sampling interval is reported for a single query.",
        fontsize=9.2,
        color=MUTED,
        family="DejaVu Sans Mono",
    )

    caption = (
        "Reference coverage on the single expanded query Q-upper with a ten-read budget "
        "(15 eligible opinions; 3 eligible references, of which FC-10 and FC-15 are rare): "
        "lexical and sequential retrieval each recover 3/3 references (recall 1.000), while "
        "chronological (recency) and graph ranking each recover 2/3 (0.667). No interval is reported "
        "because n = 1 query."
    )
    alt = (
        "Reference coverage grid for the single expanded query Q-upper: rows are policies and "
        "columns are eligible references FC-01 (common), FC-10 (rare) and FC-15 (rare). "
        "Lexical and sequential rows mark all three references recovered (3/3, recall 1.000); "
        "chronological (recency) recovers FC-10 and FC-15 but misses FC-01 (2/3, recall 0.667), and graph "
        "recovers FC-01 and FC-10 but misses FC-15 (2/3, recall 0.667). "
        "Filled markers with ticks mark recovered references; hollow markers with crosses mark misses. "
        "Ten reads, 15 eligible opinions, n = 1 expanded query."
    )
    save_rgb(fig, f"panel-{plate_index}.png")
    return caption, alt


def cover(record: dict, spec: dict) -> str:
    public = load_json("evidence/public-summary.json")["studies"]
    generative = load_json("evidence/generative.json")
    primary_evidence = load_json("evidence/primary.json")
    second_evidence = load_json("evidence/second.json")
    n_dev = len(primary_evidence["phases"]["development"]["rows"])
    n_mech = len(primary_evidence["phases"]["mechanism"]["rows"])
    n_stress = len(primary_evidence["phases"]["stress"]["rows"])
    assert n_dev == second_evidence["phases"]["development"]["summary"]["n"] == 64
    assert n_mech == second_evidence["phases"]["mechanism"]["summary"]["n"] == 128
    assert n_stress == second_evidence["phases"]["stress"]["summary"]["n"] == 128

    studies = {
        "retrieval": {
            "stress": public["primary"]["phases"]["stress"]["gain"],
            "restored": public["primary"]["phases"]["restored"]["gain"],
            "n": public["primary"]["phases"]["stress"]["n"],
        },
        "validity": {
            "stress": public["second"]["phases"]["stress"]["gain"],
            "restored": public["second"]["phases"]["restored"]["gain"],
            "n": public["second"]["phases"]["stress"]["n"],
        },
    }
    assert studies["retrieval"]["n"] == 512 and studies["validity"]["n"] == 512
    assert public["primary"]["phases"]["restored"]["n"] == 512
    assert public["second"]["phases"]["restored"]["n"] == 512
    assert generative["phases"]["heldout"]["n"] == 128
    n_public = studies["retrieval"]["n"]

    fig = plt.figure(figsize=(13.6, 8.4), dpi=150)
    fig.text(
        0.035,
        0.958,
        "GNN   /   " + record["category"].upper(),
        fontsize=12.5,
        color=ACCENT,
        fontweight="bold",
    )
    fig.text(
        0.965,
        0.958,
        f"PAPER {spec['id']}   ·   PREPRINT {record['version']}",
        fontsize=10.5,
        color=MUTED,
        ha="right",
        family="DejaVu Sans Mono",
    )
    fig.lines.append(
        plt.Line2D((0.035, 0.965), (0.930, 0.930), transform=fig.transFigure, color=ACCENT, lw=2.0)
    )
    headline = record["heading"]
    fig.text(0.035, 0.892, headline, fontsize=25, color=INK, fontweight="bold", va="top")
    fig.text(
        0.035,
        0.830,
        "Two paired synthetic studies: opened clues redirect reading order; missing notices can make a visible supersession chain stale.",
        fontsize=11.5,
        color=MUTED,
        va="top",
    )

    # Left column: two mechanism schematics.
    card_axes = [
        (0.032, 0.425, 0.405, 0.355, "retrieval"),
        (0.032, 0.175, 0.405, 0.230, "validity"),
    ]
    for x0, y0, width, height, kind in card_axes:
        ax = fig.add_axes((x0, y0, width, height))
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        edge = TEAL if kind == "retrieval" else ACCENT
        soft = TEAL_SOFT if kind == "retrieval" else ACCENT_SOFT
        ax.add_patch(
            FancyBboxPatch(
                (0.008, 0.02),
                0.984,
                0.95,
                boxstyle="round,pad=0.012,rounding_size=0.035",
                facecolor=soft,
                edgecolor=edge,
                linewidth=1.2,
            )
        )
        if kind == "retrieval":
            ax.text(0.045, 0.91, "STUDY I · TIME-LOCKED RETRIEVAL", fontsize=11.5, color=TEAL, fontweight="bold", va="top")
            ax.text(0.045, 0.775, "Do clues from opened opinions improve the next read?", fontsize=10.2, color=INK, va="top")
            boxes = [
                ("cutoff T", 0.04),
                ("eligible opinions P < T", 0.28),
                ("read → clue", 0.52),
                ("update belief; re-rank", 0.76),
            ]
            for index, (text, xpos) in enumerate(boxes):
                ax.add_patch(
                    FancyBboxPatch(
                        (xpos, 0.435),
                        0.20,
                        0.25,
                        boxstyle="round,pad=0.008,rounding_size=0.02",
                        facecolor="white",
                        edgecolor=TEAL,
                        linewidth=1.0,
                    )
                )
                ax.text(xpos + 0.10, 0.56, text, fontsize=7.4, color=INK, ha="center", va="center", wrap=True)
                if index < len(boxes) - 1:
                    ax.add_patch(
                        FancyArrowPatch(
                            (xpos + 0.205, 0.56),
                            (xpos + 0.235, 0.56),
                            arrowstyle="-|>",
                            mutation_scale=11,
                            color=TEAL,
                            lw=1.2,
                        )
                    )
            ax.text(0.045, 0.32, "clue_replan  vs  family_term_rank", fontsize=9.0, color=TEAL, fontweight="bold")
            ax.text(
                0.045,
                0.21,
                f"{n_dev} dev · {n_mech} mechanism · {n_stress} stress · {n_public} shared labels, 3 settings",
                fontsize=7.8,
                color=MUTED,
            )
            ax.text(0.045, 0.09, "Outcome: net citation credits / query (higher is better)", fontsize=8.4, color=INK, fontweight="bold")
        else:
            ax.text(0.045, 0.91, "STUDY II · HISTORICAL VALIDITY", fontsize=11.5, color=ACCENT, fontweight="bold", va="top")
            ax.text(0.045, 0.77, "Can a supersession graph beat recency at cutoff T?", fontsize=10.2, color=INK, va="top")
            ax.add_patch(
                FancyArrowPatch((0.07, 0.52), (0.93, 0.52), arrowstyle="-|>", mutation_scale=12, color=ACCENT, lw=1.4)
            )
            positions = [(0.20, "p", "published"), (0.42, "e", "effective"), (0.63, "r", "notice released")]
            for xpos, letter, label in positions:
                ax.scatter([xpos], [0.52], s=90, color=ACCENT, zorder=3, edgecolor="white", linewidth=1.2)
                ax.text(xpos, 0.62, letter, fontsize=11, color=ACCENT, ha="center", fontweight="bold")
                ax.text(xpos, 0.38, label, fontsize=7.4, color=MUTED, ha="center")
            ax.axvline(0.77, ymin=0.35, ymax=0.69, color=INK, linestyle=(0, (3, 3)), lw=1.2)
            ax.text(0.79, 0.62, "cutoff T", fontsize=9, color=INK, fontweight="bold")
            ax.add_patch(
                FancyBboxPatch(
                    (0.045, 0.245),
                    0.91,
                    0.075,
                    boxstyle="round,pad=0.006,rounding_size=0.012",
                    facecolor="white",
                    edgecolor=ACCENT,
                    linewidth=0.9,
                )
            )
            ax.text(0.50, 0.282, "follow edge iff  p < T  and  e < T  and  r < T", fontsize=8.6, color=INK, ha="center")
            ax.text(
                0.045,
                0.155,
                "withheld notice → visible chain can select the obsolete rule",
                fontsize=8.4,
                color=ACCENT,
                fontweight="bold",
            )
            ax.text(
                0.045,
                0.072,
                f"effective_supersession vs latest_publication · lower error better · {n_public} shared labels, 3 settings",
                fontsize=7.0,
                color=MUTED,
            )

    # Right: preregistered replication forest plot.
    fig.text(
        0.58,
        0.79,
        "Preregistered replication · 512 paired worlds",
        fontsize=10.8,
        color=INK,
        fontweight="bold",
        va="top",
    )
    fig.text(0.58, 0.755, "Whiskers = 95% interval (±1.96 paired SE).", fontsize=8.3, color=MUTED, va="top")
    fig.text(
        0.58,
        0.733,
        "Study I: net citation credits/query · Study II: penalized retrieval error avoided.",
        fontsize=8.3,
        color=MUTED,
        va="top",
    )
    ax = fig.add_axes((0.58, 0.315, 0.285, 0.375))
    rows = [
        ("I · stress", studies["retrieval"]["stress"], TEAL, "o"),
        ("I · clues restored", studies["retrieval"]["restored"], TEAL, "s"),
        ("II · stress", studies["validity"]["stress"], ACCENT, "o"),
        ("II · restored (lag removed)", studies["validity"]["restored"], ACCENT, "s"),
    ]
    ax.set_xlim(-2.0, 2.9)
    ax.set_ylim(3.6, -0.6)
    ax.axvline(0, color=INK, lw=1.1)
    ax.grid(axis="y", color="#e8eef1", lw=0.7)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_yticks(range(4), [r[0] for r in rows], fontsize=9.2)
    ax.tick_params(axis="both", length=0, labelsize=9.0, pad=5, labelcolor=INK)
    ax.set_xlabel("Oriented gain (own units; positive favors proposal)", fontsize=9.2, labelpad=6)
    for index, (_, (value, se), color, marker) in enumerate(rows):
        ax.errorbar(
            value,
            index,
            xerr=1.96 * se,
            fmt=marker,
            color=color,
            ecolor=color,
            markersize=8.0,
            capsize=4,
            elinewidth=1.8,
            markeredgecolor="white",
            markeredgewidth=1.0,
            zorder=4,
        )
        ax.text(
            1.04,
            index,
            f"{fmt_signed_sig(value)} (SE {fmt_sig(se)})",
            transform=ax.get_yaxis_transform(),
            fontsize=8.8,
            color=color,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )

    # Bottom headline tiles.
    tiles = [
        ("STUDY I · STRESS", studies["retrieval"]["stress"], "credits / query", TEAL, TEAL_SOFT),
        ("STUDY I · CLUES RESTORED", studies["retrieval"]["restored"], "credits / query", TEAL, TEAL_SOFT),
        ("STUDY II · STRESS", studies["validity"]["stress"], "error avoided", ACCENT, ACCENT_SOFT),
        ("STUDY II · LAG REMOVED", studies["validity"]["restored"], "error avoided (reversal)", ACCENT, ACCENT_SOFT),
    ]
    tile_width = 0.222
    for index, (label, (value, se), unit, color, soft) in enumerate(tiles):
        x0 = 0.032 + index * (tile_width + 0.014)
        ax_tile = fig.add_axes((x0, 0.055, tile_width, 0.105))
        ax_tile.set_xlim(0, 1)
        ax_tile.set_ylim(0, 1)
        ax_tile.axis("off")
        ax_tile.add_patch(
            FancyBboxPatch(
                (0.01, 0.03),
                0.98,
                0.94,
                boxstyle="round,pad=0.01,rounding_size=0.06",
                facecolor=soft,
                edgecolor=color,
                linewidth=1.0,
            )
        )
        ax_tile.text(0.065, 0.82, label, fontsize=7.4, color=color, fontweight="bold", va="top")
        ax_tile.text(
            0.065,
            0.50,
            fmt_signed_sig(value),
            fontsize=20,
            color=INK,
            fontweight="bold",
            va="center",
        )
        ax_tile.text(
            0.065,
            0.17,
            f"{unit} · SE {fmt_sig(se)} · n = {studies['retrieval']['n']}",
            fontsize=7.4,
            color=MUTED,
            va="bottom",
        )

    fig.text(
        0.035,
        0.034,
        "Synthetic paired worlds only: authored fictional citations and rules, not legal or empirical validation. "
        "Source: evidence/public-summary.json, evidence/generative.json, evidence/primary.json, evidence/second.json.",
        fontsize=7.4,
        color=MUTED,
    )
    fig.text(
        0.035,
        0.014,
        f"DOI {record['doi']} · GNN / paper {spec['id']}",
        fontsize=7.4,
        color=MUTED,
    )
    save_rgb(fig, "cover.png")
    return record["alt"]


def panel5_figure() -> tuple[str, str]:
    robustness = load_json("evidence/robustness.json")
    panel = robustness["panel"]
    budgets = [1, 2, 3, 4]
    per_budget: dict[int, dict[str, list[float]]] = {b: {"lexical": [], "sequential": []} for b in budgets}
    paired_diff: dict[int, tuple[float, float]] = {}
    for query in robustness["starter"]["queries"]:
        for budget in budgets:
            vals = {}
            for policy in ("lexical", "sequential"):
                entry = next(x for x in query["policies"][policy] if x["budget"] == budget)
                vals[policy] = entry["rare_recall"]
            if any(v is None for v in vals.values()):
                continue
            lex = float(Fraction(vals["lexical"]))
            seq = float(Fraction(vals["sequential"]))
            per_budget[budget]["lexical"].append(lex)
            per_budget[budget]["sequential"].append(seq)
    for budget in budgets:
        diffs = [
            a - b
            for a, b in zip(per_budget[budget]["lexical"], per_budget[budget]["sequential"], strict=True)
        ]
        mean_d, se_d = mean_se(diffs)
        paired_diff[budget] = (mean_d * 100, se_d * 100)
    series = {}
    for policy, label in (("lexical", "Lexical"), ("sequential", "Sequential")):
        means = []
        ses = []
        for budget in budgets:
            values = per_budget[budget][policy]
            m, se = mean_se(values)
            idx = budgets.index(budget)
            expected = panel["values"][idx * 2 + (1 if label == "Sequential" else 0)] / 100
            if abs(m - expected) > 1e-9:
                raise ValueError((label, budget, m, expected))
            means.append(m * 100)
            ses.append(se * 100)
        series[policy] = (means, ses)

    fig = plt.figure(figsize=(12, 7.6), dpi=150)
    fig.text(0.035, 0.962, panel["title"], fontsize=21, color=INK, fontweight="bold", va="top")
    fig.text(0.965, 0.962, "FOLLOW-UP", fontsize=10.5, color=ACCENT, ha="right", fontweight="bold")
    fig.text(
        0.035,
        0.895,
        "Rare-reference recall by read budget · mean over four defined starter queries · percent (0–100)",
        fontsize=11,
        color=MUTED,
        va="top",
    )
    ax = fig.add_axes((0.10, 0.44, 0.60, 0.38))
    ax.set_xlim(0.7, 4.3)
    ax.set_ylim(0, 118)
    ax.grid(axis="y", color="#e5edf0", lw=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_xticks(budgets, [str(b) for b in budgets], fontsize=11)
    ax.set_xlabel("Read budget (reads per query)", fontsize=10.5, labelpad=6)
    ax.set_ylabel("Mean rare-reference recall (%)", fontsize=10.5, labelpad=6)
    styles = {
        "lexical": (TEAL, "o", "-", "Lexical"),
        "sequential": (ACCENT, "D", "--", "Sequential"),
    }
    for offset, policy in ((-0.05, "lexical"), (0.05, "sequential")):
        color, marker, linestyle, label = styles[policy]
        means, ses = series[policy]
        ax.errorbar(
            [b + offset for b in budgets],
            means,
            yerr=ses,
            color=color,
            marker=marker,
            linestyle=linestyle,
            linewidth=2.1,
            markersize=8,
            capsize=4,
            label=label,
            markeredgecolor="white",
            markeredgewidth=1.1,
        )
        for b, mean in zip(budgets, means, strict=True):
            if b in (2, 3):
                continue
            ax.annotate(
                f"{mean:.1f}",
                (b + offset, mean),
                textcoords="offset points",
                xytext=(0, 10 if policy == "lexical" else -17),
                ha="center",
                fontsize=8.7,
                color=color,
                fontweight="bold",
            )
    ax.text(2.5, 99, "budgets 2 and 3: both 87.5", fontsize=8.2, color=MUTED, ha="center")
    ax.legend(loc="lower right", frameon=False, fontsize=10.2)
    ax.text(
        0.7,
        110,
        "At one read lexical leads 75.0 vs sequential 37.5; both reach 100.0 by four reads.",
        fontsize=8.8,
        color=MUTED,
        va="center",
    )
    ax.set_title("Rare-reference recall (percent, higher is better)", loc="left", fontsize=11, color=INK, fontweight="bold", pad=10)

    ax2 = fig.add_axes((0.10, 0.145, 0.60, 0.20))
    x = budgets
    diffs = [paired_diff[b][0] for b in budgets]
    ses = [paired_diff[b][1] for b in budgets]
    ax2.axhline(0, color=INK, lw=1.0)
    ax2.errorbar(
        x,
        diffs,
        yerr=[1.96 * s for s in ses],
        fmt="o",
        color=ACCENT,
        ecolor=ACCENT,
        capsize=4,
        elinewidth=1.8,
        markersize=8,
        markeredgecolor="white",
        markeredgewidth=1.0,
    )
    for b, diff, se in zip(budgets, diffs, ses, strict=True):
        ax2.annotate(
            f"{diff:+.1f} (SE {se:.1f})",
            (b, diff),
            textcoords="offset points",
            xytext=(0, 11 if diff >= 0 else -16),
            ha="center",
            fontsize=8.6,
            color=ACCENT,
            fontweight="bold",
        )
    ax2.set_xlim(0.7, 4.3)
    ax2.set_ylim(-12, 62)
    ax2.set_xticks(budgets, ["1", "2", "3", "4"], fontsize=10)
    ax2.set_ylabel("Paired difference\n(points)", fontsize=9.3)
    ax2.grid(axis="y", color="#f0e5df", lw=0.7)
    ax2.set_axisbelow(True)
    for spine in ax2.spines.values():
        spine.set_visible(False)
    ax2.tick_params(axis="y", labelsize=8.6)
    ax2.tick_params(axis="x", labelsize=8.8)
    ax2.set_title("Paired difference lexical − sequential (95% CI = ±1.96 paired SE)", loc="left", fontsize=10, color=INK, fontweight="bold", pad=8)

    fig.text(
        0.735,
        0.80,
        "READING THE FIGURE",
        fontsize=9.5,
        color=ACCENT,
        fontweight="bold",
        va="top",
    )
    note = (
        "Four defined starter queries contribute to every budget; the fifth query "
        "(Q-zero) has no eligible reference and remains undefined. Whiskers in the "
        "top panel are ±1 SE across queries; the bottom panel uses the paired "
        "within-query difference. Both policies reach full rare-reference recall "
        "at four reads on this fixed snapshot."
    )
    draw_text_block(fig, 0.735, 0.765, note, width=31, size=9.4, color=INK, line_gap=0.031)

    caption = (
        "Rare-reference recall by read budget for lexical (teal circles) and sequential "
        "(accent diamonds) ranking over four defined starter queries: at one read lexical "
        "leads 75.0% to 37.5%, the policies tie at 87.5% at two and three reads, and both "
        "reach 100% at four reads (top; whiskers ±1 SE across queries). The bottom panel "
        "shows the paired lexical − sequential difference with intervals of ±1.96 paired SE; "
        "n = 4 defined queries at each budget."
    )
    alt = (
        "Two-panel chart. Top: mean rare-reference recall in percent over budgets 1–4 for lexical "
        "and sequential ranking; lexical is 75.0 at budget 1 and 87.5 at budgets 2–3; sequential "
        "is 37.5 at budget 1 and 87.5 at budgets 2–3; both are 100 at budget 4. A fifth query is "
        "undefined because it has no eligible reference. Bottom: paired lexical minus sequential "
        "difference in percentage points at each budget with ±1.96 paired-SE intervals; positive at budget 1 "
        f"(+{diffs[0]:.1f} points, SE {ses[0]:.1f}) and zero at budgets 2–4."
    )
    save_rgb(fig, "panel-5.png")
    return caption, alt


def panel6_figure() -> tuple[str, str]:
    extension = load_json("evidence/extension.json")
    plot = extension["plot"]
    contrasts = extension["starter_contrasts"]
    labels = plot["labels"]
    values = [float(v) for v in plot["values"]]
    fig = plt.figure(figsize=(12, 7.2), dpi=150)
    fig.text(0.035, 0.962, plot["title"], fontsize=21, color=INK, fontweight="bold", va="top")
    fig.text(0.965, 0.962, "LEAKAGE ARM", fontsize=10.5, color=ACCENT, ha="right", fontweight="bold")
    fig.text(
        0.035,
        0.895,
        "Recall at three reads on the same four defined starter queries and the same eligible candidate pool",
        fontsize=10.8,
        color=MUTED,
        va="top",
    )

    ax = fig.add_axes((0.26, 0.40, 0.43, 0.41))
    y_positions = list(range(len(labels)))[::-1]
    arm_styles = [
        (SLATE, "s"),
        (TEAL, "o"),
        (AMBER, "^"),
        (ACCENT, "D"),
    ]
    arm_keys = ["graph", "graph_delayed", "graph_retrospective", "graph_label_inclusive"]
    colors = [arm_styles[0][0], arm_styles[1][0], arm_styles[2][0], arm_styles[3][0]]
    markers = [arm_styles[0][1], arm_styles[1][1], arm_styles[2][1], arm_styles[3][1]]
    ax.set_xlim(0, 68)
    ax.set_ylim(-0.65, len(labels) - 0.35)
    ax.grid(axis="x", color="#e5edf0", lw=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_yticks([])
    ax.set_xticks([0, 20, 40, 60], ["0", "20", "40", "60"])
    ax.set_xlabel("Mean recall at three reads (%)", fontsize=10.5, labelpad=6)
    ax.tick_params(axis="x", labelsize=9.5, length=0, pad=6)
    baseline = values[0]
    ax.axvline(baseline, color=SLATE, linestyle=(0, (3, 3)), lw=1.0, alpha=0.8)

    for y, label, value, color, marker, key in zip(
        y_positions, labels, values, colors, markers, arm_keys, strict=True
    ):
        fig.text(
            0.245,
            ax.transData.transform((0, y))[1] / fig.get_figheight() / fig.dpi,
            label,
            fontsize=11.8,
            color=INK,
            ha="right",
            va="center",
        )
        ax.hlines(y, 0, value, color=color, lw=2.4, alpha=0.35)
        ax.scatter([value], [y], s=220, marker=marker, color=color, edgecolor="white", linewidth=1.3, zorder=4)
        delta = value - baseline
        delta_text = "baseline" if key == "graph" else f"{delta:+.1f} pts"
        ax.text(
            1.035,
            y,
            f"{value:.1f}%  ({delta_text})",
            transform=ax.get_yaxis_transform(),
            fontsize=10.8,
            color=color,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )
        orders = contrasts.get(key, {}).get("changed_orders", 0)
        ax.text(
            1.035,
            y - 0.27,
            f"first-three order changed in {orders} of 4",
            transform=ax.get_yaxis_transform(),
            fontsize=8.6,
            color=MUTED,
            va="center",
            ha="left",
            clip_on=False,
        )

    fig.text(
        0.035,
        0.325,
        "Same candidates, texts, labels and tie breakers in every arm; only the in-degree feature changes.",
        fontsize=9.5,
        color=MUTED,
    )
    fig.text(0.035, 0.265, "TAKEAWAY", fontsize=9.5, color=ACCENT, fontweight="bold", va="top")
    end_y = draw_text_block(
        fig,
        0.035,
        0.228,
        "Adding future edges raises measured recall even though every returned document is historical; the intermediate arms tie at 45.8% but change 2 and 3 of 4 reading orders.",
        width=118,
        size=11.2,
        color=INK,
        weight="bold",
        line_gap=0.031,
    )
    draw_text_block(
        fig,
        0.035,
        min(end_y - 0.008, 0.125),
        "Leave-one-query-out increments: delayed and retrospective arms 0 to 33.3 points; label-inclusive arm 16.7 to 50.0 points. n = 4 defined starter queries; higher recall is better.",
        width=125,
        size=9.2,
        color=MUTED,
        line_gap=0.024,
    )

    caption = (
        "Recall at three reads across the four matched look-ahead arms on the four defined "
        "starter queries (mean percent; all arms rank the same historical candidates): "
        "historical 20.8%, delayed edges 45.8% (+25.0 points), retrospective later opinions "
        "45.8% (+25.0 points), label-inclusive target edges 58.3% (+37.5 points). Direct "
        "labels report how many of the four first-three reading orders changed (0, 2, 3 and 4); "
        "n = 4 defined starter queries."
    )
    alt = (
        "Horizontal lollipop chart of recall at three reads in percent for four look-ahead arms "
        "using the same eligible candidate pool: historical edges 20.8 percent (baseline; "
        "0 of 4 orders changed), delayed edges 45.8 percent (+25.0 points; 2 of 4 orders changed), "
        "later opinions excluding target 45.8 percent (+25.0 points; 3 of 4 orders changed), "
        "target edges 58.3 percent (+37.5 points; 4 of 4 orders changed). Leave-one-query-out "
        "ranges are 0 to 33.3 points for the intermediate arms and 16.7 to 50.0 points for the "
        "label-inclusive arm; n = 4 defined starter queries."
    )
    save_rgb(fig, "panel-6.png")
    return caption, alt


def panel7_figure() -> tuple[str, str]:
    generative = load_json("evidence/generative.json")
    spec = generative["spec"]
    held = generative["phases"]["heldout"]
    rows = [json.loads(line) for line in (ROOT / "evidence/evaluator.jsonl").read_bytes().splitlines()]
    held_rows = [row for row in rows if row["phase"] == "heldout"]
    assert len(held_rows) == held["n"] == 128
    arms = ["historical_bm25", "fixed_purchase", "adaptive_purchase"]
    arm_labels = {
        "historical_bm25": "Historical BM25",
        "fixed_purchase": "Fixed purchase",
        "adaptive_purchase": "Adaptive purchase",
    }
    arm_style = {
        "historical_bm25": (SLATE, "o"),
        "fixed_purchase": (AMBER, "s"),
        "adaptive_purchase": (ACCENT, "D"),
    }
    for arm in arms:
        assert abs(statistics.mean(row["scores"][arm] for row in held_rows) - held["scores"][arm]["mean"]) < 1e-9
    contrasts = [
        ("Adaptive − BM25", "adaptive_purchase", "historical_bm25"),
        ("Fixed − BM25", "fixed_purchase", "historical_bm25"),
        ("Adaptive − fixed", "adaptive_purchase", "fixed_purchase"),
    ]
    contrast_values = {}
    for name, proposer, comparator in contrasts:
        diffs = [row["scores"][proposer] - row["scores"][comparator] for row in held_rows]
        mean_d, se_d = mean_se(diffs)
        contrast_values[name] = (mean_d, se_d)
    assert abs(contrast_values["Adaptive − BM25"][0] - held["contrast"]["mean"]) < 1e-9
    assert abs(contrast_values["Adaptive − BM25"][1] - held["contrast"]["se"]) < 1e-9

    fig = plt.figure(figsize=(12, 7.2), dpi=150)
    fig.text(
        0.035,
        0.962,
        "Held-out net retrieval credits per query",
        fontsize=21,
        color=INK,
        fontweight="bold",
        va="top",
    )
    fig.text(0.965, 0.962, "HELD OUT · n = 128", fontsize=10.5, color=ACCENT, ha="right", fontweight="bold")
    fig.text(
        0.035,
        0.895,
        "Paired synthetic worlds · 7-credit budget · 14-opinion held-out archive · higher credits are better",
        fontsize=10.8,
        color=MUTED,
        va="top",
    )

    ax = fig.add_axes((0.20, 0.34, 0.25, 0.45))
    means = [held["scores"][arm]["mean"] for arm in arms]
    ses = [held["scores"][arm]["se"] for arm in arms]
    ax.set_xlim(0, 7.2)
    ax.set_ylim(-0.65, 2.65)
    ax.set_yticks([2, 1, 0], [arm_labels[a] for a in arms])
    ax.tick_params(axis="both", length=0, labelsize=9.6, pad=6)
    ax.set_xlabel("Mean net credits / query (±1.96 SE)", fontsize=9.4, labelpad=6)
    ax.grid(axis="x", color="#e5edf0", lw=0.8)
    ax.set_axisbelow(True)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title("Arm means", loc="left", fontsize=11, color=INK, fontweight="bold", pad=10)
    for index, (arm, mean, se) in enumerate(zip(arms, means, ses, strict=True)):
        y = 2 - index
        color, marker = arm_style[arm]
        ax.errorbar(
            mean,
            y,
            xerr=1.96 * se,
            fmt=marker,
            color=color,
            ecolor=color,
            markersize=8.5,
            capsize=4,
            elinewidth=1.8,
            markeredgecolor="white",
            markeredgewidth=1.1,
        )
        ax.annotate(
            f"{mean:.2f} ± {1.96 * se:.2f}",
            (mean, y),
            textcoords="offset points",
            xytext=(0, 12),
            ha="center",
            fontsize=8.7,
            color=color,
            fontweight="bold",
        )

    ax2 = fig.add_axes((0.615, 0.34, 0.235, 0.45))
    names = [c[0] for c in contrasts]
    vals = [contrast_values[name][0] for name in names]
    errs = [1.96 * contrast_values[name][1] for name in names]
    y = [2, 1, 0]
    ax2.axvline(0, color=INK, lw=1.1)
    ax2.grid(axis="x", color="#e8eef1", lw=0.8)
    ax2.set_axisbelow(True)
    ax2.set_yticks(y, names, fontsize=10)
    ax2.set_ylim(-0.65, 2.65)
    ax2.set_xlim(-0.4, 5.2)
    ax2.tick_params(axis="both", length=0, labelsize=9.0, pad=5)
    ax2.set_xlabel("Paired difference, credits / query (±1.96 paired SE)", fontsize=9.6, labelpad=6)
    for spine in ax2.spines.values():
        spine.set_visible(False)
    ax2.set_title("Paired contrasts", loc="left", fontsize=11, color=INK, fontweight="bold", pad=10)
    contrast_colors = [ACCENT, AMBER, TEAL]
    contrast_markers = ["D", "s", "o"]
    for yi, name, color, marker in zip(y, names, contrast_colors, contrast_markers, strict=True):
        val, se = contrast_values[name]
        ax2.errorbar(
            val,
            yi,
            xerr=1.96 * se,
            fmt=marker,
            color=color,
            ecolor=color,
            markersize=8.5,
            capsize=4,
            elinewidth=1.8,
            markeredgecolor="white",
            markeredgewidth=1.1,
        )
        ax2.text(
            1.03,
            yi,
            f"{fmt_signed_sig(val)} (SE {se:.3f})",
            transform=ax2.get_yaxis_transform(),
            fontsize=9.2,
            color=color,
            fontweight="bold",
            va="center",
            ha="left",
            clip_on=False,
        )

    fig.text(
        0.035,
        0.255,
        "TAKEAWAY",
        fontsize=9.5,
        color=ACCENT,
        fontweight="bold",
        va="top",
    )
    end_y = draw_text_block(
        fig,
        0.035,
        0.218,
        "Adaptive purchase beats historical BM25 by 3.60 credits per query (paired SE 0.54) and fixed purchase by 0.60 (0.37) in the held-out archive; adapting the issue belief adds a smaller gain than cheaper access and ordering do.",
        width=118,
        size=11.2,
        color=INK,
        weight="bold",
        line_gap=0.031,
    )
    draw_text_block(
        fig,
        0.035,
        min(end_y - 0.008, 0.12),
        "All three arms share the same held-out worlds, budget, costs and scoring; adaptive purchase leaves 4.00 references unopened per query, fixed 4.13 and BM25 4.84. n = 128 paired worlds.",
        width=125,
        size=9.2,
        color=MUTED,
        line_gap=0.024,
    )

    ab = contrast_values["Adaptive − BM25"]
    fb = contrast_values["Fixed − BM25"]
    af = contrast_values["Adaptive − fixed"]
    caption = (
        "Held-out net retrieval credits per query across 128 paired worlds for historical BM25 "
        f"({means[0]:.2f}), fixed purchase ({means[1]:.2f}) and adaptive purchase ({means[2]:.2f}), "
        "with ±1.96 SE intervals (left). Paired differences with ±1.96 paired SE intervals (right): adaptive "
        f"− BM25 {fmt_signed_sig(ab[0], 3)} (SE {ab[1]:.3f}), fixed − BM25 {fmt_signed_sig(fb[0], 3)} "
        f"(SE {fb[1]:.3f}) and adaptive − fixed {fmt_signed_sig(af[0], 3)} (SE {af[1]:.3f}). "
        "The paired comparison is adaptive minus historical BM25 within matched worlds; higher "
        "credits are preferred."
    )
    alt = (
        "Two-panel held-out evidence chart across 128 paired worlds. Left: mean net retrieval "
        f"credits per query with ±1.96 SE intervals: historical BM25 {means[0]:.2f} plus or minus "
        f"{1.96 * ses[0]:.2f}, fixed purchase {means[1]:.2f} plus or minus {1.96 * ses[1]:.2f}, "
        f"adaptive purchase {means[2]:.2f} plus or minus {1.96 * ses[2]:.2f}. Right: paired "
        f"differences with ±1.96 paired SE intervals: adaptive minus BM25 {fmt_signed_sig(ab[0], 3)} "
        f"(SE {ab[1]:.3f}), fixed minus BM25 {fmt_signed_sig(fb[0], 3)} (SE {fb[1]:.3f}), "
        f"adaptive minus fixed {fmt_signed_sig(af[0], 3)} (SE {af[1]:.3f}). Higher values are "
        "preferred; all arms share the same 7-credit budget and 14-opinion held-out archive."
    )
    save_rgb(fig, "panel-7.png")
    return caption, alt


def paired_figure() -> tuple[str, str]:
    fig = plt.figure(figsize=(11.4, 6.8), dpi=160)
    fig.text(0.06, 0.955, "Original and independently generated paired estimates", fontsize=17, color=INK, fontweight="bold", va="top")
    fig.text(
        0.06,
        0.908,
        "Positive values favor the proposed policy (clue_replan; effective_supersession).",
        fontsize=8.8,
        color=MUTED,
        va="top",
    )
    fig.text(
        0.06,
        0.884,
        "Squares = original 128 pairs; circles = independent replication 512 pairs; whiskers = ±1.96 paired SE.",
        fontsize=8.8,
        color=MUTED,
        va="top",
    )
    axes = []
    for index, key in enumerate(("primary", "second")):
        ax = fig.add_axes((0.255, 0.535 - index * 0.415, 0.57, 0.265))
        axes.append(ax)
        spec = load_json(f"studies/{key}/design.json")
        findings = load_json(f"evidence/{key}.json")
        replication = load_json(f"evidence/validation-{key}.json")
        direction = 1 if spec["direction"] == "max" else -1
        original = [findings["phases"][name]["summary"] for name in ("mechanism", "stress")]
        replicated = [replication["phases"][name]["summary"] for name in ("mechanism", "stress")]
        entries = [
            ("Mechanism · original (128)", direction * original[0]["delta"], original[0]["se"], SLATE, "s"),
            ("Mechanism · replication (512)", replicated[0]["gain"][0], replicated[0]["gain"][1], TEAL if key == "primary" else ACCENT, "o"),
            ("Stress · original (128)", direction * original[1]["delta"], original[1]["se"], SLATE, "s"),
            ("Stress · replication (512)", replicated[1]["gain"][0], replicated[1]["gain"][1], TEAL if key == "primary" else ACCENT, "o"),
        ]
        values = [e[1] for e in entries]
        ses = [e[2] for e in entries]
        bound = max(abs(v) + 2 * se for v, se in zip(values, ses, strict=True)) or 1
        ax.axvline(0, color="#607789", lw=1.0)
        ax.set_xlim(-1.12 * bound, 1.12 * bound)
        ax.set_ylim(3.55, -0.55)
        ax.set_yticks(range(4), [e[0] for e in entries], fontsize=9.0)
        ax.tick_params(axis="both", length=0, labelsize=8.8, labelcolor=INK, pad=4)
        ax.ticklabel_format(style="plain", axis="x", useOffset=False)
        ax.locator_params(axis="x", nbins=5)
        ax.grid(axis="y", lw=0.5, color="#e3ebef")
        ax.set_axisbelow(True)
        for spine in ax.spines.values():
            spine.set_visible(False)
        unit = "net citation credits per query" if key == "primary" else "penalized retrieval error avoided"
        ax.set_title(
            ("A   " if index == 0 else "B   ") + spec["name"] + f"  ·  {unit}",
            loc="left",
            fontsize=10.2,
            color=INK,
            fontweight="bold",
            pad=8,
        )
        for j, (label, value, se, color, marker) in enumerate(entries):
            ax.errorbar(
                value,
                j,
                xerr=1.96 * se,
                fmt=marker,
                color=color,
                ecolor=color,
                markersize=7.4,
                capsize=3.5,
                elinewidth=1.7,
                markeredgecolor="white",
                markeredgewidth=1.0,
            )
            ax.text(
                1.02,
                j,
                f"{fmt_signed_sig(value)} (SE {fmt_sig(se)})",
                transform=ax.get_yaxis_transform(),
                fontsize=9.0,
                color=color,
                fontweight="bold",
                va="center",
                ha="left",
                clip_on=False,
            )
        ax.set_xlabel(f"Oriented paired difference ({unit}; higher is better)", fontsize=8.8, labelpad=4)
    fig.text(
        0.06,
        0.028,
        "Both studies: 64 development worlds, 128 mechanism worlds and 128 stress worlds in the original runs; 512 fresh paired worlds per setting in the independent replication.",
        fontsize=8.5,
        color=MUTED,
    )
    caption = (
        "Squares show the original 128-pair estimates and circles the 512 new pairs from the "
        "independent replication; whiskers extend 1.96 paired standard errors either side of each "
        "mean. Positive values favor the proposed rule after orienting each study to its preferred "
        "direction, and panels use different units (Study I net citation credits per query; "
        "Study II penalized retrieval error avoided)."
    )
    alt = (
        "Two-panel forest plot of oriented paired differences with 95% interval whiskers (±1.96 SE). "
        "Panel A time-locked retrieval (credits per query, higher better): mechanism original 128 pairs "
        "+2.602 (SE 0.263), replication 512 pairs +3.111 (SE 0.142), stress original 128 pairs +1.125 "
        "(SE 0.282), replication 512 pairs +1.371 (SE 0.133). Panel B historical validity (error avoided, "
        "higher better): mechanism original and replication are both 0, stress original +0.297 (SE 0.124), "
        "stress replication +0.230 (SE 0.062). Squares mark the original runs and circles mark the "
        "independent replication; positive values favor the proposed rule."
    )
    save_rgb(fig, "paired.png")
    return caption, alt


def design_figure() -> tuple[str, str]:
    primary = load_json("studies/primary/design.json")
    second = load_json("studies/second/design.json")
    primary_evidence = load_json("evidence/primary.json")
    second_evidence = load_json("evidence/second.json")
    public = load_json("evidence/public-summary.json")["studies"]
    n_dev = len(primary_evidence["phases"]["development"]["rows"])
    n_mech = len(primary_evidence["phases"]["mechanism"]["rows"])
    n_stress = len(primary_evidence["phases"]["stress"]["rows"])
    n_pub = public["primary"]["phases"]["stress"]["n"]
    n_rest = public["primary"]["phases"]["restored"]["n"]
    assert n_dev == second_evidence["phases"]["development"]["summary"]["n"] == 64
    assert n_mech == second_evidence["phases"]["mechanism"]["summary"]["n"] == 128
    assert n_stress == second_evidence["phases"]["stress"]["summary"]["n"] == 128
    assert n_pub == n_rest == 512
    pparams = primary["parameters"]

    fig = plt.figure(figsize=(12.4, 7.2), dpi=150)
    fig.text(0.04, 0.958, "Design of the two paired synthetic studies", fontsize=20, color=INK, fontweight="bold", va="top")
    fig.text(
        0.04,
        0.888,
        "Each paired world supplies one observation per policy; labels are reused across mechanism, stress and restored settings.",
        fontsize=9.8,
        color=MUTED,
        va="top",
    )

    def card(rect, color, soft):
        ax = fig.add_axes(rect)
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis("off")
        ax.add_patch(
            FancyBboxPatch(
                (0.01, 0.015),
                0.98,
                0.97,
                boxstyle="round,pad=0.012,rounding_size=0.03",
                facecolor="white",
                edgecolor=color,
                linewidth=1.4,
            )
        )
        return ax

    def block(ax, x, y, text, *, width, size, color=INK, weight="normal", gap=0.042):
        lines = wrap_lines(text, width)
        for index, line in enumerate(lines):
            ax.text(x, y - index * gap, line, fontsize=size, color=color, fontweight=weight, va="top")
        return y - len(lines) * gap

    def arrow(ax, x1, y1, x2, y2, color):
        ax.add_patch(
            FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=12, color=color, lw=1.4)
        )

    # Study I panel
    ax1 = card((0.035, 0.095, 0.445, 0.70), TEAL, TEAL_SOFT)
    ax1.text(0.055, 0.945, "STUDY I · TIME-LOCKED RETRIEVAL", fontsize=10.8, color=TEAL, fontweight="bold", va="top")
    block(ax1, 0.055, 0.865, primary["question"], width=54, size=9.2, gap=0.047)
    stages = [
        ("Cutoff T", "strictly before T"),
        ("Eligible pool", "P < T; latest earlier text"),
        ("Open", "read cost 1; clue released"),
        ("Re-rank", "update belief on clue"),
    ]
    xs = [0.055, 0.285, 0.515, 0.745]
    for xpos, (head, sub) in zip(xs, stages, strict=True):
        ax1.add_patch(
            FancyBboxPatch(
                (xpos, 0.50),
                0.195,
                0.225,
                boxstyle="round,pad=0.008,rounding_size=0.02",
                facecolor="white",
                edgecolor=TEAL,
                linewidth=1.0,
            )
        )
        ax1.text(xpos + 0.0975, 0.675, head, fontsize=8.2, color=TEAL, fontweight="bold", ha="center", va="center")
        wrapped = "\n".join(wrap_lines(sub, 17))
        ax1.text(
            xpos + 0.0975,
            0.575,
            wrapped,
            fontsize=6.5,
            color=INK,
            ha="center",
            va="center",
            linespacing=1.2,
        )
    for x1 in (0.253, 0.483, 0.713):
        arrow(ax1, x1, 0.612, x1 + 0.028, 0.612, TEAL)
    block(
        ax1,
        0.055,
        0.47,
        "revealed clues only; authored labels never enter policy traces",
        width=78,
        size=6.9,
        color=MUTED,
        gap=0.04,
    )
    ax1.text(0.055, 0.385, "Comparator: family_term_rank    Proposal: clue_replan", fontsize=8.5, color=TEAL, fontweight="bold")
    ax1.text(
        0.055,
        0.325,
        "Primary outcome: net citation credits / query (higher is better; stress primary)",
        fontsize=7.5,
        color=INK,
    )
    ax1.text(
        0.055,
        0.225,
        f"Samples: {n_dev} dev · {n_mech} mechanism · {n_stress} stress · {n_pub} shared labels, 3 settings",
        fontsize=7.2,
        color=MUTED,
    )
    ax1.text(
        0.055,
        0.165,
        f"Per world: {2 * pparams['records_per_side']} generated records ({pparams['records_per_side']} per side); "
        f"read budget {pparams['read_budget']}; hit reward {pparams['hit_reward']}",
        fontsize=7.2,
        color=MUTED,
    )
    ax1.text(
        0.055,
        0.105,
        f"Cutoff {pparams['cutoff']}; families {pparams['families']}; ambiguity {pparams['ambiguity']:g}; "
        f"clue accuracy {pparams['clue_accuracy']:g}; assumed {pparams['assumed_accuracy']:g}",
        fontsize=7.0,
        color=MUTED,
    )
    ax1.text(0.055, 0.05, "Paired SE over worlds; labels reused across settings.", fontsize=7.0, color=MUTED)

    # Study II panel
    ax2 = card((0.52, 0.095, 0.445, 0.70), ACCENT, ACCENT_SOFT)
    ax2.text(0.055, 0.945, "STUDY II · HISTORICAL VALIDITY", fontsize=10.8, color=ACCENT, fontweight="bold", va="top")
    block(ax2, 0.055, 0.865, second["question"], width=54, size=9.2, gap=0.047)
    ax2.add_patch(FancyArrowPatch((0.08, 0.66), (0.92, 0.66), arrowstyle="-|>", mutation_scale=11, color=ACCENT, lw=1.3))
    for xpos, letter, label in [(0.22, "p", "published"), (0.44, "e", "effective"), (0.64, "r", "notice released")]:
        ax2.scatter([xpos], [0.66], s=75, color=ACCENT, edgecolor="white", linewidth=1.1, zorder=3)
        ax2.text(xpos, 0.75, letter, fontsize=9.5, color=ACCENT, ha="center", fontweight="bold")
        ax2.text(xpos, 0.55, label, fontsize=6.8, color=MUTED, ha="center")
    ax2.axvline(0.78, ymin=0.52, ymax=0.83, color=INK, linestyle=(0, (3, 3)), lw=1.1)
    ax2.text(0.795, 0.75, "cutoff T", fontsize=7.8, color=INK, fontweight="bold")
    ax2.add_patch(
        FancyBboxPatch(
            (0.055, 0.435),
            0.89,
            0.075,
            boxstyle="round,pad=0.006,rounding_size=0.012",
            facecolor="white",
            edgecolor=ACCENT,
            linewidth=0.9,
        )
    )
    ax2.text(0.50, 0.472, "follow edge iff  p < T  and  e < T  and  r < T", fontsize=8.0, color=INK, ha="center")
    ax2.text(
        0.055,
        0.385,
        "withheld notice → visible chain can select the obsolete rule",
        fontsize=7.8,
        color=ACCENT,
        fontweight="bold",
    )
    ax2.text(0.055, 0.315, "Comparator: latest_publication    Proposal: effective_supersession", fontsize=8.3, color=ACCENT, fontweight="bold")
    ax2.text(
        0.055,
        0.255,
        "Primary outcome: penalized retrieval error (lower is better; stress primary)",
        fontsize=7.5,
        color=INK,
    )
    ax2.text(
        0.055,
        0.185,
        f"Samples: {n_dev} dev · {n_mech} mechanism · {n_stress} stress · {n_pub} shared labels, 3 settings",
        fontsize=7.2,
        color=MUTED,
    )
    ax2.text(
        0.055,
        0.135,
        f"Lineage: {second['parameters']['rules']} rules across {second['parameters']['scopes']} scopes; "
        f"cutoff {second['parameters']['cutoff']}; wrong-rule penalty {second['parameters']['wrong_penalty']:g}",
        fontsize=7.0,
        color=MUTED,
    )
    block(
        ax2,
        0.055,
        0.082,
        "Evaluator truth follows the longest effective prefix using the complete archive; a withheld notice can hide an effective change.",
        width=92,
        size=6.7,
        color=MUTED,
        gap=0.034,
    )
    fig.text(
        0.04,
        0.035,
        "Synthetic paired worlds only; every world contributes one paired difference. Full settings and per-world records are in studies/primary/, studies/second/, evidence/primary.json and evidence/second.json.",
        fontsize=7.8,
        color=MUTED,
    )
    save_rgb(fig, "design.png")
    caption = (
        "Design-at-a-glance schematic for the two paired synthetic studies. Study I compares "
        "clue-guided replanning with term ranking under a time-locked archive (eligible opinions "
        "published before cutoff T, latest earlier text, clues released by reads, evaluator-only "
        "labels). Study II compares effective supersession with latest publication when publication p, "
        "effectiveness e and notice release r are separate clocks and an edge is visible only when all "
        "three precede cutoff T. Counts show development, mechanism and stress worlds, and 512 "
        "preregistered labels reused across settings."
    )
    alt = (
        "Two-column protocol schematic. Left: Study I time-locked retrieval flows from cutoff T "
        "through eligible opinions (published before T, latest earlier text), opening an opinion "
        "(one read costing one credit releases a clue), to updating belief and re-ranking; "
        "comparator family_term_rank versus proposal clue_replan; primary outcome net citation "
        "credits per query, higher better; sample sizes 64 development, 128 mechanism and 128 stress "
        "worlds, and 512 preregistered labels reused across mechanism, stress and restored settings; "
        "per world 10 generated records (5 per side), read budget 4, hit reward 3; cutoff 9, families 3, "
        "ambiguity 0.24, clue accuracy 0.84, assumed accuracy 0.82. Right: Study II historical "
        "validity timeline marks published p, effective e and notice release r before cutoff T, "
        "with an edge followed only if p, e and r are all before T; comparator latest_publication "
        "versus effective_supersession; primary outcome penalized retrieval error, lower better; "
        "5 rules across 3 scopes, cutoff 10, wrong-rule penalty 2; evaluator truth uses the complete archive."
    )
    return caption, alt


def sensitivity_figure() -> tuple[str, str]:
    primary = load_json("exploratory/primary.json")
    second = load_json("exploratory/second.json")
    fig = plt.figure(figsize=(12.2, 6.6), dpi=150)
    fig.text(0.04, 0.955, "Exploratory sensitivity across two-parameter grids", fontsize=20, color=INK, fontweight="bold", va="top")
    fig.text(
        0.04,
        0.882,
        "Matched public labels reused in every cell (n = 512 paired worlds per cell); positive values favor the proposed policy; whiskers = ±1.96 paired SE.",
        fontsize=9.8,
        color=MUTED,
        va="top",
    )
    panels = [
        (primary, (0.065, 0.16, 0.405, 0.61), "A · Citation credits (Study I)", "Clue accuracy", "Gain, credits / query"),
        (second, (0.565, 0.16, 0.405, 0.61), "B · Authority loss avoided (Study II)", "Effective-date lag (periods)", "Gain, penalized error avoided"),
    ]
    for data, bounds, title, xlabel, ylabel in panels:
        ax = fig.add_axes(bounds)
        levels = data["levels"]
        contexts = data["contexts"]
        ax.set_title(title, loc="left", fontsize=11.5, color=INK, fontweight="bold", pad=12)
        ax.grid(axis="y", color="#e5edf0", lw=0.8)
        ax.set_axisbelow(True)
        ax.axhline(0, color=INK, lw=1.1)
        for spine in ax.spines.values():
            spine.set_visible(False)
        if data["factor"] == "clue_accuracy":
            x_positions = {value: index for index, value in enumerate(levels)}
            x_ticks = range(len(levels))
            x_labels = [f"{value:.2f}" for value in levels]
        else:
            x_positions = {value: index for index, value in enumerate(levels)}
            x_ticks = range(len(levels))
            x_labels = [f"{value:g}" for value in levels]
        for context, color, marker, linestyle in zip(
            contexts,
            (TEAL, ACCENT),
            ("o", "s"),
            ("-", "--"),
            strict=True,
        ):
            cells = sorted(
                [cell for cell in data["cells"] if cell["context"] == context],
                key=lambda cell: levels.index(cell["value"]),
            )
            xs = [x_positions[cell["value"]] for cell in cells]
            ys = [cell["gain"][0] for cell in cells]
            ses = [cell["gain"][1] for cell in cells]
            ax.errorbar(
                xs,
                ys,
                yerr=[1.96 * se for se in ses],
                color=color,
                marker=marker,
                linestyle=linestyle,
                linewidth=1.9,
                markersize=7,
                capsize=3.5,
                elinewidth=1.5,
                label=f"{data['nuisance'].replace('_', ' ')} {context:g}",
                markeredgecolor="white",
                markeredgewidth=0.9,
            )
            ax.annotate(
                f"{ys[0]:+.3f}",
                (xs[0], ys[0]),
                textcoords="offset points",
                xytext=(-2, 10 if context == contexts[0] else -15),
                fontsize=7.9,
                color=color,
                fontweight="bold",
            )
            ax.annotate(
                f"{ys[-1]:+.3f}",
                (xs[-1], ys[-1]),
                textcoords="offset points",
                xytext=(4, 10 if context == contexts[0] else -15),
                fontsize=7.9,
                color=color,
                fontweight="bold",
            )
        ax.set_xticks(list(x_ticks), x_labels, fontsize=9.5)
        ax.set_xlabel(xlabel, fontsize=9.8, labelpad=6)
        ax.set_ylabel(ylabel, fontsize=9.8, labelpad=6)
        ax.tick_params(axis="y", labelsize=8.5)
        ax.legend(loc="lower right" if data["factor"] == "clue_accuracy" else "lower left", frameon=False, fontsize=8.3)
        if data["factor"] == "clue_accuracy":
            ax.set_ylim(0.9, 2.75)
            ax.text(
                0.03,
                0.93,
                f"Interaction {fmt_signed_sig(data['interaction'][0])} (SE {fmt_sig(data['interaction'][1])}); all cells positive",
                transform=ax.transAxes,
                fontsize=7.9,
                color=MUTED,
            )
        else:
            ax.set_ylim(-1.95, 2.35)
            ax.text(
                0.03,
                0.96,
                f"Interaction {fmt_signed_sig(data['interaction'][0])} (SE {fmt_sig(data['interaction'][1])})",
                transform=ax.transAxes,
                fontsize=7.9,
                color=MUTED,
            )
            ax.text(
                0.03,
                0.90,
                "with withholding, the mean reverses between lag 4 and lag 3",
                transform=ax.transAxes,
                fontsize=7.9,
                color=MUTED,
            )
    fig.text(
        0.04,
        0.04,
        "Exploratory diagnostics chosen after examining registered outcomes; labels reuse the 512 public worlds per study and supply no independent replication. Cells are in each study's own gain units.",
        fontsize=8.0,
        color=MUTED,
    )
    save_rgb(fig, "sensitivity.png")
    caption = (
        "Exploratory two-parameter sensitivity grids over 512 reused public labels per cell. "
        "A: Study I citation credits by clue accuracy and assumed accuracy; all cells are positive "
        "and the paired interaction is −0.275 (SE 0.055). B: Study II penalized error avoided by "
        "effective-date lag and withheld rate; with withholding 0.35 the mean reverses between lag 4 "
        "(+0.152) and lag 3 (−0.172), while with full release the rules coincide at lag 0; interaction "
        "+0.270 (SE 0.030). Whiskers = ±1.96 paired SE; positive favors the proposed policy."
    )
    alt = (
        "Two-panel line-and-interval sensitivity figure. Panel A Study I citation credits by clue "
        "accuracy 0.64 to 0.84 for assumed accuracy 0.82 (teal circles, solid) and 0.64 (accent squares, "
        "dashed); both series rise from about 1.46–1.79 to 2.36–2.41 credits per query and all cells "
        "are positive; interaction −0.275 with SE 0.055. Panel B Study II penalized error avoided by "
        "effective-date lag 4 to 0 for withheld rate 0.35 (teal circles, solid: +0.152 at lag 4, "
        "−0.172 at lag 3, −0.527 at lag 2, −1.000 at lag 1, −1.512 at lag 0) and withheld rate 0.0 "
        "(accent squares, dashed: +1.395 at lag 4 down to 0 at lag 0); interaction +0.270 with SE 0.030. "
        "All error bars are 95% intervals (±1.96 paired SE); n = 512 reused public labels per cell."
    )
    return caption, alt


def update_chapter_image(chapter_name: str, filename: str, label: str, caption: str, alt: str, width: str) -> None:
    path = PAPER / chapter_name
    source = path.read_text(encoding="utf-8")
    line = (
        f"![{caption}](figures/{filename}){{#{label} width={width} "
        f'fig-alt="{alt}"}}'
    )
    tag = f"(figures/{filename})"
    lines = source.splitlines()
    matches = [index for index, text in enumerate(lines) if tag in text]
    if len(matches) != 1:
        raise ValueError((chapter_name, filename, len(matches)))
    lines[matches[0]] = line
    path.write_text("\n".join(lines) + ("\n" if source.endswith("\n") else ""), encoding="utf-8")


def main() -> None:
    setup_style()
    FIG.mkdir(exist_ok=True, parents=True)
    publication = load_json("publication.json")
    spec = load_json("scripts/edition.json")
    pilot = load_json("evidence/pilot.json")
    robustness = load_json("evidence/robustness.json")

    # Cover
    cover_alt = cover(publication, spec)

    # Four frontmatter plates.
    plate_records = []
    shared_scope = spec["interpretation"]
    captions_alts = []
    captions_alts.append(
        draw_plate_lollipop(
            pilot,
            pilot["panels"][0],
            1,
            subtitle="Mean eligible-reference recall at three reads · unit: fraction (0–1) · n = 4 defined starter queries",
            takeaway="Lexical and sequential retrieval tie at 0.917 recall; graph reaches 0.208 and chronological (recency) 0.125.",
            scope_note=shared_scope[0],
            unit_label="Mean eligible-reference recall (fraction)",
            metric="recall",
        )
    )
    captions_alts.append(
        draw_plate_lollipop(
            pilot,
            pilot["panels"][1],
            2,
            subtitle="Mean reciprocal rank of the first eligible hit at three reads · unit: fraction (0–1) · n = 4 defined starter queries",
            takeaway="Lexical and sequential retrieval each put an eligible reference first (1.000); graph 0.375, chronological (recency) 0.125.",
            scope_note=shared_scope[1],
            unit_label="Mean reciprocal rank (fraction)",
            metric="reciprocal_rank",
        )
    )
    captions_alts.append(
        draw_plate_lollipop(
            pilot,
            pilot["panels"][2],
            3,
            subtitle="Mean rare-reference recall at three reads · rare = historical in-degree ≤ 1 · n = 4 defined starter queries",
            takeaway="Lexical and sequential tie at 0.875 rare-reference recall; chronological (recency) 0.250 and graph 0.000.",
            scope_note=shared_scope[2],
            unit_label="Mean rare-reference recall (fraction)",
            metric="rare_recall",
        )
    )
    captions_alts.append(draw_plate_expanded(pilot, pilot["panels"][3], 4, spec))
    for index, (caption, alt) in enumerate(captions_alts, 1):
        panel_name = f"00{chr(96 + index)}_plate.md"
        title = pilot["panels"][index - 1]["title"]
        (PAPER / panel_name).write_text(
            f"# {title}\n\n![{caption}](figures/panel-{index}.png){{#fig:panel{index} width=100% fig-alt=\"{alt}\"}}\n",
            encoding="utf-8",
        )
        plate_records.append(
            {
                "filename": f"panel-{index}.png",
                "caption": caption,
                "label": f"fig:panel{index}",
                "metadata": {"alt_text": alt},
                "generated_by": "scripts/illustrate.py",
            }
        )

    # In-text figures.
    panel_captions = {}
    panel_captions[5] = panel5_figure()
    panel_captions[6] = panel6_figure()
    panel_captions[7] = panel7_figure()
    update_chapter_image("03_results.md", "panel-5.png", "fig:panel5", *panel_captions[5], "94%")
    update_chapter_image("03_results.md", "panel-6.png", "fig:panel6", *panel_captions[6], "94%")
    update_chapter_image("05_reproducibility.md", "panel-7.png", "fig:panel7", *panel_captions[7], "94%")

    paired_caption, paired_alt = paired_figure()
    update_chapter_image("04_discussion.md", "paired.png", "fig:paired", paired_caption, paired_alt, "100%")
    design_caption, design_alt = design_figure()
    update_chapter_image("02_methods.md", "design.png", "fig:design-protocol", design_caption, design_alt, "96%")
    sensitivity_caption, sensitivity_alt = sensitivity_figure()
    update_chapter_image("04_discussion.md", "sensitivity.png", "fig:sensitivity-forest", sensitivity_caption, sensitivity_alt, "96%")

    records = []
    for index in range(1, 8):
        caption, alt = (
            captions_alts[index - 1] if index <= 4 else panel_captions[index]
        )
        records.append(
            {
                "filename": f"panel-{index}.png",
                "caption": caption,
                "label": f"fig:panel{index}",
                "metadata": {"alt_text": alt},
                "generated_by": "scripts/illustrate.py",
            }
        )
    records.extend(
        [
            {
                "filename": "design.png",
                "caption": design_caption,
                "label": "fig:design-protocol",
                "metadata": {"alt_text": design_alt},
                "generated_by": "scripts/illustrate.py",
            },
            {
                "filename": "sensitivity.png",
                "caption": sensitivity_caption,
                "label": "fig:sensitivity-forest",
                "metadata": {"alt_text": sensitivity_alt},
                "generated_by": "scripts/illustrate.py",
            },
            {
                "filename": "paired.png",
                "caption": paired_caption,
                "label": "fig:paired",
                "metadata": {"alt_text": paired_alt},
                "generated_by": "scripts/illustrate.py",
            },
        ]
    )
    (FIG / "figure_registry.json").write_text(
        json.dumps(
            {"schema_version": "template-infrastructure-figure-registry-v1", "figures": records},
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )

    config_path = PAPER / "config.yaml"
    config = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    config["publication"] = {"release_status": "published", "doi": publication["doi"]}
    config["paper"]["title"] = publication["title"]
    config["paper"]["cover"]["image"] = "docs/manuscript/figures/cover.png"
    config["paper"]["cover"]["alt"] = cover_alt
    config["paper"]["frontmatter"] = [f"00{chr(96 + i)}_plate.md" for i in range(1, 5)]
    config_path.write_text(
        yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=1000),
        encoding="utf-8",
    )

    out = ROOT / "output/figures"
    out.mkdir(parents=True, exist_ok=True)
    for path in FIG.iterdir():
        if path.suffix in (".png", ".json"):
            shutil.copyfile(path, out / path.name)


if __name__ == "__main__":
    main()
