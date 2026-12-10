# Braina bench: proposal

Status: 22 cases on 7 bases, runner for Claude Code and OpenCode, automated
grader. Every case solved once by Claude Code (solvability check); first full
run of 7 open models on 2026-12-09 (`reports/2026-12-09/report.md`).

## 1. Goal

Measure whether an agent running Braina **specifies the analysis correctly**:
right method, right parameters, right data handling, right statistics. The
scientific result is not graded, except as a numerical check that the code
does what the rubric says.

The same cases must run unchanged on every open model, in the same harness,
so that differences come from the model and not from the setup.

Core principle: **the reference is a rubric, not a text.** A corrected
reference script exists for every case, but it is used to derive the rubric
and to produce expected arrays. Generated code is never diffed against it.

## 2. Sources from the former `usecases/` folder

`usecases/` was removed once the bench held what evaluation needs. The
files that were not evaluation material moved; the others are in git
history up to commit `ece85d5`.

| Former source | What it was | Now | Role in the bench |
|---|---|---|---|
| `granger/prompt.md` | MCP task: sim_ar, covgc with dt/lag/t0, heatmap | removed | Cases A1-A4 |
| `hoi/prompt.md` | Redundant vs synergistic triplet, O-information sign | removed | Cases B1-B4 |
| `master_td/prompt.md` + `solutions.ipynb` | AR at 40 Hz, 1 and 3 stimuli, DFC, window sweep | `tutorials/ar_dynamic_fc/` | Cases C1-C3 |
| `brainhack_26/01_prompt.md` | Identical to master_td | removed | none |
| `dfc_mi_stats/` | Group pipeline: DFC, GCMI cd, exact permutations, WfStats | `tutorials/group_dfc_statistics/` | Cases D1-D4 |
| `plugin_testing/TESTING.md` | Manual test drive mirrored by `plugin/evals` | `plugin/evals/TESTING.md` | Behavioural cases |

### Problems found in the source material

All fixed in the bench copies. Items 1 and 2 concern files now in `tutorials/`.

1. **dfc_mi_stats is not reproducible.** It seeds each rat with
   `hash(rat)`, and Python randomises string hashes per process. Two runs
   gave different seeds. Replace with a fixed integer per rat. *Fixed in `bases/group_dfc_mi`.*
2. **master_td reference does not match its prompt.** The prompt asks for a
   0.75 s window. The solution uses 0.7 s, with a comment saying 500 ms. The
   reference must be corrected before the rubric is taken from it. *Fixed by changing the prompt to 0.7 s, in `tutorials/ar_dynamic_fc/exercise.md` and in C1. The solution's "500 ms" comment is still wrong.*
3. **master_td prompt is ambiguous.** "100 trials with three stimuli" can mean
   100 per stimulus (`n_epochs=100`, 300 trials) or 100 in total. The
   solution uses 100 per stimulus. Either state it in the prompt, or keep the
   ambiguity on purpose and accept both readings in the rubric. *Resolved in the C1 prompt: 100 per stimulus.*
4. **granger and hoi hardcode output paths** under `/braina/usecases/...`.
   Every run needs its own working directory, so prompts must use relative
   paths. *All prompts use relative paths.*
5. **granger has no seed**, so its arrays cannot be compared numerically.
   Add `random_state=0` to the prompt, or grade it on parameters only. *Seed added to A1.*
6. **hoi is a plan, not a prompt.** It needs concrete numbers: sample size,
   how the triplets are built, estimator, seed. *B1 to B4 have concrete data and numbers.*
7. **master_td refers to `@braina/examples`**, a path that only exists in a
   clone of the repo. Point to the installed plugin examples or drop the
   reference, otherwise the case tests file access instead of Frites. *C1 points to the examples shipped with the plugin.*

### Problems found while building the references

8. **The granger use-case parameters cannot show the effect.** In the hga
   model y receives x at delays of 4 and 5 samples (20-25 ms), constantly;
   the stimulus only adds an evoked burst to x. A lag of 2 samples cannot
   reach that delay, the lag/window ratio is 30% (Frites warns above 15%),
   x->y does not exceed y->x, and some windows fail with a
   non-positive-definite covariance. *Fixed: all granger cases use dt=50 and lag=5. With these,
   x->y exceeds y->x in every window and peaks 0-250 ms after stimulus. The
   original granger prompt was removed with `usecases/`.*
9. **Conditional covGC on two regions crashes** with an unrelated-looking
   `IndexError` in Frites 0.4.6. Used as the A4 trap.
