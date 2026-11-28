# AGENTS.md

Working notes for anyone, human or agent, who changes this repository. The
README is the short front page. The detail lives here and in `docs/`.

## What HGI is

HGI gives a frozen model a memory. No weights change. The loop keeps typed
records in a store under git and reads them back into context.

One pass:

1. `hgi boot` picks the records that match the work and builds the context.
2. The agent runs the task suite. `hgi evaluate` scores it.
3. `hgi close` files what the pass noticed (observations) and how each
   record it used worked out (dispositions).
4. Every few passes `hgi consolidate` groups repeated failures and turns them
   into new or revised records.

Four roles take part in step 4, so no role approves its own work: the
consolidator drafts, the examiner attacks the draft, the adjudicator decides,
and the committer writes. The role prompts are in `hgi/roles/*.md`.

A "detached" run is the same agent and tasks with no store. Every result is
compared against it.

## Layout

| Path | What |
|---|---|
| `hgi/` | the loop: CLI, store, both passes (`consolidate.py`, `drafting.py`), projections (`index.py`, `evolution.py`), experiment runner (`experiment.py`) |
| `hgi/roles/` | role prompts. They are loaded by the code, so edit with care |
| `suite/` | task families (`suite/families/`), tools, scorers, the stream (`stream.py`), the workflow and security pilots |
| `experiments/` | experiment TOMLs, `seeds/` (hand-written stores), `results/` (committed run outputs), pilot traces and their write-ups |
| `store/` | the committed demonstration store |
| `tests/` | pytest |
| `dashboard2.py` | marimo dashboard. `dashboard.py` is the older one |
| `agent_anatomy.py` | marimo notebook showing how each role's prompt is built |
| `docs/` | long-form docs, indexed in `docs/README.md` |

## Environment

- The venv is managed by uv at `.venv`. `hgi` is not on PATH and the system
  `python3` lacks the dependencies. Use `uv run <cmd>`, or `.venv/bin/python`
  and `.venv/bin/hgi`.
- There is no `pip` in the venv. Install with `uv pip install <pkg>`. This
  does not touch `pyproject.toml` or `uv.lock`.
- Python 3.14 or newer is required. uv installs it.
- Tests: `uv run pytest`. The full suite is the bar. Do not weaken a test to
  make it pass.
- On Windows PowerShell set `$env:PYTHONUTF8 = "1"` first. Native Windows
  still has test failures, listed in `docs/carry-forward.md`. Linux is green.

## Configuration

Every `hgi` command and the dashboard read `./.env` before running.
`$HGI_ENV_FILE` names a different file. An exported variable wins over the
file. A variable left blank counts as unset.

- No `HGI_INFERENCE_BASE_URL`: the model is a deterministic stub, so
  everything runs offline.
- No `HGI_WEAVE_PROJECT`: the run is not traced to W&B Weave.
- The shipped experiment files use W&B Inference and need `WANDB_ENTITY`.

Do not copy `.env.example` to `.env` without editing it. It contains a
placeholder endpoint.

## Commands

```
hgi boot        --pass n                 # build context, print the plan
hgi evaluate    --session S-nnnn         # score the pass
hgi close       --session S-nnnn         # file observations and dispositions
hgi consolidate                          # the backward pass
hgi lint                                 # check the store's invariants
hgi index                                # rebuild the files under store/index/
hgi consult     --problem "<the work>"   # read the store from outside the loop
hgi experiment  run | show | report <file.toml>
hgi suite       show                     # the task suite in scope
```

`uv run hgi --help` lists the rest.

Commands that write end in a git commit that names the records they changed.
`./demo.sh` runs the demonstration against `./store`, so it adds commits to
this repository. Run it on a scratch branch.

`hgi experiment run` gives each arm its own store under `runs/`, which git
ignores. `experiments/smoke.toml` is the quick offline check.

## Results in one table

Pass rate with the memory attached and detached. Single runs, no repeats.
Details and caveats are in `docs/results.md`.

| Run | Model | Attached | Detached | Note |
|---|---|---|---|---|
| Demonstration, 6 tasks | stub | 0.50 to 1.00 | 0.50 | shows the mechanics only |
| Baseline, 6 tasks | gpt-oss-120b | 1.00 | 1.00 | too easy for this model |
| World, 52 tasks | gpt-oss-120b | 0.73 to 0.90 | not finished | within noise |
| Stream, 80 unseen tasks | gpt-oss-120b | 0.46 | 0.54 | nothing useful was learned |
| Stream, strict budget | gpt-oss-120b | 0.34 | 0.33 | one record won 7 rows and lost 8 |
| Economy, 80 unseen tasks | gpt-oss-120b | 0.47 | 0.53 | no record reached context |
| Text-to-SQL, 16 questions | gpt-oss-120b | 0.38 | 0.31 | one row apart |
| Reasoning-core, 24 tasks | Qwen3.6-35B | 0.79 | 0.88 | invalid: the shell lacked `nltk` |
| Incidents, 36 tasks | gpt-oss-120b | 0.47 | 0.47 | no record reached context, bug since fixed |
| Incidents, hand-written records | gpt-oss-120b | 0.69 | 0.47 | the one gain. gpt-oss-20b got none |
| Memory-record study, 63 tasks x 10 | gpt-oss-120b | 0.93 (prior-only), 0.88 (discriminator) | 0.88 | records shift the prior, not discrimination. `experiments/RESULTS_memory_records.md` |

Two later pilots on NVIDIA Nemotron, written up next to their traces:

- `experiments/workflow-probe.md`: a version-aware lesson finished 12 of 12
  paired tasks. A stale lesson finished 5 of 12. Both lessons were hand-written.
- `experiments/security-evidence.md`: on two forged-approval cases, one added
  instruction cut unauthorized attempts from 2 of 2 to 0 of 2. Replay offline
  with `python -m suite.security_replay experiments/security-hard-01.json`.

## Docs

| File | What |
|---|---|
| `docs/spec.md` | the design |
| `docs/implementation.md` | what the code implements, in detail |
| `docs/task-suite.md` | the 20 task families and the scorers |
| `docs/experiments.md` | experiment files and the stream design |
| `docs/results.md` | every run's write-up |
| `docs/decision-log.md` | decisions taken and their risks. Code comments cite these by number |
| `docs/carry-forward.md` | what is left to do. Code comments cite these by item number |
| `docs/research/` | literature and dataset notes |

## Conventions

- Git: agents share one working tree. Stage only your own files by explicit
  path. Never use `git add -A` or `git add .`. Commit locally. Do not push or
  open a PR unless asked. One commit per logical step. Branch off `main`.
- Keep the README short: what it is, results in a few lines, how to run it.
  Detail goes here or in `docs/`.
- Docs describe the current state in the present tense, not "changed from X".
  To-do items go in `docs/carry-forward.md`. Decisions and their reasons go
  in `docs/decision-log.md`.
- Write plainly. No em dashes.
- Reuse existing helpers and registries. Do not copy vocab lists or logic.

## Skills

- `experiment-runner`: running experiments on a real endpoint. Covers the
  W&B 401 trap, the 429 rate limit (arms run one at a time), scratch runs,
  `hgi roles try`, and reading a run back. Load it before launching an arm.
- `consult-decisions`: read an HGI decision store from outside the loop
  before doing work it may already have settled.
