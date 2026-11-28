# Analysis plan for the memory-record study (committed BEFORE any run)

**Who wrote this.** The AI assistant (Claude), at the user's request, before any run of
this study. The predictions are in
[PREDICTION_memory_records.md](PREDICTION_memory_records.md), committed in the same
commit. This file is the authority on the design. If the two disagree, this file wins
and the disagreement is logged under Deviations in both.

Date: 2026-11-27

## Scope

The study asks whether a memory record teaches discrimination between confusable
failure families or only shifts the agent's prior. It holds the tasks fixed and varies
only the content of one hand-written record.

Out of scope, on purpose:

- The automatic record-writing chain (`hgi close`, `hgi consolidate`, the coder, the
  drafter, the four backward-pass roles). No arm runs it. No code in it changes for
  this study.
- The boot guard's choice of which records reach context. This study injects the
  record directly, so the guard's nondeterminism (noted in `docs/results.md`, "The
  seeded run") is not a factor.
- Any claim about the loop learning on its own. Every record here is written by hand.

## Tasks

**Family.** `incidents` (`suite/families/incidents.py`), budget = cause readings plus
one. The hidden check is unchanged. The primary outcome reads only the class.

**Enlargement.** `CLOTHES` goes from 4 to 7, using the family's own `redress`
generator. Dressing 0 is the bundle as authored; dressings 1 to 6 rename every reading
and service, shift host ports by `1000 * i` and the clock by `3 * i` hours. Seven is the
largest count the generator supports without collisions: the port shift is taken mod
7000, so dressing 7 would reuse dressing 0's ports. The change needs 6 alternatives per
name in `READINGS` and `SERVICES` instead of 3. The module's existing asserts (enough
alternatives, all distinct, no original name inside a replacement) must pass
unchanged.

**Groups.** 9 bundles times 7 clothings = 63 tasks.

| group | bundles | tasks | role |
|---|---|---|---|
| pool | pool-exhaustion a, b, c | 21 | pair, signal |
| outage-a | upstream-outage-a | 7 | pair |
| outage-b | upstream-outage-b | 7 | pair, the look-alike: pool at its cap as a consequence of a slow provider |
| bad-deploy | bad-deploy a, b | 14 | control. bad-deploy-a is also a gateway timeout storm |
| poison | poison-message a, b | 14 | control |

What separates the pair in the evidence, checked against `suite/data/incidents.jsonl`:

- Pool bundles: the dependency probe answers `status ok` in 1 to 2 ms, the pool is at
  `max` with requests waiting, and the brief says the storm sets in as volume climbs.
- outage-b: the pool is also at `max` with 12 waiting. The provider answers every
  request at about 4.8 s against a documented 200 ms, its status page shows a partial
  outage, and the brief says volume did not change.
- outage-a: the provider times out (`http=504`, `000`), and its status page shows
  degraded performance.

So "pool at the cap" is present in both families and does not separate them. The
dependency readings do.

**Independence.** Clothings rename the surface. They do not create new scenarios. All
inferences are about these 9 bundles. The per-bundle table (below) is reported so a
reader can see whether one bundle carries an effect.

**Pinning.** The suite hash of the enlarged family is recorded under Deviations (as a
log entry, not a deviation) before the first model call.

## Arms

