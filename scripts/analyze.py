"""E000025-r2 analysis: groups are (file size, number of turns)."""
import json
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT / "results" / "raw.json").read_text(encoding="utf-8"))
ARMS = ["reread_full", "latest_only", "diff", "unchanged_marker"]
rng = np.random.default_rng(1)
key = lambda r: (r["seed"], r["turns"], r["q"], r["n_const"])
idx = {(r["arm"], key(r)): r for r in rows}
keys = sorted({key(r) for r in rows})
sel = lambda g=None: [k for k in keys if g is None or (k[1], k[3]) == g]
GROUPS = [(T, n) for n in (24, 48) for T in (4, 8)]
acc = lambda a, ks: np.array([idx[(a, k)]["correct"] for k in ks], dtype=float)


def diff_ci(a, b, ks, level=95):
    d = acc(a, ks) - acc(b, ks)
    bs = [np.mean(rng.choice(d, len(d))) for _ in range(5000)]
    lo, hi = np.percentile(bs, [(100 - level) / 2, 100 - (100 - level) / 2])
    return d.mean(), lo, hi


L = ["# E000025 results", "", "| (Turns, constants) | Arm | Accuracy | Picked the stale (initial) value | Mean tokens | Tokens vs reread_full |", "|---|---|---|---|---|---|"]
out = {}
for T in GROUPS:
    ks = sel(T)
    base = np.mean([idx[("reread_full", k)]["tokens"] for k in ks])
    for a in ARMS:
        tk = np.mean([idx[(a, k)]["tokens"] for k in ks])
        st = np.mean([idx[(a, k)]["picked_stale"] for k in ks])
        L.append(f"| {T} | {a} | {100*acc(a, ks).mean():.1f}% | {100*st:.1f}% | {tk:.0f} | {100*tk/base:.1f}% |")
        out[f"G{T[0]}_{T[1]}_{a}"] = {"acc": acc(a, ks).mean(), "tokens": float(tk), "ratio": float(tk / base)}
L += ["", "## Confirmatory (equivalence within ±5 pp, 90% bootstrap CI, per (turns, constants) group; family of 4)", ""]
for T in GROUPS:
    d, lo, hi = diff_ci("diff", "reread_full", sel(T), 90)
    eq = lo > -0.05 and hi < 0.05
    r = out[f"G{T[0]}_{T[1]}_diff"]["ratio"]
    L.append(f"- {T[0]} turns, {T[1]} constants: diff − reread_full = {100*d:+.1f} pp (90% CI {100*lo:+.1f}, {100*hi:+.1f}); "
             f"{'equivalent' if eq else 'equivalence not shown'}; tokens {100*r:.1f}% of reread_full "
             f"({'≥50% saving' if r <= 0.5 else 'saving below 50%'}).")
    out[f"H1_G{T[0]}_{T[1]}"] = {"diff": d, "lo90": lo, "hi90": hi, "equivalent": bool(eq), "ratio": r}
L += ["", "## Exploratory (95% bootstrap CI of the paired difference)", ""]
for T in GROUPS:
    for a, b in (("latest_only", "reread_full"), ("diff", "latest_only"), ("unchanged_marker", "reread_full")):
        d, lo, hi = diff_ci(a, b, sel(T))
        L.append(f"- {T[0]} turns, {T[1]} constants, {a} − {b}: {100*d:+.1f} pp ({100*lo:+.1f}, {100*hi:+.1f})")
(ROOT / "results" / "summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
(ROOT / "results" / "summary.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
print("\n".join(L))
