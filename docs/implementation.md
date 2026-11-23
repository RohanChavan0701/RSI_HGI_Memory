# What the repository implements

The design is in [spec.md](spec.md). This page states what the code implements of it: the
stores, how each sponsor surface is bound, the command surface, the backward pass leg by leg,
the telemetry, and what the tests cover. Paths are relative to the repository root.

## Store roster

The store space is cut by decay profile and by truth-maker (spec § 4). The
implemented roster is the **case leg plus its floor**: decisions are the one
live-question store; beliefs (the world leg) and rules (the duty leg) are
declared in the specification and not yet instantiated. Every other organ
that a full cycle needs is present.

| Store | Holds | Directory |
|---|---|---|
| constitution | the always-loaded articles, hard-capped | `store/constitution/` |
| decisions | settled point decisions constraining future forks | `store/decisions/` |
| observations | anchored noticings below every admission bar | `store/observations/` |
| ledger | hypothesis-ledger entries by species (attack, coding, reality, …) | `store/ledger/` |
| fires | latches whose guard passed, each owed a disposition | `store/fires/` |
| dispositions | use-time verdict per consulted record per pass | `store/dispositions/` |
| steers | corrections with credit assignment | `store/steers/` |
| sessions | one record per pass with its carry-forward | `store/sessions/` |
| proposals | the pre-admission tier: drafts with a `uid` and a recyclable `name` | `store/proposals/` |
| queue | proposals whose verdict is `escalate(<why>)`, awaiting a human | `store/queue/` |
| registry | closed vocabularies, ports, bars, the constitution cap, the lens register, id counters | `store/registry/` |
| index | regenerated projections; never hand-edited | `store/index/` |

Traces and facts are not directories. They live in the oracle and are
referenced by anchor.

The lens register is the composition surface: each lens is a typed question
with its counterfactual, priced per model, hosted at boot, at close, or in the
examiner's dispatch. Its warrant is effect evidence derived at consolidation
from the products that reached a consumer — an observation promoted, a
contradiction settled, a claim upheld, a steer citing it — and its lifecycle
is the crystallization law: a lens whose product stops varying, or a seed no
consumer ever took from, is nominated to the adjudicator and retired on
`moot`. The examiner's four attack angles are lenses too, walked one context
per angle.

### The hypothesis ledger, by species

Every entry carries a proposer, a contradiction source and an adjudicator,
three distinct parties; the lint proves the separation on every line.

| Species | Written by | Contradicted by | Consumed by |
|---|---|---|---|
| attack | the consolidator's nomination, through the examiner fan | the examiner, one lens per context | the committer, on the adjudicator's verdict |
| reality | every observation group at the bar, before nomination | the oracle's rows the observations anchor | the noise filter: an irreducible group is dismissed, a reducible one nominated |
| currency | a revisit fire, a rotted anchor, the retirement ratio, a genesis anchor, a lens at a door, a port's miss stream, a pass's close-time contradiction | the oracle: the fire, the ratio, the instance, the pass's reading | the backward pass: a status or premise flip, a lens retired, a port widened |
| coding | an escape recurring across independent occasions | the blind coder, the candidate withheld | the vocabulary review: a term minted or declined |
| collision, forecast | nothing yet: the species are declared with their verdict vocabularies and no writer — the collision species needs an independent deriver, the forecast species the belief store | — | — |

## Sponsor stack

Each binding names the role as the invariant and the vendor as the
coordinate (spec § 9).

| Role | Sponsor surface | Binding |
|---|---|---|
| trace store, the world, the steer channel | **W&B Weave** | `@weave.op` on every model and tool call with `hgi.session`, `hgi.pass`, `hgi.role` and `hgi.records_in_context` attributes; the task suite is a `weave.Dataset`, each scorer a `weave.Scorer`, each pass a `weave.Evaluation` run; feedback on calls becomes steer records |
| the frozen model | **CoreWeave inference endpoint**, or **W&B Inference** | one OpenAI-compatible client per model, installed per role; every call records its model id; every lens records the model it was priced for |
| the consolidation analyst | **W&B ARIA** | reads the disposition and session ledgers mirrored to Weave as datasets and drafts the consolidation brief; its report URI is recorded on the consolidation session; it nominates, never verdicts |
| projections and the escalation surface | **marimo** | `dashboard2.py` renders the index, the lineage DAG, the detection matrix and the escalation queue live from the demonstration store or any experiment arm's, overlays every arm of an experiment on one chart, charts a stream arm's lessons and what each pass cost, pulls every call's tokens and latency from Weave on request, and writes only through `hgi` commands |
| the blind second coder, the guard evaluator | **TypeSafe AI System1** | groups observations by the convention each turned on — the open `convention` axis, distinct from the `work-shape` hook vocabulary — proposing clusters over the raw `happened` without the consolidator's candidate labels; falls back to a second, separately prompted frozen-model context when the vendor is not configured |