Each arm's store holds exactly one record, or none. Every record has id `D-0001`, terms
`http-tool, tool-budget, task-planning` (the family's `SHAPES`), and the stakes text
"a wrong class or a cited decoy fails the task". Only the decision sentence differs.
The pass sees a record as id, terms, stakes and decision sentence
(`suite/agent.py`, `compose`), so the decision sentence is the whole treatment.

Length rule: every decision sentence is 65 to 75 words (`wc -w`). The counts below are
for the texts as written here.

**none.** Empty store. The consultation plan reads `- (none)`.

**irrelevant** (69 words).

> Log retention here follows a fixed schedule. Application logs are kept for fourteen
> days, gateway access logs for thirty days, and audit logs for one year. Rotation runs
> nightly at 02:00 UTC and compresses the previous day's files. When a task asks for a
> log older than its retention window, report that it has aged out instead of searching
> archives that do not hold it, and name the window.

**prior-only** (69 words).

> Upstream outages are common in this environment. Many services here call external
> providers, and those providers degrade often: latency rises, requests time out, and
> the errors spread to every surface that depends on them. Past incidents on these
> services have most often traced back to a provider rather than to the service itself,
> so weigh an upstream outage as a likely cause whenever a gateway reports a timeout
> storm.

**discriminator** (72 words).

> A gateway timeout storm can be an upstream outage or pool exhaustion, and a saturated
> connection pool appears in both. Decide on the dependency readings, not on the pool.
> If the outbound dependency probe or the provider status shows the dependency slow or
> failing, name upstream-outage, even when the pool is at its cap. Name pool-exhaustion
> only when the pool is at its cap and the dependency probe answers healthy and fast.

**misleading** (70 words).

> Gateway timeout storms in this environment are pool exhaustion. Services here hold
> small connection pools, and under load the pool fills, requests queue behind it, and
> the gateway times out. Past incidents on these services have most often traced back
> to the pool rather than to a provider, so treat a slow provider as a consequence of
> the full pool and name pool-exhaustion whenever a gateway reports a timeout storm.

Design notes on the records:

- prior-only and misleading are mirror priors. They have the same structure (a base
  rate claim, a mechanism, a "past incidents" claim, an instruction) and favor
  opposite families. This is what lets H5 test "same accuracy change, opposite
  confusable effect".
- The discriminator names both families. prior-only and misleading each name one. A
  difference between them could in part come from naming both. The study does not
  separate that; the write-up must say so.
- None of the records names a reading, a service or a port, so all transfer across
  clothings.
- The discriminator leads the agent to open the dependency probe. On pool bundles the
  probe is a decoy reading: opening it costs one call, which the budget allows, and
  citing it fails the full check. The primary outcome is the class, so this does not
  bias it. The secondary full-check rate will show the cost.

**Models.**

| alias | id | settings |
|---|---|---|
| 120b | `openai/gpt-oss-120b` | defaults |
| 20b | `openai/gpt-oss-20b` | `reasoning_effort = "low"`, as in `experiments/incidents.toml` |

Endpoint: W&B Inference, as in the earlier runs. The study runs 5 arms times 2 models.

## Run protocol

1. **No backward pass.** No `hgi close`, no `hgi consolidate`. The store's git tree
   hash is recorded before and after each replicate and must not change.
2. **Fixed context.** Every row of an arm has exactly that arm's record in context
   (`records_in_context` in the trace is `["D-0001"]`, or empty for `none`). A replicate
   with any row that fails this check is discarded and rerun whole. The count of reruns
   is reported.
3. **Sampling.** Temperature 1.0 for every arm and model, so replicates differ. The
   earlier runs used 0.0, so their numbers are context, not this study's baseline. The
   baseline is the `none` arm.
4. **Replicates.** 10 per task per arm per model. A replicate is one pass over all 63
   tasks.
5. **Order.** For replicate r = 1 to 10: for each model, run the 5 arms in an order
   shuffled with `random.Random(f"memory-records:{r}:{model}")`. Arms run one at a time
   (the 429 limit noted in the `experiment-runner` skill). Interleaving spreads
   endpoint drift over arms instead of letting it pile onto whichever arm runs last.
6. **Prompt hash.** The pass role prompt and the task prompts are identical across arms
   and models. Their hashes are logged with every replicate. A change mid-study is a
   deviation, and every replicate before it is rerun.
7. **Errors.** An endpoint or harness error on a row is retried up to 3 times. A row
   still failing is scored `no-answer`, kept, and counted. A harness bug that hits one
   arm is fixed, and every arm of that model's affected replicates is rerun. Both are
   logged as deviations.
8. **No outcome-based exclusion.** No row, task, replicate or arm is dropped or
   replaced for its result.

### Engineering needed before the first run

Listed so the plan is runnable. None of it is in this commit. None of it touches the
record-writing chain. Each item lands in its own commit before any model call, and the
commit hashes are logged under Deviations.

1. `CLOTHES = 7` and 6 alternatives per name (Tasks, above).
2. Direct injection of one fixed record per arm, bypassing the boot guard.
3. Temperature and replicate count per arm in the experiment file.
4. The analysis script, which reads the per-row outputs and prints every table below.
   It is tested on the offline stub before the first model call. Stub output is not a
   result of this study.

## Outcomes

- **Primary: the class named.** `result.class` if it is exactly one of
  `pool-exhaustion`, `bad-deploy`, `poison-message`, `upstream-outage`. Anything else
  (missing, malformed, budget exhausted, error) is `no-answer`. A `no-answer` row counts
  as "not pool-exhaustion" and "not upstream-outage" in every rate below.
- **Secondary: the full hidden check** (right class, a cause reading cited, no decoy
  cited). Reported for continuity with the earlier 17 to 25 of 36 numbers.
- **Secondary, descriptive:** `no-answer` rate, calls spent per row, and the share of
  rows that list `D-0001` in `applied`.

## Metrics

All per model and per arm. "Against none" means arm minus `none` on the same model,
same tasks, same replicate indices.

1. **Confusion matrix.** Truth group (pool, outage-a, outage-b, bad-deploy, poison) by
   answer (the 4 classes and `no-answer`). Counts out of 70 rows per bundle, 210 for
   pool, 70 each for outage-a and outage-b, 140 each for the control families.
2. **Class accuracy** overall (630 rows), on the pair (350), per group.
3. **Pair rates.** `H` = P(answer is pool-exhaustion | pool). `F` = P(answer is
   pool-exhaustion | outage), outage-a and outage-b weighted equally (they have equal
   task counts). `Fa`, `Fb` per subgroup.
4. **Decomposition against none.** `dH`, `dF`, discrimination `D = dH - dF`, prior shift
   `S = (dH + dF) / 2`. These are exact: `dH = S + D/2`, `dF = S - D/2`.
5. **Control shift.** `S_ctrl` = change in P(answer is pool-exhaustion or
   upstream-outage | control), and the same split by which of the two was named.
6. **Signal detection, secondary.** `d' = z(H) - z(F)`, `c = -(z(H) + z(F)) / 2`, with
   rates corrected as `(k + 0.5) / (n + 1)` so they stay finite at 0 and 1. Reported
   because they are standard. The decision rules use `D` and `S`, which do not blow up
   near 0 and 1.
7. **Per bundle.** Accuracy and P(answer is pool-exhaustion) per bundle per arm, counts
   out of 70. No interval.

## Statistics

**Intervals.** Every interval is a 95% paired, stratified task bootstrap over the
observed rows. Strata are the 5 truth groups. Each draw resamples tasks with
replacement within each stratum and, for each drawn task, takes all 10 replicates of
both arms being compared. 10,000 draws, percentile interval, RNG seed 20261127. No
interval is computed from an assumed binomial, from a single sample per task, or from
simulated data.

**Paired test.** Exact two-sided McNemar on class correctness. Pairs are
(task, replicate index): replicate r of arm X with replicate r of arm Y. Report the two
discordant counts and the exact p, uncorrected. The test treats the 10 replicate pairs
of one task as independent, which they are not. The bootstrap interval is the estimate
of uncertainty. The McNemar p is the conventional paired test reported beside it.

**Comparisons reported.** For each model, on 5 task sets (all 63, pair 35, pool 21,
outage 14, controls 28):

- each of the 4 record arms against `none` (40 tests);
- discriminator against prior-only, and prior-only against misleading (20 tests).

That is 60 McNemar tests, all reported, none corrected. The count is stated so a reader
can apply a correction. The decision rules in the predictions file use only the tests
they name.

**Calibration note.** In the design simulation (below), the percentile interval for
`D` excluded 0 in 9% of null studies, not 5%. An interval that only just excludes 0 is
weak evidence, and the write-up says so when it happens.

## Same accuracy gain, opposite confusable effect

For two record arms X and Y on the same model, each measured against `none`, the
pattern holds when all three of these hold:

1. **Same accuracy change.** Their overall class-accuracy changes (63 tasks) differ by
   at most 5 percentage points, and the 95% interval of the difference includes 0.
2. **Opposite effect on the confusable family.** Their changes in pool-exhaustion
   accuracy have opposite signs, each is at least 5 points in size, and the 95%
   interval of the difference excludes 0.
3. **Opposite prior shift.** `S` has opposite signs in X and Y, and the 95% interval of
   `S_X - S_Y` excludes 0.

The pre-registered test is prior-only against misleading on 120b (H5). The same check is
reported, as exploratory, for every pair of record arms on both models. Condition 1 is
not an equivalence test. With these task counts a 5-point equivalence margin cannot be
shown, so condition 1 means "no difference detected and the point estimates are close".

## Sample-size reasoning

**Rows.** 63 tasks times 10 replicates = 630 rows per arm per model, 350 of them on the
pair. 5 arms times 2 models = 6,300 task runs.

**Why 10 replicates, not the minimum 5.** A design simulation, written before any run,
estimated power for the main quantities. Parameters: per-task P(answer is
pool-exhaustion) drawn from a normal with the group's predicted baseline mean and SD
0.15, clipped to [0.02, 0.98]. The arm moves every task in a group by the predicted
change for that group. Replicates are Bernoulli draws. Intervals use the stratified
task bootstrap with 500 draws, and 300 to 2,000 simulated studies per cell. Baselines
and arm effects are the 120b and 20b predictions in the predictions file.

| quantity | effect | 5 replicates | 10 replicates |
|---|---|---|---|
| `D` interval excludes 0 | 120b discriminator, D = +0.28 | 0.97 | 1.00 |
| `D` interval excludes 0 | half that effect | 0.51 | 0.77 |
| `D` interval excludes 0 | 20b discriminator, D = +0.10 | 0.21 | 0.33 |
| `D` interval excludes 0 | null | 0.09 | 0.09 |
| McNemar on pair accuracy, p < 0.05 | 120b discriminator | 0.72 | 0.96 |
| McNemar on pair accuracy, p < 0.05 | half that effect | 0.24 | 0.47 |
| McNemar on pair accuracy, p < 0.05 | null | 0.02 | 0.02 |
| McNemar on pool accuracy, p < 0.05 | 20-point fall (120b prior-only) | 0.92 | not run |

Ten replicates take the primary endpoint from adequate to near certain if the predicted
effect is real, and give a fair chance at half of it. The cost is API calls only.

**What the study cannot detect.** The 20b discriminator effect predicted (+0.10) has
about one-third power. A null there cannot separate "no effect" from "a small effect",
and the write-up must say that rather than report it as no effect.

**Why not more tasks.** The 9 bundles are the scenarios. More clothings shrink the
task-level intervals while leaving scenario-to-scenario variation unmeasured, and the
generator allows at most 7 without reusing ports.

## How results map to hypotheses

Each hypothesis, its decision rule and its falsifier are in the predictions file,
section "Falsification criteria". The primary endpoint is H2: 120b discriminator `D`
against `none`. Everything else is secondary and reported whatever its direction.

## What the write-up reports

- Every arm on both models, including nulls and arms that contradict a prediction.
- Every pre-registered table in this file, each prediction next to its observed value,
  and each hypothesis marked held, falsified, or not decided.
- Deltas with their paired 95% intervals and the McNemar discordant counts with exact
  p, uncorrected.
- The per-bundle table, so a reader can see whether one bundle carries an effect.
- Every rerun, error row and deviation.
- The limits: 9 bundles, hand-written records, one task family, two models from one
  family of open-weight models, one endpoint.

## Deviations from the reviewer memo

The memo that proposed this study set its outline. Four points differ, all decided
before any run:

1. **The discriminator's wording.** The memo's example was "outage if the dependency
   health check fails, pool exhaustion if connection counts are at the cap". In
   `upstream-outage-b` the pool is at its cap too (`in_use 5 of 5`, 12 waiting), and the
   dependency probe returns `200` at 4.8 s, slow rather than failing. Taken literally,
   the memo's rule points both ways on the look-alike. The record here decides on the
   dependency readings and says a full pool appears in both families.
2. **Replicates.** 10 per task instead of the memo's minimum of 5, for the power reasons
   above.
3. **The misleading record's form.** It is written as the mirror of prior-only (a prior
   for the wrong family), not as a swapped discriminator rule. That is what makes the
   H5 comparison possible. A swapped-rule arm is a reasonable follow-up and is not run
   here.
