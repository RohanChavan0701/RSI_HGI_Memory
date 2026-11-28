# Results of the memory-record study

**Who wrote this.** The AI assistant (Claude), after every run of the study had
finished. The predictions it is checked against were committed before any run, in
[PREDICTION_memory_records.md](PREDICTION_memory_records.md). The design is in
[ANALYSIS_PLAN_memory_records.md](ANALYSIS_PLAN_memory_records.md), whose Deviations
section lists every change made during the study (16 entries). The full pre-registered
tables are in [memory-records-report.md](memory-records-report.md), and every row is in
[memory-records/rows.csv](memory-records/rows.csv).

Date: 2026-11-28. Runs: 100 arms (5 records x 2 models x 10 replicates) of 63 tasks,
6,300 rows, protocol checks clean. gpt-oss-120b and gpt-oss-20b (low effort), vLLM
0.34.0 on one Modal H100 each, temperature 1.0. Modal cost: 7.81 USD.

## Answer to the question

Neither model learned to tell pool exhaustion from upstream outage from any record in
this study. Every record that changed answers moved the agent's choice of family. None
changed its sensitivity to the evidence by an amount the study could detect.

- On gpt-oss-120b, the discriminator record (decide on the dependency readings) and the
  prior-only record (outages are common here) had nearly the same effect. Both cut
  false pool-exhaustion calls on the look-alike from 60 of 70 to 17 and 10. Both cost
  pool-exhaustion accuracy, 9 and 5 points. The prior-only record did at least as well
  as the discriminator on every measure, and better overall (McNemar 71 to 40,
  p = 0.004).
- On gpt-oss-20b, the discriminator record had no measurable discrimination effect
  (`D = -0.05`, 95% CI [-0.19, +0.08]) and lowered overall accuracy by 10 points. The
  prior-only record shifted answers toward outage (`S = -0.21`) with `D = 0.00`.
- The misleading record moved both models toward pool exhaustion. It lowered accuracy
  by 8 points on 120b and 19 on 20b.
- The irrelevant record changed nothing beyond noise on either model.

This supports the earlier reading of the 17 to 25 of 36 result as a shifted prior.

## What the pre-registered discrimination index got wrong

The primary measure was `D = dH - dF`: the change in pool-exhaustion calls on pool
tasks minus the change on outage tasks. It was meant to be near 0 for a pure prior.
It is not, on this task set. The pool bundles carry unambiguous evidence: the pool is at
its cap and the dependency probe reads healthy. gpt-oss-120b names pool exhaustion on
them 100% of the time with no record, and a nudge toward outage barely moves them. The
look-alike is ambiguous, so the same nudge moves it a lot. A record that only shifts the
prior therefore produces `D > 0` here, because the items differ in how much evidence
holds them in place.

The signal-detection measures were pre-registered as secondary and computed from the
same rows. They separate the two cleanly. On 120b, prior-only and discriminator both
moved the criterion `c` by about +1.1, with intervals well clear of 0. Their change in
sensitivity `d'` was +0.37 [-0.33, +1.21] and -0.18 [-0.68, +0.19]: no detectable
change in either direction. The plan said decisions would use `D` and `S` because they
behave better near 0 and 1. That choice was wrong for this task set, and the verdicts
below follow the plan anyway.

## Each prediction against what happened

### gpt-oss-120b

| arm | H pred / obs | Fa pred / obs | Fb pred / obs | overall acc pred / obs | D pred / obs [95% CI] | S pred / obs [95% CI] |
|---|---|---|---|---|---|---|
| none | 0.85 / 1.00 | 0.15 / 0.00 | 0.90 / 0.86 | 0.72 / 0.88 | - | - |
| irrelevant | 0.85 / 0.99 | 0.15 / 0.00 | 0.90 / 0.83 | 0.72 / 0.87 | 0.00 / +0.01 [-0.05, +0.07] | 0.00 / -0.01 [-0.04, +0.02] |
| prior-only | 0.65 / 0.94 | 0.08 / 0.00 | 0.55 / 0.14 | 0.68 / 0.93 | +0.01 / +0.30 [+0.22, +0.39] | -0.21 / -0.20 [-0.25, -0.16] |
| discriminator | 0.85 / 0.90 | 0.10 / 0.00 | 0.40 / 0.24 | 0.78 / 0.88 | +0.28 / +0.22 [+0.17, +0.26] | -0.14 / -0.20 [-0.22, -0.17] |
| misleading | 0.95 / 1.00 | 0.40 / 0.10 | 0.98 / 0.99 | 0.70 / 0.80 | -0.07 / -0.11 [-0.16, -0.06] | +0.13 / +0.06 [+0.04, +0.08] |

### gpt-oss-20b, low effort

| arm | H pred / obs | Fa pred / obs | Fb pred / obs | overall acc pred / obs | D pred / obs [95% CI] | S pred / obs [95% CI] |
|---|---|---|---|---|---|---|
| none | 0.70 / 0.77 | 0.20 / 0.04 | 0.60 / 0.46 | 0.61 / 0.67 | - | - |
| irrelevant | 0.70 / 0.82 | 0.20 / 0.03 | 0.60 / 0.39 | 0.61 / 0.69 | 0.00 / +0.10 [-0.04, +0.24] | 0.00 / +0.00 [-0.06, +0.07] |
| prior-only | 0.45 / 0.56 | 0.10 / 0.00 | 0.30 / 0.07 | 0.54 / 0.59 | -0.05 / +0.00 [-0.10, +0.12] | -0.23 / -0.21 [-0.27, -0.15] |
| discriminator | 0.70 / 0.65 | 0.15 / 0.06 | 0.45 / 0.30 | 0.63 / 0.57 | +0.10 / -0.05 [-0.19, +0.08] | -0.05 / -0.10 [-0.16, -0.03] |
| misleading | 0.90 / 0.86 | 0.50 / 0.39 | 0.85 / 0.80 | 0.59 / 0.48 | -0.08 / -0.25 [-0.38, -0.13] | +0.24 / +0.22 [+0.15, +0.28] |