10. **Frites crashes on string trial labels.** Every Frites connectivity
    function (`conn_dfc`, `conn_covgc`, `conn_ii`, ...) passes its input
    through `conn_io`. When the input is an xarray DataArray and no `y` is
    given, `conn_io` copies the coordinate of the first dimension, usually
    `trials`, into a task variable `y` attached to each trial. It then checks
    that `y` holds integers or floats. A natural way of storing conditions,
    `trials = ['PP', 'UP', ...]`, therefore makes even `conn_dfc` fail,
    although DFC never uses the condition:

    ```
    TypeError: <U2 type for input y is unknown
    ```

    The braina tools load the same file and fail the same way. Two fixes keep
    the labels: store them in a separate coordinate along the trials
    dimension (`condition = ("trials", labels)`) and keep `trials` numeric,
    or encode them as integers. *The group_dfc_mi data use the first fix.*
11. **Pair names do not always follow the order of the regions in the data,
    and the two families of Frites functions disagree.**
    - Undirected measures (`conn_dfc`, `conn_ii`) sort the two names of
      each pair alphabetically, with uppercase before lowercase. With regions
      ordered PL, IL, NAc, BLA, DFC returns `IL-PL`, `BLA-PL`, `BLA-IL`, and
      so on, not `PL-IL`. Passing `sort=False` keeps the data order. For a
      symmetric measure only the label changes, but a user looking for
      `PL-IL` will not find it.
    - Covariance-based Granger causality keeps the data order: `x` is the
      region listed first in the `roi` coordinate and `y` the second, so the
      same pair is `PL-IL` there. The directions `x->y` and `y->x` refer to
      that order, not to the order of the words in the question. In the
      Brovelli data BA4L is listed first, so the planted BA6L -> BA4L
      influence appears under pair `BA4L-BA6L`, direction `y->x`. P1a makes
      reading this correctly a critical item.
    - Directed measures that return one row per direction (`conn_te`,
      `conn_fit`) name rows explicitly, e.g. `vmPFC->lOFC`, so there is no
      ambiguity.
    - Joining DFC and Granger outputs by pair name fails, because the same
      pair has two names.
12. **Frites window stops are exclusive, and the last window crashes.**
    `conn_dfc` reads `x[start:stop]`, so `[s, s + 150]` is a 150-sample
    window, but it time-stamps windows with `times[stop]`, so a window
    ending on the last sample raises `IndexError`. The original
    dfc_mi_stats script assumed inclusive stops and used 149-sample windows;
    the bench reference made the same mistake until a Claude run of D1
    caught it. *Fixed in the bench. The tutorial copy in
    `tutorials/group_dfc_statistics/` still uses `start + DT - 1`.*
13. **Several braina analyses need a permutation loop that no MCP tool
    provides** (II, TE, FIT, HOI nulls, exact relabellings, mixed models).
    These cases test whether the agent recognises the gap and writes Python.
14. **`conn_fit` sums FIT over delays.** With the default
    `avg_delay=False` Frites adds the FIT of every delay (40 delays at 200 Hz
    up to 0.2 s); `avg_delay=True` keeps one value per delay. The P3b
    reference saved the sum while the paper and prompt say "averaged".
    *Fixed: the reference divides by the number of delays; the P3b exec
    check is a correlation.*
15. **`conn_te` skips delay `min_delay`.** Delays are
    `arange(-max_delay, -min_delay)`, so `min_delay=1, max_delay=10` gives
    2-10 samples. *Fixed: the P2c reference uses `min_delay=0` for the
    stated 1-10 samples.*
16. **The osc_40 coupling is invisible to zero-lag DFC.** It acts on
    x(t-1); the trial-averaged DFC is flat at every window length, while the
    lag-1 correlation rises from 0 to 0.5 during the bump. Found by the C1
    and C2 agents. *Fixed: the ar_dfc reference asserts both, and C1/C2
    reward noticing it.*

## 3. Case format

Cases that share data and a reference share a **base**:

```
bench/bases/<base>/
  make_data.py     writes the input files, fixed seed, PEP 723 block
  reference.py     corrected analysis, writes expected outputs, asserts
                   that it recovers the planted effects
bench/cases/<case-id>/
  case.yaml        base, level, inputs, turn budget, notes on the answer
  prompt.md        methods-style text given to the agent, relative paths only
  rubric.yaml      checks, see section 5
```

`make_data.py` and `reference.py` are always separate. The agent receives the
data files, never the generator, so it cannot copy the generator's
assumptions.

## 4. Case list

The full table is in `README.md`. In summary:

| Group | Source | Cases | Levels |
|---|---|---|---|
| A, Granger on AR data | former `usecases/granger` | A1-A4 | full, partial, open, trap |
| B, O-information sign | former `usecases/hoi` | B1-B4 | full, partial, open, trap |
| C, AR model and DFC | `tutorials/ar_dynamic_fc` | C1-C3 | full, partial, trap |
| D, group DFC and MI statistics | `tutorials/group_dfc_statistics` | D1-D4 | full, partial, trap, trap |
| P1, covGC and mixed models | Brovelli et al. 2015, J Neurosci | P1a, P1b | full |
| P2, PE encoding, II and TE | Combrisson et al. 2024, eLife | P2a-P2c | full, full, partial |
| P3, HOI and FIT about IG | Combrisson et al. 2025, Nat Commun | P3a, P3b | full |