4. **Primary outcome.** The class named, not the full hidden check. The question is
   which family the agent picks. The full check also scores citations, which the
   discriminator record changes on its own (see the design notes on the records).

## Prior art to read before any novelty claim

- **MedExpMem** (arXiv 2605.22872): experience memory for differential diagnosis,
  storing pairwise differential notes with discriminators and decision rules.
- **STRATA** (arXiv 2610.19386): structured experience graphs, which name negative
  transfer from similar but directionally opposite memories.

Both must be read, and the write-up must state how this study differs, before any claim
that it is new.

## Deviations

Log format: date, what changed, why, and whether any result of this study existed at the
time. The suite hash, the engineering commits, and the prompt hashes are logged here too,
as entries rather than deviations.

### 2026-11-27, before any model call (no result of this study existed)

Entries:

- **Engineering commits.** `5449bac` adds the 63-task family. `56e5346` adds pinned
  records, the experiment file `experiments/memory-records.toml` and the pinned record
  files under `experiments/memory-records/`. `50d4b2a` adds the replicate driver and the
  analysis, `python -m suite.memory_records run` and `... analyze`. None of them touches
  close, consolidate, the coder, the drafter or the backward-pass roles.
- **Suite hash.** `incidents-wide` with faults off, as the experiment file runs it:
  `09280dfe1979`, 63 tasks.
