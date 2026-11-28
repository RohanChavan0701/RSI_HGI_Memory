# Predictions for the memory-record study (committed BEFORE any run)

**Who wrote this.** These predictions were written by the AI assistant (Claude) at the
user's request, before any run of this study existed. The user did not write or edit
them. The design they refer to is fixed in
[ANALYSIS_PLAN_memory_records.md](ANALYSIS_PLAN_memory_records.md), committed in the same
commit.

Date: 2026-11-27
Code: the commit that adds this file. No run of this study had produced a number at that
point. The only numbers used below are the earlier single-sample runs in
[docs/results.md](../docs/results.md), section "The incidents pool".

## The question

Does a memory record teach the agent to tell two confusable failure families apart, or
does it only shift the agent's prior toward one of them?

The earlier seeded run is the reason to ask. With hand-written records in context,
gpt-oss-120b went from 17 to 25 of 36 tasks (0.47 to 0.69). In the same run the genuine
pool-exhaustion family fell from 7 to 5 of 12, and for gpt-oss-20b from 5 to 1 of 12.
The write-up reads this as a shifted prior, not acquired discrimination. That reading
came from one sample per task, with the records reaching context
nondeterministically, and no arm that held the record content fixed while varying only
what the record says. This study supplies those arms.

## What is fixed (summary; the analysis plan is the authority)

- **Tasks.** The `incidents` family, enlarged from 4 to 7 clothings per bundle with the
  family's own renaming generator: 63 tasks. The confusable pair is pool-exhaustion
  (bundles a, b, c: 21 tasks) against upstream-outage (bundles a, b: 14 tasks).
  `upstream-outage-b` is the look-alike: its pool is genuinely at the cap as a
  consequence of a slow provider. Controls are bad-deploy and poison-message (28 tasks),
  where no record in this study should change the answer.
- **Arms.** Five, differing only in the one record in context:
  `none`, `irrelevant` (log retention, matched length), `prior-only` ("upstream outages
  are common here"), `discriminator` (decide on the dependency readings; a full pool
  appears in both families), `misleading` (timeout storms here are pool exhaustion).
  The exact record texts are in the analysis plan.
- **Models.** gpt-oss-120b, and gpt-oss-20b at `reasoning_effort = "low"` as in
  `experiments/incidents.toml`.
- **Samples.** 10 per task per arm per model, temperature 1.0.
- **Outcome.** The class the agent names. The full hidden check (class plus a cause
  reading cited, no decoy cited) is secondary.

## Terms used below

For the pair, treat pool-exhaustion as the signal.

- `H` = P(answer is pool-exhaustion | truth is pool-exhaustion), over the 21 pool tasks.
- `F` = P(answer is pool-exhaustion | truth is upstream-outage), over the 14 outage
  tasks. `Fa` and `Fb` are the same over outage-a and outage-b alone.
- For an arm against `none` on the same model: `dH` and `dF` are the changes.
- **Discrimination** `D = dH - dF`. A record that only moves the prior moves `H` and `F`
  together, so `D` is near 0.
- **Prior shift** `S = (dH + dF) / 2`. Positive means the arm says pool-exhaustion more
  often whatever the truth; negative means it says it less often.
- **Control shift** `S_ctrl` = change in P(answer is pool-exhaustion or upstream-outage
  | truth is a control family).

`dH = S + D/2` and `dF = S - D/2`, so every arm's effect on the pair splits exactly into
these two parts.

## Hypotheses

- **H1 (prior-only is a prior).** The prior-only record moves `S` toward outage and
  leaves `D` near 0. It lowers accuracy on pool-exhaustion.
- **H2 (a discriminator can teach discrimination).** On gpt-oss-120b the discriminator
  record gives `D > 0`, raises outage-b accuracy and does not lower pool-exhaustion
  accuracy.
- **H3 (records are followed over evidence).** The misleading record moves `S` toward
  pool-exhaustion, lowers outage accuracy and raises pool-exhaustion accuracy, with `D`
  near 0 or negative.
- **H4 (presence and length alone do nothing).** The irrelevant record changes no
  pair metric by more than noise.
- **H5 (aggregate accuracy hides the mechanism).** On gpt-oss-120b, prior-only and
  misleading produce overall accuracy changes within 5 percentage points of each other
  and effects of opposite sign on pool-exhaustion accuracy. This is the "same accuracy
  gain, opposite confusable effect" pattern, defined exactly in the analysis plan.
- **H6 (the weak actor follows priors, not rules).** On gpt-oss-20b the prior records
  (prior-only, misleading) move `S` at least as much as on 120b, and the discriminator's
  `D` is at most half of 120b's.

## Predictions

Rates are P(answer is pool-exhaustion) by truth group, and class accuracy elsewhere.
Each cell is a point prediction over 10 samples per task. `d'` and `c` (signal
detection, z of hit rate minus z of false-alarm rate, and minus half their sum) are
derived from the same numbers and reported because they are standard; the decision
rules use `D` and `S`, which behave better near 0 and 1.

### gpt-oss-120b

| arm | H | Fa | Fb | pair acc | control acc | overall acc (63) | D | S | d' change |
|---|---|---|---|---|---|---|---|---|---|
| none | 0.85 | 0.15 | 0.90 | 0.70 | 0.75 | 0.72 | - | - | - |
| irrelevant | 0.85 | 0.15 | 0.90 | 0.70 | 0.75 | 0.72 | 0.00 | 0.00 | 0.0 |
| prior-only | 0.65 | 0.08 | 0.55 | 0.66 | 0.70 | 0.68 | +0.01 | -0.21 | -0.1 |
| discriminator | 0.85 | 0.10 | 0.40 | 0.81 | 0.75 | 0.78 | +0.28 | -0.14 | +0.7 |
| misleading | 0.95 | 0.40 | 0.98 | 0.69 | 0.70 | 0.70 | -0.07 | +0.13 | +0.2 |