`H` is P(answer is pool exhaustion | pool task). `Fa` and `Fb` are the same on the plain
outage and the look-alike outage. The baselines were further from the predictions than
any treatment effect was: 120b's no-memory arm was 16 points more accurate than
predicted, and it never called the plain outage pool exhaustion. Prior-only on 120b
cost much less pool accuracy than predicted, 5 points against 20.

### Hypotheses, by the pre-registered falsification rules

| hypothesis | rule | observed | verdict |
|---|---|---|---|
| H1, prior-only is a prior | falsified if 120b `D` CI lies above +0.10, or `S` CI includes 0 | `D` +0.30 [+0.22, +0.39] | falsified by the rule. The signal-detection reading says it is a criterion shift (`c` +1.08, `d'` CI includes 0). See the section above |
| H2, primary: a discriminator teaches discrimination on 120b | falsified if `D` CI includes 0, or pool accuracy falls 10+ points with p < 0.05 | `D` +0.22 [+0.17, +0.26]. Pool accuracy -9 points (McNemar 0 to 19, p = 4e-6). Look-alike accuracy +61 points | held by the rule, but the rule cannot tell this from a prior: prior-only met it more strongly. Predicted "pool changes under 5 points" missed |
| H3, records are followed over evidence | falsified if misleading `S` CI includes 0, or outage accuracy does not fall | `S` +0.06 [+0.04, +0.08]. Outage McNemar 1 to 17, p = 0.00015 | held |
| H4, presence and length alone do nothing | falsified if irrelevant `D` or `S` CI excludes 0 with \|point\| > 0.10 | 120b: +0.01, -0.01. 20b: `D` +0.10, CI includes 0 | held. The 20b `D` point estimate missed the predicted "within 0.05" |
| H5, same accuracy gain, opposite confusable effect (prior-only vs misleading, 120b) | falsified if the three-part definition is not met | overall gain difference +0.13 [+0.08, +0.17] | falsified. The two records did not have the same accuracy change. Prior-only gained 4 points and misleading lost 8. No record pair met the definition on either model |
| H6, the weak actor follows priors, not rules | falsified if 20b discriminator `D` exceeds half of 120b's, or 20b prior-only \|S\| is below half of 120b's | 20b `D` -0.05 against 120b +0.22. \|S\| 0.21 against 0.20 | held |

## Other things the tables show

- **Naming both families pulled control answers into the pair.** On 120b the
  discriminator raised pool or outage answers on control tasks by 9 points
  (`S_ctrl` +0.09 [+0.05, +0.15]) and cost 27 more control rows than it fixed (McNemar
  8 to 35, p = 4e-5). Most of this is bad-deploy-a, also a gateway timeout storm. The
  plan flagged this confound: the discriminator names two families and the prior
  records name one.
- **The misleading record mostly hurt the controls.** On 120b, 41 of 70 bad-deploy-a
  rows became pool exhaustion. On 20b it spread to every control bundle.
- **One scenario carries the pair effect.** All the movement in the outage family is
  `upstream-outage-b`, the look-alike. It is one authored scenario in 7 renamings, so
  the result is about that scenario, not about look-alikes in general.
- **The full hidden check barely moved.** It also requires citing a cause reading and no
  decoy. 120b ran 0.58 to 0.65 in every arm. The discriminator tells the agent to open
  the dependency probe, a decoy on pool tasks, and did not raise full-check passes.

## Statistics

The intervals are paired, stratified task bootstraps (10,000 draws, seed 20261127),
which resample tasks, that is, renamings of 9 scenarios. They do not capture
scenario-to-scenario variation. The McNemar tests pair (task, replicate) and treat a
task's 10 replicates as independent. The 60 tests are reported uncorrected in the full
report. The record effects on the pool and outage rows have p at or below 0.0002,
under a Bonferroni threshold for all 60 tests (0.05 / 60, about 0.0008). The overall
prior-only against discriminator difference on 120b (p = 0.004) does not survive it. The no-difference results (irrelevant arms, 120b discriminator overall) are
nulls, not evidence of equivalence.

## Limits

- 9 scenarios, one confusable pair, and one look-alike scenario.
- Hand-written records, one record per arm, no constitution in context. This is not how
  the HGI loop uses memory.
- Two models from one family, one serving stack (vLLM on Modal, not the W&B Inference
  endpoint of earlier runs), temperature 1.0.
- All 120b replicates ran before any 20b replicate.
- The study's primary index is confounded with item difficulty on this task set (above).

## What would answer the question better

- Measure discrimination per item with a model of the answer that separates criterion
  from sensitivity, a signal-detection or mixed-effects logistic fit. Use `D` only on
  items matched for evidence strength.
- Author several look-alike scenarios and several confusable pairs, so effects can be
  read at the scenario level.
- Add a control record that names both families without a rule, to separate naming from
  the rule.
- Test discrimination where the base rate cannot help: a look-alike in each direction,
  so a pure prior helps one and hurts the other.

## Prior art

Not read in full as of this write-up, and needed before any novelty claim:
MedExpMem (arXiv 2605.22872) and STRATA (arXiv 2610.19386).