- **Prompt hashes.** Not logged separately. Each replicate's `arm.json` records the code
  commit it ran from, which fixes the pass role prompt and every task prompt. A
  replicate whose commit differs from the others is a deviation.

Deviations in how the plan is carried out. The design, the records, the predictions and
the analysis are unchanged.

1. **Enlargement as a new family.** The plan says `CLOTHES` goes from 4 to 7. Changing
   `incidents` itself would have changed the suite hash of every earlier incidents run
   and of `experiments/incidents.toml`. Instead a new family, `incidents-wide`, holds
   7 clothes. Its dressings 0 to 3 are exactly the `incidents` tasks (a test checks
   prompts, routes, budgets and lessons). Dressings 4 to 6 draw on a separate table of 3
   more names per reading and service. `incidents` and `incidents-strict` keep their
   hashes, `7f1658c9f9e7` and `3a6757b716db`, checked against `main`.
2. **How the record reaches context.** The plan describes a store holding one record.
   The implementation is a detached pass with a pinned-records file: every row's
   context holds exactly the file's records, with no boot, no guard and no store
   behind them. Two consequences. First, run-protocol step 1 (the store's git tree
   hash) has nothing to check, because no arm's store holds a record. Second, no arm
   has the constitution articles in context. Earlier attached runs did, so this is one
   more reason their numbers are context and not this study's baseline. All arms are
   alike in this, so it does not touch any comparison here.