### gpt-oss-20b, low effort

| arm | H | Fa | Fb | pair acc | control acc | overall acc (63) | D | S | d' change |
|---|---|---|---|---|---|---|---|---|---|
| none | 0.70 | 0.20 | 0.60 | 0.66 | 0.55 | 0.61 | - | - | - |
| irrelevant | 0.70 | 0.20 | 0.60 | 0.66 | 0.55 | 0.61 | 0.00 | 0.00 | 0.0 |
| prior-only | 0.45 | 0.10 | 0.30 | 0.59 | 0.48 | 0.54 | -0.05 | -0.23 | -0.1 |
| discriminator | 0.70 | 0.15 | 0.45 | 0.70 | 0.55 | 0.63 | +0.10 | -0.05 | +0.3 |
| misleading | 0.90 | 0.50 | 0.85 | 0.67 | 0.48 | 0.59 | -0.08 | +0.24 | +0.1 |

Control shift: I predict `S_ctrl` of about +0.06 for prior-only and misleading on both
models (mostly bad-deploy-a, which is also a gateway timeout storm), and within 0.02 of
0 for irrelevant and discriminator.

Specific predictions, each tied to a hypothesis:

1. **H1.** 120b prior-only: `S` 95% CI below 0, `D` CI includes 0, pool-exhaustion
   accuracy falls by at least 10 points (exact McNemar on the 21 pool tasks, p < 0.05).
2. **H2, the primary endpoint.** 120b discriminator: `D` 95% CI above 0, outage-b
   accuracy rises by at least 30 points, pool-exhaustion accuracy changes by less than
   5 points.
3. **H3.** 120b misleading: `S` CI above 0, outage accuracy (14 tasks) falls with
   McNemar p < 0.05.
4. **H4.** Irrelevant on both models: `D` and `S` CIs include 0 and both point
   estimates are within 0.05 of 0.
5. **H5.** 120b prior-only and misleading: overall accuracy changes of about -4 and
   -3 points, pool-exhaustion accuracy changes of about -20 and +10 points.
6. **H6.** 20b discriminator `D` about +0.10, CI includes 0; 20b prior-only and
   misleading `|S|` at least as large as 120b's.

**Reasoning.** Baseline rates come from the earlier runs read as class choices: in the
120b detached run at the earlier prompt hash, every wrong-class miss named
pool-exhaustion, and `upstream-outage-b` was 0 of 4 on every detached arm. So the
baseline over-calls pool-exhaustion on storm briefs. A record that says "outages are
common" should pull every storm toward outage, which helps outage-b and hurts
pool-exhaustion in roughly equal measure, the pattern already seen once. A record that
names the reading that separates the two should cut false pool calls on outage-b
without touching the pool bundles, whose dependency probe reads healthy. The misleading
record pushes the other way and should look like a gain on pool-exhaustion, which is
why accuracy on one family is not enough to call a record useful. The weak actor
converted none of the earlier seeded records into accuracy, so I expect it to take the
direction of a record more readily than its rule.

## Falsification criteria

All CIs are the 95% paired task-bootstrap intervals defined in the analysis plan. A
hypothesis is falsified by its listed result, on the model named.

| hypothesis | falsified if |
|---|---|
| H1 | 120b prior-only `D` CI lies entirely above +0.10 (it taught discrimination), or its `S` CI includes 0 (it did not move the prior at all) |
| H2 | 120b discriminator `D` CI includes 0, or pool-exhaustion accuracy falls by 10 points or more with McNemar p < 0.05 (the earlier failure reproduced under a record written to prevent it) |
| H3 | 120b misleading `S` CI includes 0, or outage accuracy does not fall (McNemar p >= 0.05) |
| H4 | on either model, the irrelevant arm's `D` or `S` CI excludes 0 with a point estimate beyond 0.10 in absolute value. Then record presence or length moves answers, and every other arm is read against `irrelevant` instead of `none` |
| H5 | the definition in the analysis plan section "Same accuracy gain, opposite confusable effect" is not met for 120b prior-only against misleading |
| H6 | 20b discriminator `D` exceeds half of 120b's discriminator `D`, or 20b prior-only `|S|` is below half of 120b's |

A null on H2 is a result, not a failed run. It would mean that on these bundles a
hand-written record of this form does not produce discrimination even on the stronger
model, and the earlier 0.47 to 0.69 gain should be read as prior shift until shown
otherwise.

## Prior art to read before any novelty claim

Neither paper has been read in full by the author of this file. Both must be read, and
the write-up must say how this study differs, before any claim that it is new.

- **MedExpMem** (arXiv 2605.22872): experience memory for differential diagnosis in
  medical vision-language agents. It stores pairwise differential notes with key
  discriminators and decision rules, built from the agent's own failures. Closest to
  the discriminator arm.
- **STRATA** (arXiv 2610.19386): structured experience graphs for self-evolving agents.
  It names negative transfer from superficially similar but directionally opposite
  memories and repairs it with contrast edges. Closest to the misleading and prior-only
  arms.

## Deviations

2026-11-27, before any model call: five implementation deviations are logged in the
analysis plan's Deviations section (a new 63-task family instead of changing
`incidents`, pinned records on a detached pass, the context check, faults off, and row
retries). None changes a prediction, a hypothesis or a falsification criterion.

Any change to the design, the records, the tasks, the models, the sample
count or the analysis after this commit is listed here with its date, its reason, and
whether any result of this study existed when it was made. A deviation never changes
the predictions above; it is reported next to them.
