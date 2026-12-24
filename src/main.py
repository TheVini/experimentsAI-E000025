"""E000025-r2: a coding-agent session re-reads a file after edits; full re-reads vs diffs vs latest-only."""
import argparse, json, random, re, time
from pathlib import Path

import tiktoken

from . import runlog

ROOT = Path(__file__).resolve().parents[1]
ENC = tiktoken.get_encoding("o200k_base")
ntok = lambda s: len(ENC.encode(s))
ARMS = ["reread_full", "latest_only", "diff", "unchanged_marker"]
TURNS = [4, 8]
SIZES = [24, 48]       # r2: number of constants in the file (v1: 24 only), 40 seeds (v1: 10)
SEEDS = 40
FILL = ["def helper_{i}(x):", "    return x * K_{j} + {i}", "", "class Worker_{i}:", "    limit = K_{j}", "    def run(self):", "        return self.limit"]


def make_file(r, n_const=24):
    consts = {f"K_{i}": r.randint(100, 9999) for i in range(n_const)}
    lines = ["# generated settings", ""]
    for k, v in consts.items():
        lines.append(f"{k} = {v}")
        if r.random() < 0.5:
            lines += [t.format(i=r.randint(1, 99), j=r.randint(0, n_const - 1)) for t in r.sample(FILL, 3)]
    return consts, lines


def render(lines):
    return "\n".join(f"{i+1:3d}  {l}" for i, l in enumerate(lines))


def session(seed, T, q_idx, n_const=24):
    r = random.Random(f"delta-{seed}-{T}-{q_idx}" if n_const == 24 else f"delta-{seed}-{T}-{q_idx}-{n_const}")
    consts, lines = make_file(r, n_const)
    target = f"K_{r.randint(0, n_const - 1)}"
    reads, prev = [("full", render(lines))], list(lines)
    cur = dict(consts)
    edit_log = []
    for t in range(T):
        edits = []
        if r.random() < 0.7:
            for _ in range(r.choice([1, 1, 2])):
                k = target if (r.random() < 0.4 or not edit_log) and not edits else f"K_{r.randint(0, n_const - 1)}"
                new = r.randint(100, 9999)
                while new == cur[k]:
                    new = r.randint(100, 9999)
                for i, l in enumerate(lines):
                    if l.startswith(f"{k} = "):
                        lines[i] = f"{k} = {new}"
                        cur[k] = new
                        edits.append((i, k))
                        break
        if edits:
            edit_log.append(t)
        diff = []
        for i, k in edits:
            diff.append(f"@@ line {i+1} @@\n-{prev[i]}\n+{lines[i]}")
        prev = list(lines)
        reads.append(("edit" if edits else "same", render(lines), "\n".join(diff)))
    if cur[target] == consts[target]:  # make sure the target was edited at least once
        return session(seed + 1000, T, q_idx, n_const)
    return reads, target, str(cur[target]), str(consts[target])


def build(arm, reads):
    parts = []
    first = reads[0][1]
    last_full = reads[-1][1] if len(reads[-1]) > 1 and reads[-1][0] != "full" else first
    if arm == "latest_only":
        return f"Tool output (cat settings.py, latest read):\n{last_full}\n"
    for i, rd in enumerate(reads):
        if i == 0:
            parts.append(f"Turn 0 tool output (cat settings.py):\n{first}")
            continue
        kind, full, diff = rd
        edit_note = f"Turn {i}: the agent edited settings.py." if kind == "edit" else f"Turn {i}: no edit."
        if arm == "reread_full":
            parts.append(f"{edit_note}\nTool output (cat settings.py):\n{full}")
        elif arm == "unchanged_marker":
            parts.append(f"{edit_note}\nTool output (cat settings.py):\n" + (full if kind == "edit" else "[file unchanged since the previous read]"))
        else:  # diff
            parts.append(f"{edit_note}\nTool output (diff since previous read):\n" + (diff if kind == "edit" else "[no changes]"))
    return "\n\n".join(parts) + "\n"


def run(stage):
    from .llm import load, chat
    info = runlog.start_info()
    t0 = time.time()
    seeds = [0] if stage == "smoke" else list(range(SEEDS))
    nq = 2 if stage == "smoke" else 12
    items = []
    for seed in seeds:
        for n_const in SIZES:
          for T in TURNS:
            for q in range(nq):
                reads, target, answer, old = session(seed, T, q, n_const)
                for arm in ARMS:
                    ctx = build(arm, reads)
                    items.append({"seed": seed, "n_const": n_const, "turns": T, "q": q, "arm": arm, "tokens": ntok(ctx), "answer": answer, "stale": old,
                                  "_p": f"{ctx}\nQuestion: what is the current value of {target} in settings.py after the last turn? Reply with the number only."})
    llm = load(max_len=16384)
    outs = []
    for i in range(0, len(items), 128):
        outs += chat(llm, [it["_p"] for it in items[i:i + 128]], max_tokens=16)
        print(i + 128, "/", len(items), round(time.time() - t0), "s", flush=True)
    for it, a in zip(items, outs):
        del it["_p"]
        it["reply"] = a
        it["correct"] = re.search(r"(?<![\w.])" + it["answer"] + r"(?!\w)", a) is not None
        it["picked_stale"] = re.search(r"(?<![\w.])" + it["stale"] + r"(?!\w)", a) is not None
    out = ROOT / "results" / ("smoke.json" if stage == "smoke" else "raw.json")
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(items), encoding="utf-8")
    runlog.write({**info, "stage": stage, "prompts": len(items), "duration_s": round(time.time() - t0, 1),
                  "model": "Qwen/Qwen2.5-7B-Instruct-AWQ"})
    print("done", stage, len(items), round(time.time() - t0), "s")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["smoke", "final"], required=True)
    run(ap.parse_args().stage)