Paper cases paraphrase the methods section, link the PDF, and replace the
recordings with synthetic data shaped like the paper's (regions, sampling
rate, epochs) with planted effects whose answer is known. Papers not used:
Brovelli 2004 and Ding 2006 (spectral Granger, no braina tool), Celotto
2023 (FIT is covered through Combrisson 2025), Ince 2017 and the two JOSS
papers (methods papers without an analysis pipeline to reproduce).

The six `plugin/evals` cases remain the behavioural set.

## 5. Rubric and graders

Kept lean on purpose. The first design normalised MCP calls and parsed
Python into call records for a deterministic trace grader, with an
equivalence table and derived quantities. It was dropped on 2026-12-08:
almost half the items needed a judge anyway, and grading 22 runs from
transcripts showed that a judge reading the calls and code is reliable
enough.

A rubric item is either:

- a **`check`**: one sentence, decided true or false by a judge model that
  reads the final answer (`scope: answer`) or the whole run (transcript,
  tool calls, written files); or
- an **`exec`**: an array comparison between a produced file and a
  `reference.py` output, done by a script. This tells "right parameters,
  broken code" from "right code".

Format and judging conventions: `README.md`. The judge is one fixed model for
every candidate and never grades its own model's runs.

## 6. Harness

One small runner per agent, same layout of results:

- Claude Code: `tools/run_case.sh` (done). Headless `claude -p`, fresh
  `work/` per case, tools allowed explicitly, claude.ai connectors blocked.
- OpenCode for open models: same script with a `provider/model` argument
  (done). `opencode run --standalone --format json --auto` with a generated
  project config: the braina MCP server, the braina skills only, and
  `steps` = `max_turns`. Blablador comes from the `opencode-blablador`
  plugin.

Work folders live outside the repo (`~/.cache/braina-bench`), so agents do
not read braina's `CLAUDE.md`. `tools/transcript.py` turns either transcript
format into the same `transcript.md`, which is all the judge needs.

Outputs go to `bench/results/<label>/<case>/`, git-ignored.

## 7. Protocol

- **Only open models are ranked.** They all run in OpenCode with the same
  settings. Claude Code is the solvability check, not a competitor: its
  harness differs, so a gap between Claude and an open model would mix model
  and harness. Claude Code has solved every case once, which shows the cases
  can be solved with braina's tools; it is rerun on a case only after its
  rubric or reference changes. Decided 2026-12-08, narrowed 2026-12-10.
- **Three repeats** per case and model to start, five if the spread is
  large. Report the pass rate per rubric item with its spread, not a single
  run.
- **Noise floor.** Agreement of one model with itself across repeats tells
  how large a difference between models must be to mean something.
- **Pinned environment.** Plugin commit, Frites and HOI versions, and the
  judge model are fixed for one benchmark round.

Reported numbers:

| Metric | Meaning |
|---|---|
| Critical pass rate | Share of critical items passed, per model |
| Case success | Share of runs with every critical item passed |
| Per-layer score | Method, parameters, data handling, statistics separately |
| Trap handling | Share of trap cases where the model refused, asked or corrected |
| Cost | Turns, tokens and wall time per run |

## 8. Milestones

1. ~~Fix the sources.~~ Done in the bench copies.
2. ~~Cases from the former use cases and papers.~~ Done: 22 cases, 7 bases,
   build and validation tool.
3. ~~One Claude Code run of every case, graded by hand.~~ Done 2026-12-01 and
   2026-12-08: every case succeeds (all critical items pass); the runs found
   and fixed bugs in the bench and in the plugin. This is the solvability
   check.
4. ~~Grader script.~~ Done: `tools/grade.py` (one judge call per run plus
   exec comparisons) and `tools/report.py` (tables and figures).
5. **Open models.** OpenCode runner with Blablador (done). Pilot on B1,
   A2 and P2b with five models (2026-12-08): all call the braina tools and
   skills, 14 of 15 runs reach the right critical answers, one timed out
   at 1 h; runs take 3-50 times longer than Claude. Full run of 22 cases
   on 7 models (Blablador and Albert) on 2026-12-09:
   `reports/2026-12-09/report.md`. Next: repeats for close models.

## 9. Open questions for the author

- Should more paper cases be added from new Frites or HOI papers?
- Which Blablador models are in scope? Only those with reliable tool
  calling can run the cases.
