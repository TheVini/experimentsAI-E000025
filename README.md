# E000025-r2 — Diffs instead of re-reading files across agent turns, measured with a local language model, revised version

<!-- BEGIN:index-row (copied from the index of the experimentsAI project) -->
This repository is one experiment of the [experimentsAI](https://github.com/TheVini/experimentsAI-core-public) project; its entry in the project index:

| Field | Value |
|---|---|
| Experiment | E000025 |
| Techniques | delta encoding of context, diff-based tool output, observation masking |
| References | [1], [2], [3], [4], [5], [6] |
| Pros / cons | + Diffs answered 99.6% of current-value questions against 96.5% for full re-reads (1 920 sessions per arm) with 14-25% of the tokens; version 1 is replicated; The diff layout stays at 99.6% in every group while full re-reads fall to 94.0% at 8 turns and 48 constants: the advantage grows with context size; Equivalence within 5 pp is shown in 3 of 4 groups; in the fourth the diff is better, not worse (+5.6 pp, 90% CI +3.8 to +7.5); With 48-constant files the diff beats keeping only the latest read by 6.0 and 4.8 pp (95% CIs exclude 0) / − Equivalence within 5 pp is not shown for 8 turns and 48 constants, because the diff is better than the full re-read, not because it is worse; Synthetic sessions, one question type (current value of one constant), one 4-bit 7B model with greedy decoding; accuracy is still above 93% in every arm, so ceiling effects remain; With 24 constants the latest-only layout is as accurate as the diff (diff - latest_only +1.0 and +0.4 pp, CIs include 0) and cheaper (11-20% of the tokens); The unchanged marker saves only 22-26% of the tokens and adds no accuracy |
| Potential benefits | A rule for agent harnesses: return a diff, not a full copy, when an edited file is read again; keeping only the latest copy is cheaper but loses accuracy as files grow |
| Processing time | 04:06:13 |
| Conclusion | Version 1 is replicated with 40 seeds (1 920 sessions per arm) and two file sizes: showing re-reads of an edited file as diffs keeps answers about the current value at 99.6% against 96.5% for full re-reads (accuracy difference +1.7 to +5.6 pp, positive in all four groups) with 14-25% of the tokens, and equivalence within 5 pp is now shown in three of the four groups (not for 8 turns with 48 constants, where full re-reads fall to 94.0% and the diff is better by 5.6 pp). Unlike in version 1, keeping only the latest read is not as good as the diff with larger files: at 48 constants the diff is 4.8-6.0 pp more accurate |
| Concluded on | 2026-12-24 |
| Fields that may benefit | LLM tooling, coding agents |
| Relevance at conclusion | 2.60 |
| Relevance at last commit | 2.60 |
| DOI (Zenodo) | [10.5281/zenodo.25608271](https://doi.org/10.5281/zenodo.25608271) (all versions); v1.0.0: [10.5281/zenodo.25608272](https://doi.org/10.5281/zenodo.25608272) |
| Hugging Face dataset | [Vigomba/experimentsAI-E000025](https://huggingface.co/datasets/Vigomba/experimentsAI-E000025) |
<!-- END:index-row -->

Author: Vinicius Gomes de Barros ([ORCID 0009-0008-5124-9603](https://orcid.org/0009-0008-5124-9603), [LinkedIn](https://www.linkedin.com/in/vinicius-g-9364885a/)).

> This is revision 2 of the experiment (`E000025-r2`): it was rerun with a revised protocol (independent tuning draws per arm, tuning as long as the final stage, a replication criterion fixed before the first run). The first version was never published in a public repository.

Browse all published experiments on the Hugging Face Space: [Vigomba/experimentsAI](https://huggingface.co/spaces/Vigomba/experimentsAI).

Status: **concluded** · Concluded on: 2026-12-24 · ERS at conclusion: 2.60 · ERS at last commit: 2.60 · Total processing time: 04:06:13 (sum of all run durations in `logs/runs.jsonl`, smoke tests included) · Revised version (r2) of E000025, whose results stay unchanged as version 1 · Plan pre-registered by commit `96a2318` (pushed to `origin/exp/E000025-r2` before the first final run).

## Why this revision exists

Version 1 (E000025) stays unchanged. The critical review of 2026-12-22 (`docs/rigor-checklist.md`) found that the pre-registered equivalence within 5 pp was not shown (90% CI of the difference +0.0 to +5.8), that accuracy was near the ceiling on one question type, and that only 10 synthetic conversations (seeds) were used, all on one file size. This revision keeps the question, the four context layouts, the model and the hypotheses and changes the sample: **40 seeds** instead of 10 (four times as many sessions), and a **second file size** (48 constants, about 1 500 tokens, next to the original 24), so the confirmatory family becomes 4 groups (2 file sizes x 4 or 8 turns) and the larger files leave less room for a ceiling effect. There is no tuning step in this experiment, so the tuning items of the rigor checklist do not apply.

**Replication criterion (decided now):** version 1 is *replicated* if the diff layout uses at most 50% of the tokens of `reread_full` in all four groups and the accuracy difference `diff` minus `reread_full` has the same sign as in v1 (positive) in at least 3 of the 4 groups. Whether equivalence within ±5 pp is shown (90% bootstrap interval inside ±5 pp) is reported per group and decides the wording of the conclusion; it is not part of the replication criterion.

## 1. Intention and hypothesis

A coding agent that edits a file and reads it again puts a full copy of the file into the context on every read, so the context fills with stale versions. Open tools claim large savings by returning only a diff or an "unchanged" marker on a re-read [1, 2]; the claims are self-reported and do not measure whether the model still answers correctly. This experiment compares four ways of showing the file across turns and measures both tokens and answer accuracy.

- **H1 (confirmatory family of 2, one per number of turns, equivalence within ±5 pp):** showing the first read in full and later reads as diffs (`diff`) answers a question about the current value of a constant as often as re-reading the full file every turn (`reread_full`) — the 90% bootstrap interval of the paired difference lies within ±5 pp — while using at most 50% of the tokens.
- **H0:** equivalence not shown, or tokens above 50%; reported as such.
- **Exploratory (not corrected):** `latest_only` (only the most recent full read stays in the context, a masking baseline) and `unchanged_marker` (full file after an edit, a one-line marker when nothing changed); how often the model answers with the stale first value.
- **Pre-registered on 2026-12-23** by the commit named in `experiment.yaml` (`hypothesis.preregistered_commit`), pushed to `origin/exp/E000025-r2` before any tuning or final run (a smoke test may precede it; logged and counted; results unused).

## 2. Methodology

### 2.1 Sessions (synthetic, generated deterministically from seeds)
A settings file of 24 numeric constants (r2 adds a second size of 48 constants) (`K_0` … `K_23`, 100-9999) with filler functions: 53 to 83 lines (mean 64, about 750 tokens) with line numbers. A session has 4 or 8 turns; in each turn the agent edits one or two constants with probability 0.7 (a target constant is edited at least once) and then reads the file. The final question asks for the current value of the target constant, so the model must use the latest edit rather than an older one. Seeds 0-39 × 2 file sizes × 2 session lengths × 12 questions = 1 920 sessions per arm (v1: 240).

### 2.2 Arms
| Arm | What the context shows |
|---|---|
| `reread_full` | the full file at every read (initial plus one per turn) |
| `latest_only` | only the most recent full read |
| `diff` | the initial read in full; later reads as unified-style diffs of the changed lines, or "[no changes]" |
| `unchanged_marker` | the full file after an edit; "[file unchanged since the previous read]" when nothing changed |

### 2.3 Model
Qwen2.5-7B-Instruct, 4-bit AWQ (Apache-2.0), vLLM 0.35 (pinned), greedy decoding, 16 new tokens. An answer is correct if it contains the true current value as a whole number.

### 2.4 Metrics
**Primary:** accuracy and context tokens (`o200k_base`). **Secondary:** answers equal to the stale initial value.

### 2.5 Statistics
Paired by session; bootstrap CIs of the difference (5 000 resamples, seed 1); equivalence by the 90% interval within ±5 pp, separately for each of the four groups (file size × number of turns). No tuning step.

### 2.6 Smoke test
The session generator, the four context layouts and the token counts were run with a stub in place of the model (no model call) to check the code path (the context window is raised to 16 384 tokens for the 48-constant files); the model was not run before the final run, and nothing was changed after the stub run.

### 2.7 Reproduce
Prerequisites (see the main README, "Requirements to reproduce"): `uv`, an NVIDIA GPU, about 20 GB of free disk (venv with PyTorch and vLLM, plus the 5.6 GB model) and a C compiler for Triton plus the Python headers (`Python.h`; the pyproject selects uv's managed Python, which has them, so no `python3-dev` is needed). Install the compiler with `sudo apt install build-essential`; without it `scripts/reproduce.sh` falls back to the versioned `tools/zigcc` shim (the pinned `ziglang` package, no sudo). If you run commands by hand instead of `reproduce.sh`, export `CC="$PWD/../../tools/zigcc"` yourself.

```bash
cd experiments/E000025-r2-delta-context
uv sync --frozen
bash scripts/reproduce.sh      # needs the model in ../../.models (see E000022 README 2.7) and a C compiler for Triton (prerequisites above)
```

### 2.8 Environment
Windows 11 26H2 (build 26300.10253); WSL2 2.4.11.0, kernel 5.15.167.4-microsoft-standard-WSL2; Ubuntu 24.04.1 LTS; NVIDIA driver 621.01; RTX 3060 12 GB.

## 3. Results

Numbers from `scripts/analyze.py` (`results/summary.md`), following the pre-registered plan without deviations: 7 680 prompts (40 seeds x 2 file sizes x 2 session lengths x 12 questions x 4 arms), Qwen2.5-7B-Instruct-AWQ, greedy decoding. Pooled over the four groups: accuracy 99.6% (`diff`), 96.5% (`reread_full`), 96.5% (`latest_only`), 96.2% (`unchanged_marker`); mean tokens 1 081, 5 927, 842 and 4 457; the stale first value was chosen in 1 of 1 920 `reread_full` answers and never in the other arms (pooled figures computed from `results/raw.json`).

### 3.1 Main result

| (Turns, constants) | Arm | Accuracy | Picked the stale (initial) value | Mean tokens | Tokens vs reread_full |
|---|---|---|---|---|---|
| (4, 24) | reread_full | 97.9% | 0.0% | 2934 | 100.0% |
| (4, 24) | latest_only | 98.5% | 0.0% | 582 | 19.8% |
| (4, 24) | diff | 99.6% | 0.0% | 742 | 25.3% |
| (4, 24) | unchanged_marker | 97.1% | 0.0% | 2293 | 78.2% |
| (8, 24) | reread_full | 97.3% | 0.0% | 5288 | 100.0% |
| (8, 24) | latest_only | 99.2% | 0.0% | 582 | 11.0% |
| (8, 24) | diff | 99.6% | 0.0% | 901 | 17.0% |
| (8, 24) | unchanged_marker | 97.3% | 0.0% | 3944 | 74.6% |
| (4, 48) | reread_full | 96.9% | 0.0% | 5553 | 100.0% |
| (4, 48) | latest_only | 93.5% | 0.0% | 1106 | 19.9% |
| (4, 48) | diff | 99.6% | 0.0% | 1264 | 22.8% |
| (4, 48) | unchanged_marker | 97.3% | 0.0% | 4281 | 77.1% |
| (8, 48) | reread_full | 94.0% | 0.2% | 9933 | 100.0% |
| (8, 48) | latest_only | 94.8% | 0.0% | 1098 | 11.1% |
| (8, 48) | diff | 99.6% | 0.0% | 1415 | 14.2% |
| (8, 48) | unchanged_marker | 93.1% | 0.0% | 7310 | 73.6% |

**Confirmatory** (equivalence within ±5 pp, 90% bootstrap CI, per (turns, constants) group; family of 4)

- 4 turns, 24 constants: diff − reread_full = +1.7 pp (90% CI +0.6, +2.9); equivalent; tokens 25.3% of reread_full (≥50% saving).
- 8 turns, 24 constants: diff − reread_full = +2.3 pp (90% CI +1.0, +3.5); equivalent; tokens 17.0% of reread_full (≥50% saving).
- 4 turns, 48 constants: diff − reread_full = +2.7 pp (90% CI +1.2, +4.2); equivalent; tokens 22.8% of reread_full (≥50% saving).
- 8 turns, 48 constants: diff − reread_full = +5.6 pp (90% CI +3.8, +7.5); equivalence not shown; tokens 14.2% of reread_full (≥50% saving).

**Replication check (pre-registered):** version 1 is *replicated* if the diff layout uses at most 50% of the tokens of `reread_full` in all four groups and the accuracy difference `diff` minus `reread_full` is positive in at least 3 of the 4 groups. Both hold: tokens are 25.3%, 17.0%, 22.8% and 14.2% of `reread_full`, and the difference is positive in 4 of 4 groups, so version 1 is **replicated**.

| Group (turns, constants) | v1: diff - reread_full | r2: diff - reread_full (90% CI) | Equivalent within 5 pp, r2 | Tokens vs reread_full, r2 (v1) |
|---|---|---|---|---|
| 4, 24 | +2.5 pp (+0.0, +5.8), not shown | +1.7 pp (+0.6, +2.9) | yes | 25.3% (25.3%) |
| 8, 24 | +2.5 pp (+0.0, +5.8), not shown | +2.3 pp (+1.0, +3.5) | yes | 17.0% (17.0%) |
| 4, 48 | not run | +2.7 pp (+1.2, +4.2) | yes | 22.8% |
| 8, 48 | not run | +5.6 pp (+3.8, +7.5) | no: the diff is better | 14.2% |

Version 1 reported one pooled interval (+0.0, +5.8) for both session lengths with 10 seeds; the r2 intervals are narrower with four times as many sessions. The fourth group fails the equivalence test because full re-reads are less accurate (94.0%) than the diff (99.6%), not because the diff is worse.

### 3.2 Exploratory (uncorrected)

**Exploratory** (95% bootstrap CI of the paired difference)

- 4 turns, 24 constants, latest_only − reread_full: +0.6 pp (-1.0, +2.3)
- 4 turns, 24 constants, diff − latest_only: +1.0 pp (+0.0, +2.3)
- 4 turns, 24 constants, unchanged_marker − reread_full: -0.8 pp (-1.9, +0.0)
- 8 turns, 24 constants, latest_only − reread_full: +1.9 pp (+0.2, +3.5)
- 8 turns, 24 constants, diff − latest_only: +0.4 pp (-0.6, +1.5)
- 8 turns, 24 constants, unchanged_marker − reread_full: +0.0 pp (-1.7, +1.7)
- 4 turns, 48 constants, latest_only − reread_full: -3.3 pp (-6.0, -0.8)
- 4 turns, 48 constants, diff − latest_only: +6.0 pp (+4.0, +8.3)
- 4 turns, 48 constants, unchanged_marker − reread_full: +0.4 pp (-0.8, +1.7)
- 8 turns, 48 constants, latest_only − reread_full: +0.8 pp (-1.9, +3.5)
- 8 turns, 48 constants, diff − latest_only: +4.8 pp (+2.7, +6.9)
- 8 turns, 48 constants, unchanged_marker − reread_full: -0.8 pp (-2.5, +0.8)

- `latest_only` is as accurate as `reread_full` with 24 constants (+0.6 and +1.9 pp) and 3.3 pp worse at 4 turns with 48 constants; with 48 constants the diff is better than `latest_only` by +6.0 and +4.8 pp (the version 1 statement "no demonstrated advantage" holds only with 24 constants).
- `unchanged_marker` stays at 73.6-78.2% of the tokens of `reread_full` with no accuracy gain.
- Accuracy of `reread_full` falls with context size (97.9%, 97.3%, 96.9%, 94.0%); the diff does not (99.6% in three groups, 99.6% in the fourth).

### 3.3 Negative and unexpected findings
- The version 1 advice that keeping only the latest read is "as good as the diff and cheaper" does not extend to larger files: with 48 constants `latest_only` drops to 93.5% and 94.8% accuracy while the diff stays at 99.6%.
- The pre-registered equivalence within 5 pp fails in one group, but in the direction of the diff being better; a test that asks for equivalence cannot show superiority, so the equivalence wording understates the result there.

### 3.4 Threats to validity
- **What the seeds vary.** The 40 seeds vary the generated settings file, the edits and the question target (the data split into sessions); there is no model initialization to vary because the model is fixed and decoding is greedy, so the intervals describe variation over generated sessions, not over models or initializations. All sessions are synthetic with a single question type (the current value of one constant), so the result does not generalize to real coding sessions or to other questions.
- **Tuning.** None: no hyperparameter is tuned, so there are no tuning seeds and no independent tuning draws per arm to report; the four layouts were fixed in advance.
- **Scope.** One 4-bit 7B local model (Qwen2.5-7B-Instruct-AWQ), files of 24 or 48 constants, 4 or 8 turns, answers about the current value only; conclusions apply to this setting only, not to other models, longer sessions or real repositories. Accuracy may still sit near the ceiling for some layouts, which limits what an equivalence verdict shows.
- **Pre-registration.** Plan committed and pushed before the first run; hash in `experiment.yaml`.
- **Replication.** A result that differs from v1 is reported as such, with both versions kept.
- **Results-time caveats.** Accuracy of the diff layout is near its ceiling (99.6%), so the equivalence tests mainly measure how far the other layouts fall; the pooled accuracies quoted above are computed from `results/raw.json` and have no interval of their own. The model ran alone on the GPU; wall-clock time is not an outcome of this experiment.

### 3.5 Findings registered
- **F-110 (positive):** diffs 99.6% against 96.5% for full re-reads with 14-25% of the tokens; positive in 4 of 4 groups, equivalent in 3; supersedes F-062.
- **F-111 (mixed):** diff against latest-only: equal with 24 constants, diff better by 4.8-6.0 pp with 48 constants; supersedes F-063.
- **F-112 (negative):** the unchanged marker saves 22-26% of the tokens with no accuracy gain; supersedes F-064.

## 4. Paper draft

**Abstract.** A coding agent that edits a file and reads it again fills its context with copies of the file. Version 1 compared four layouts on 240 synthetic sessions per arm and could not show equivalence within 5 pp between diffs and full re-reads. With 40 seeds and a second file size (1 920 sessions per arm, local 4-bit 7B model), diffs answered 99.6% of questions about the current value against 96.5% for full re-reads with 14-25% of the tokens; the difference is positive in all four groups, equivalence holds in three and fails only where full re-reads degrade.

**Discussion.** Stale copies cost tokens and, with larger files and more turns, accuracy: full re-reads fall from 97.9% to 94.0% while the diff layout does not move. Keeping only the latest read was as good as the diff in version 1 and still is with small files, but not with 48 constants, so the earlier advice needs the file size as a condition. All of this is for one synthetic question type and one model; the sessions are generated, not taken from real repositories.

**Conclusion.** When an agent re-reads an edited file, return a diff against the previous read; do not keep full stale copies, and do not rely on latest-only for larger files without checking.

## 5. Relevance score

Both dates: 2026-12-24. ERS = **2.60** (N 2.0, E 3.5, R 3.0, TRL 3 -> T 1.25, A 2.0, C 3.5).

| Criterion | Score | Justification |
|---|---|---|
| N novelty | 2.0 | Diff re-reads, masking of stale observations and stale-snapshot handling already exist in open tools and recent papers (a study that masks only observations of later-edited files, CORVUS on stale file snapshots); the 2026-12-24 searches (snippet-level) found design notes and bug reports but no controlled comparison of diff re-reads, full re-reads and latest-only on answer accuracy across file sizes, so the contribution is a measurement extension. |
| E evidence | 3.5 | 1 920 paired sessions per arm (40 seeds, two file sizes, two session lengths) with 90% bootstrap CIs; version 1 is replicated: the diff layout uses 14-25% of the tokens and is more accurate than full re-reads in all four groups (+1.7, +2.3, +2.7, +5.6 pp), equivalence within 5 pp is confirmed in three groups and not shown in the fourth only because the diff is better (CI +3.8 to +7.5); synthetic sessions, one question type and one quantised 7B model limit the scope. |
| R reproducibility | 3.0 | Pinned uv.lock, deterministic session generator, committed code, plan pushed before the first run (commit 96a2318); about 4.1 h of summed run time on one consumer GPU used alone; needs a 5 GB model and a C compiler for Triton; one-command script, but not run from a clean clone and vLLM output is not guaranteed bit-identical across hardware. |
| T readiness | TRL 3 (T = 1.25) | Experimental proof of concept on synthetic sessions. |
| A applicability | 2.0 | Practical gain: returning a diff instead of a full copy when an edited file is read again keeps accuracy while using 14-25% of the tokens, but the sessions are synthetic with one question type, so the usable gain in real agent harnesses is not measured. |
| C timeliness | 3.5 | Context growth and stale file snapshots in coding agents are an active topic (2026 papers found in the search). |

Search queries: "coding agent file re-read return diff instead of full file context tokens accuracy edited file stale context"; "observation masking vs diff-based context for LLM agents file edits long context accuracy degradation stale copies".

<!-- BEGIN:ers-validation (generated by tools/validate_ers.py) -->

### 5.1 ERS validation: WARN

`tools/validate_ers.py` run on 2026-12-24: recomputes the ERS, checks that each justification cites this experiment's own evidence, and compares the six sub-scores with the previous 5 experiments to detect carried-over scores.

| Experiment | N | E | R | TRL | T | A | C | ERS (conclusion) |
|---|---|---|---|---|---|---|---|---|
| E000021 | 1.0 | 2.0 | 4.0 | 3 | 1.25 | 2.5 | 3.0 | 2.15 |
| E000022 | 2.0 | 3.0 | 3.0 | 3 | 1.25 | 3.5 | 3.5 | 2.70 |
| E000023 | 2.5 | 3.0 | 2.5 | 3 | 1.25 | 3.0 | 3.5 | 2.68 |
| E000024 | 1.5 | 3.0 | 3.5 | 3 | 1.25 | 3.5 | 3.5 | 2.65 |
| E000025 | 2.0 | 2.5 | 3.5 | 3 | 1.25 | 3.5 | 3.5 | 2.65 |
| **E000025-r2 (this)** | 2.0 | 3.5 | 3.0 | 3 | 1.25 | 2.0 | 3.5 | 2.60 |

- WARN: T: justification is a near duplicate of E000022 (Jaccard 0.80)  [+2 more previous experiments]
- WARN: R: sentence identical to E000025: "needs a 5 GB model and a C compiler for Triton;..."
- WARN: T: justification text identical to E000025

<!-- END:ers-validation -->

## 6. References
See `experiment.yaml`; same references as E000025, plus the two found in the 2026-12-24 search.