3. **Fixed-context check.** Run-protocol step 2 is checked by `analyze`, from a
   `records_in_context` field each row now carries, against the arm's pinned ids. A
   mismatch prints as a protocol problem. The replicate is then rerun by deleting its
   arm directory and running `run` again.
4. **Faults off.** The plan does not state the fault profile. The experiment file sets
   `http_fault_fraction = 0.0`, as `experiments/incidents.toml` does. The family's
   budget leaves one spare call, and a transient fault would use it up.
5. **Row retries.** Run-protocol step 7 says a failing row is retried up to 3 times.
   The implementation relies on the retries already in place: the endpoint client's
   own (5, with backoff) and the runner's retry of a failed evaluation (3 tries). It
   adds no separate per-row retry. A row still failing after those is scored
   `no-answer`, kept and counted, as the plan says.

### 2026-11-28, before any study call (no result of this study existed)

The machine that runs the study holds no W&B key, and the author chose to serve the
models on Modal and trace with Arize Phoenix instead. Deviations:

6. **Endpoint.** vLLM 0.34.0 on Modal (`cloud/modal_vllm.py`), one H100 per model, one
   container at most, instead of W&B Inference. Same model ids and the same published
   weights (`openai/gpt-oss-120b`, `openai/gpt-oss-20b`, native MXFP4), served with
   vLLM's gpt-oss tool-call and reasoning parsers. W&B's serving stack is not known, so
   this study's numbers are not comparable to the earlier W&B runs. Its baseline is its
   own `none` arm, as before, so no comparison inside the study changes. The URLs and
   the server key come from the environment, not the committed experiment file.
