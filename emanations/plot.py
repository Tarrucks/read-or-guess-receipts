"""Draw the confidence-gate sweep from summary.json. Reads nothing else."""
import json
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
s = json.load(open(os.path.join(HERE, "summary.json")))
by = s["clean_panel"]["by_gate"]["E"]
gates = s["rules"]["gates"]
series = [
    ("answered_share", "Answered (share of reference words)", "#4c6a92", "o"),
    ("exact_per_input", "Exact (share of reference words)", "#2e8b57", "s"),
    ("wrong_per_answer", "Wrong (share of answered words)", "#c0392b", "^"),
]
fig, ax = plt.subplots(figsize=(7.5, 4.6), dpi=200)
for key, label, colour, marker in series:
    ys = [100 * by[str(g)][key] for g in gates]
    ax.plot(gates, ys, color=colour, marker=marker, linewidth=2, markersize=5, label=label)
ax.axvline(s["rules"]["primary_gate"], color="#888888", linestyle=":", linewidth=1)
ax.set_xlabel("Tesseract word confidence required to count as an answer")
ax.set_ylabel("Percent")
ax.set_xlim(-2, 103)
ax.set_ylim(0, 100)
ax.set_xticks(gates)
ax.grid(axis="y", color="#dddddd", linewidth=0.6)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
c = s["clean_panel"]
ax.set_title(f"Restored pictures, {c['screens']} screens, {c['captures']} captures, "
             f"{by['0']['inputs']:,} reference words", fontsize=10)
ax.legend(frameon=False, fontsize=8, loc="center left")
fig.tight_layout()
fig.savefig(os.path.join(HERE, "gate_sweep.png"), metadata={"Software": None})