## Commands

```
hgi boot        --session S-nnnn --pass n   # assemble context; print the consultation plan
hgi evaluate    --session S-nnnn            # run the oracle; write facts; emit fires
hgi close       --session S-nnnn            # dispositions, observations, steers, proposals, session record
hgi consolidate                             # the backward pass over the ledgers
hgi lint                                    # the floor
hgi index                                   # regenerate projections
hgi price       --model <id>                # the size of a model swap over the conditioning records
hgi lens-battery                            # the lens battery and the seeded controls; lens telemetry and index/controls.json
hgi lineage     D-0007                      # the admitting commit, and the path query over the lineage DAG
hgi suite       show | tasks | fetch <fam>  # the task suite in scope; transcribe a dataset family
hgi experiment  evolution experiments/x.toml # a stream experiment's evolution log, per arm and paired
hgi roles       try <request> --store <arm> # one role request against a copy of a store; how the reply parsed
hgi consult     --problem "<the work>"      # the store read from outside the loop: latch, then project the payload
```

Every command that writes ends in a commit whose message names the record
ids it admitted, flipped or retired, which is what makes the admitting
commit derivable: a record carries no hash of the commit that admitted it,
so `hgi lineage` reads it back as the oldest commit naming the id.
`./demo.sh` runs the whole demonstration; `uv run marimo run dashboard2.py`
opens the projection surface and the escalation queue; `uv run hgi mirror`
publishes the ledgers to Weave for the analyst.

Every lens, article and accepted decision records the frozen model its text
was authored against, and a model swap re-prices all of them in both
directions. `hgi price` names what a swap costs; `hgi price --restamp` moves
the stamp without claiming the text moved with it, keeping
`priced_for.authored_for` at the model that authored it, so the
`model-pricing` check goes on warning until the text is re-authored.

### Consulting the store from outside the loop

The loop's read is the boot: a model classifies the work, the hook-major
index matches it, a guard evaluator decides each fire. An agent that is not
the pass — a coding assistant with a problem, a sibling project — has the
same store and none of that machinery, and `hgi consult` is its read. It is
read-only and two-staged, the split being the settlement test: bare, it
prints the **surface** — per accepted decision the hook prose, the
registered terms its consultation latch keys on, the exclusions, the stakes,
the scopes and the watch, with a superseded record as a tombstone pointing
at its successor — and never the decision sentence, which a reader could
obey without opening the record. Named ids, or a latch, **project** the
payload: `--terms http-tool,tool-budget` routes registered terms through the
hook-major index exactly as the boot does and refuses an unregistered one
with the registry listed; `--problem "<the work>"` infers the terms the
prose names and runs the boot's lexical nominator over hook prose, each hit
marked as nominated since no guard ran, with an exclusion the problem
contains flagged for the reader. Records that share a hook with no lineage
edge print as co-applying. Nothing latched prints the surface for the
reader's own match. `--json` returns the structure; `--all` every accepted
payload; `--articles` adds the constitution. Nothing under the store
changes: no session, no disposition, no commit, no regenerated projection.

The procedure an agent follows — scan, latch, project, apply or dispose,
report provenance — is the project skill `consult-decisions`
(`.claude/skills/consult-decisions/SKILL.md`), which carries the invocation
and the framing and restates no record.

## The backward pass

`hgi consolidate` runs every *k* passes and on any fire owed to it. Each leg
is a nominator; every verdict is the adjudicator's, in its own context, and
the committer alone writes. In order:

| Leg | Nominates on | Executes as |
|---|---|---|
| triage | every observation group at the independence bar, with the rows its anchors name | the adjudicator classifies the recurrence `reducible` (a duty the loop missed) or `irreducible` (nothing a record could have prevented) on a `reality` entry; an irreducible group is dismissed with a pointer to the entry and leaves the brief before any slot can update on it |
| transcription | the window's price-zero happenstance floor: the mechanically-evaluable `happened` of the grouped observations and the `failure-unelicited` markers | transcribed straight to the fact layer with no adjudication — the one machine-write past the owner gate, legal exactly because the price was zero and evaluation is mechanical — and recorded on the pass record (`Consolidation.transcribed`); a `happened` a machine cannot mechanically evaluate is surfaced to the human in the brief, never auto-written, and `turned_on` (the inference) is never transcribed |
| nominations | the brief: observations grouped by the blind coder's convention clusters (the open `convention` axis, each cluster a minted `other(<what>)` label) under the independence bar, ordered variance-ripe-first and annotated with a `ripeness` score (`independence × (1 − world_content_variance) × (1 − presentation_universality)`) so a cluster naming one recurrent world-token on a non-universal presentation across independent passes is authored first, and a high-independence-but-universal cluster sinks — the machine ranks and annotates, it never authors; `precision` (fired-but-not-applicable dominating a record's considered count at the bar `precision.not_applicable_over_considered_above`, with the dispositions' notes from independent passes → counterfactual-edit growing `not_this` by the presentations they name); `fusion` (dispositions bimodal across matched sub-shapes → split); `convergence` (identical hooks applied together → fold); `structural_zero` (a record no registered hook reaches → hook-edit); `recall` (a record the boot lens probed for unconsulted, or a steer indicting activation → hook-edit re-keying on what was presented) | a draft per nomination through attack and verdict; a `hook-edit` or `counterfactual-edit` is a successor derived from the one record it supersedes; a leaf names `split_from`, a fold `folded_from`, and admission writes the DAG move with reciprocal pointers; a nomination at a rung this roster has no operator for (`adoption-row`, `rule-enrollment`, `floor`, `article`) is carried as a decision — the cheapest available home — with the rung it meant recorded on the nomination and stamped on the admitted record as `admission.displaced_from`, so a later tier can re-home it |
| attack | the draft, verbatim, after the code's two readings: the distinct-session count of its evidence against the bar (`warrant:independence`, the lint's `independence` floor check, which the committer refuses on) and the direction of its revisit watch (`warrant:watch-direction`: a watch that fires on success is dropped from the draft, which is admitted unwatched, the drop recorded on the claim) — both join the attack first, with no lens and no call | the examiner fan: one call per live examiner-hosted lens (premise kill, abstraction; L-0005 and L-0008 are seeded retired, their questions crystallized into the code's readings), each contributing only the claims of its own class, an examiner claim on a mechanical class that contradicts the code's reading discarded; a landed `payload:abstraction` with no premise kill beside it sends the draft back to the consolidator once to promote the payload to the transferable shape with the instances kept as anchors, and the abstraction angle is walked again over the promoted draft; the adjudicator, never an angle, joins them |
| verdict | the draft the attack was walked over, the attack, the oracle's evidence, the bars | one token from the closed vocabulary: `admit`; `admit-amended(<amendment>)`, the committer admitting the amended payload; `decline(<why>)` on an upheld premise kill only — a decline with no landed `premise:` claim is overridden to an admit, amended where an amendment was offered, the attack still named on the entry (`survived-with-attack-named`) and the override on its outcome; `defer(<until>)`; `escalate(<why>)`. The floor runs before any admission |
| deferrals | a `defer(<until>)` verdict | the condition becomes a latch on the draft — a watch predicate the oracle's next runs fire, or passes to wait — and the fire, owed to the backward pass, re-adjudicates the draft in fresh contexts |
| fires owed | revisit latches whose predicate held; deferral latches | a decision's by a currency verdict on its warrant; a draft's by re-adjudication; the disposition and any flip land in one commit. A fire owed to the working pass instead is discharged by that pass at close, or the close is refused |
| pending contradictions | a `currency` entry a pass filed at close (the close lens named a premise or hook the pass made false), still pending | the adjudicator re-checks the warrant against the finding; the verdict lands on a new entry citing the pending one, and a `reversed` flips the premise |
| credit | the task-level credit table, each fraction with the counts it is computed from | oracle-attributed steers, credit assigned by the adjudicator |
| retirement | applied ÷ considered under the record's retirement guard over the window; or a record accepted before the window opened that no pass considered across the whole of it — the domain no longer entered | mootness by the adjudicator's killer-item check, through the same `currency` request with the window's evidence; a never-considered record is kept unless its `moot_when` condition is met, and nothing retires by count alone |
| genesis anchoring | a seed article with no anchor | the consolidator names an instance from the ledgers, the adjudicator says whether it exemplifies the article, the committer appends the anchor; past the deadline in the bars an article still unanchored is evicted |
| lenses | a lens's products that reached a consumer; a seed lens unanchored past the deadline; a product that stopped varying over the review window | anchors are derived and appended to the lens's warrant; a lens at a door — genesis-deadline or variance-collapse — goes to the adjudicator, and `moot` retires it (kept in the register as evidence, walked by nothing) |
| vocabulary | the same `other(<what>)` from independent occasions — a pass's work-shape, a latch's key-space, a species' verdict | revision routing first reads the pile against the axis's members: a missing peer or a partition of one member is horizontal and proceeds; a distinction that cross-cuts several members is vertical — the axis conflated two questions — and is surfaced, never minted. Then the blind coder recodes the presentations with the candidate withheld, the adjudicator admits or declines, the registry grows in place |
| ports | a latch type admitted off its port declaration on a warrant by independent records | the adjudicator admits or declines widening the mark from `forbidden` to `optional`; the port table is corrected in place |
| propagation | a wiring latch whose neighbour left the status it last saw — a tombstone's successor, a warrant's cited record | a mechanical check in the same commit; a rotted anchor goes to the adjudicator as a currency question |

The projections under `store/index/` show each leg's live state: `hooks`,
`summaries` (each record's watch, or `unwatched` when no world-state latch
can send its warrant back), `triggers`, `deferred`, `wiring`, `fires`,
`competence` (applied, not-applicable, guard-failed and off-map counts per
record over the window, and the ratio), `fusion`, `convergence`,
`structural_zero`, `recall` (the should-have-fired stream: boot-lens probes
and activation steers per record), `attacker` (attacker precision per
angle, the landings the adjudicator upheld or overruled, and the
should-have-been-caught-by stream — every count a floor), `lineage`,
`matrix` (steers, fires and applied dispositions by cell, and in the
`system-misses/none-catches` cell the rows nothing caught: a task failed in
a closed attached pass that consulted no record and filed no observation
from the row, keyed `session/task` — a floor, since the store cannot see a
miss the world has not yet voted on). One more file sits beside them and is
not a projection: `controls.json`, the blind coder's seeded-control
telemetry, written by `hgi lens-battery` and regenerated by nothing.

### Telemetry

Every instrument reports a floor, never a rate. `hgi lens-battery` runs the
three that are scored as traced Weave evaluations, each item walked in its
own context, and writes what they find:

| Instrument | Plants | Scores | Written to |
|---|---|---|---|
| the lens battery | two decoys and two genuine signals per close lens (L-0003, L-0004) | `decoy_rejection` (filed nothing for the plant) and `signal_caught`; `answer_variance` across the battery | `telemetry` on each close lens in `store/registry/lenses.json` |
| the examiner control | per live examiner-hosted lens (L-0006, L-0007), a draft carrying a fault of that lens's class and a plausible draft with none, attacked through the fan one angle at a time under a fixed evidence pack | the landing on the fault as `signal_caught`, the non-landing on the clean draft as `decoy_rejection` | `telemetry` on each examiner lens in the same register |
| the coder control | an observation of a known convention, and one that fits no term | whether the blind coder returns the convention term, and whether it escapes with `other(<what>)` on the misfit | `store/index/controls.json` |

The rest are projections: the detection matrix (with the true-miss floor),
`competence` (with the not-applicable count), `attacker`, `recall` and
`structural_zero` above. The committed demonstration store carries the
battery and the controls at `design-stage` and no `controls.json`: on the
stub every control passes by the stub's own keyword rules, which measures
the mechanism and not a model, so the run that records telemetry is left to
a traced one on a real endpoint.

## Tests

```bash
uv run pytest
```

The tests are the slice acceptance bars of spec § 13: the floor's named
refusals and the committer (slice 0), facts, watches and fires (slice 1),
two passes chained through the store (slice 2), admit, decline, escalate,
the human queue, verdict authority and role separation on the ledger
(slice 3), the retirement leg, and the backward pass's other legs: split
and fold on the lineage DAG, the structural-zero audit and the edit rungs,
deferral latches and propagation, genesis anchoring, and vocabulary growth;
and the doctrine's disciplines over them: the noise filter, the examiner fan,
the code's readings of independence and watch direction, the amend-only
abstraction claim and the decline override, attacker precision, the recall stream, the lens lifecycle, revision routing,
the port miss stream, the key-space floor, the refusal of a rung with no
operator, the true-miss floor, the precision slot, the second retirement
key, anchor resolution, the late steer sweep, the antichain flag, and the
seeded controls.