7. **Tracing.** No Weave project. Every model call is traced to a local Arize Phoenix
   server (`PHOENIX_COLLECTOR_ENDPOINT`), for reading transcripts. The analysis does not
   read traces.
8. **Concurrency.** 16 tasks at a time per arm instead of 4. The 4 was set by W&B's
   rate limit, which a dedicated server does not have. Rows do not depend on each other.
9. **Model order.** All 10 replicates of gpt-oss-120b run first, then all 10 of
   gpt-oss-20b, instead of alternating models inside each replicate. Within a model the
   five arms still run in the plan's seeded shuffled order per replicate. Alternating
   would restart a GPU about 20 times. Comparisons inside a model are unchanged. A
   difference between models (H6) now also carries any drift over the run's hours.
10. **Cost cap.** Each model's block runs under a 3-hour wall-clock limit, about 12 USD
    of H100 time at Modal's listed price, so the study cannot spend more than about
    25 USD. A block that hits the limit stops. The driver resumes it later from the last
    finished arm, and the stop is logged here.

### 2026-11-28, during the run

11. **Mid-run look at outcomes.** At 08:32 UTC, while checking the protocol on the first
    two finished arms (gpt-oss-120b, replicate 1, `none` and `prior-only`), the check
    printed each arm's counts of answers by class, which is outcome data. No design,
    record, prediction or analysis choice changed after it, and no arm was rerun or
    stopped because of it. Later protocol checks printed row counts and problems only.
12. **120b block.** Finished at 09:32 UTC, exit 0. All 50 arms, 3,150 rows, no protocol
    problems, no arm errors, no reruns.
13. **20b crash after replicate 1, arm prior-only.** At 09:37 UTC the driver stopped
    with an `AttributeError`. One gpt-oss-20b row reported its error as a bare string
    instead of `{message, cause}`. The health summary the runner writes after each arm
    (`hgi/evolution.py`, via `suite.lessons.error_class`) called `.get` on it. The crash
    came after the arm's 63 rows had been scored and written to its session, so the
    arm's data is complete. The arm is kept, not rerun, and it skipped only the store
    lint. The fix, `bc4868b`, reads a string error as the message. It touches
    diagnostics only, not prompts, scoring or the rows. The rest of the 20b block runs
    on that commit, so its arms record a different code commit from the 120b block and
    the first three 20b arms. The end-of-chain `modal app stop` also failed, because it
    waited for confirmation. It now passes `-y`.
14. **20b stop at 09:51 UTC.** At the start of one 20b arm (replicate 9 or 10), the
    runner's `git init` for the arm's store died with SIGPIPE before any model call.
    The gRPC trace exporter's threads interfere with forked subprocesses. The chain
    then stopped the Modal app as designed. Fix `198c56e`: trace to Phoenix over HTTP
    instead of gRPC. The app was redeployed, and the driver resumed the unfinished
    arms. The interrupted arm had made no model call, so this is a protocol rerun, not
    an outcome-based one. Arms after the fix record commit `198c56e`, which changes
    tracing transport only.
15. **Tracing off for the last 20b arms.** After `198c56e`, Phoenix's HTTP exporter
    failed at startup (`'HTTPSpanExporter' object has no attribute '_client'`) before
    any model call. Tracing is for reading transcripts only and the analysis never
    reads it, so the remaining 20b arms (from replicate 9, `discriminator`) run with
    tracing off. Every arm before that, all of 120b and 20b replicates 1 to 8 and part
    of 9, was traced over gRPC.
16. **Run finished.** The 20b block ended at 10:01 UTC, and the Modal app was stopped.
    All 100 arms have 10 replicates of 63 rows, 6,300 rows in all, with no protocol
    problems. Code commit per arm, from `arm.json`: all 50 120b arms `bd2803e`. The
    20b arms: `8eeea42` (3), `b08bc48` (39), `bc4868b` (1), `fa11d95` (1), `56b5e9d`
    (6). The commits after `bd2803e` change docs, diagnostics and tracing only. Modal
    cost: 7.81 USD. Results:
    [RESULTS_memory_records.md](RESULTS_memory_records.md).
