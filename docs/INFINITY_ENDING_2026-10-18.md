# Infinity: a last chance, then a real ending

**Date:** October 18, 2026. **Current local prototype:** 1.13.0. **Status:** the corrected candidate passed its frozen confirmation and focused rules/recovery checks. Actual human clarity, rewarding difficulty and replay preference remain unverified.

## Resume here

Infinity previously had no Nightfall and could keep running after its deck emptied. Four saved cases reached the 100-turn software budget. Two tactical cases still had legal actions but ranked them below passing; two scoring cases had no Toys in play and recovery engines that needed a Toy as payment. Memory accumulated without useful progress. A software stop was correctly reported as diagnostic, but it did not supply a satisfying game ending.

The new scenario gives the player a bounded final phase and one recovery decision. It also removes a guaranteed protection recipe discovered during development. All 31 cards and seven other objective dictionaries are unchanged. The primary still needs an empty deck, three Toys and two Rituals in play; the alternative still needs eight counted Toy sacrifices, with First Memory counting twice.

## Current rules

1. **First Memory is offered from visible groups of three.** Choose a Toy from the current group and put it in hand. If no Toy is present, move that group to the bottom and inspect the next. Shuffle after choosing. First Memory is not a free starting permanent. Memory Loop remains a guaranteed hand card, and the turn-one Dirge search remains available when a copy is still in the deck. Normal setup ends with five hand cards and no permanents in play.
2. **Late Creep threatens the board.** From effective round six, mill two cards, then choose a controlled Toy to exile. This is not a sacrifice and grants no sacrifice credit by itself. Printed protection and Creep skips still work. An actual Beloved Friend sacrifice used to protect another Toy still has its normal consequences.
3. **The first empty deck fixes a deadline.** Finish by the end of that night round plus three. Refilling the deck does not restart it. Earned extra turns finish before that final night round closes. If a variant starts empty, the clock begins in round one when play starts. Victory checks take priority over the ending.
4. **Last Stitch is available once after unravelling begins.** Spend two Memory to return one Toy or Ritual from discard to hand. It cannot retrieve a Spell or hidden exiled card. It does not cast, reanimate or automatically play the card. A later play pays normally or uses the available free Toy play. The use is consumed even if another target might later be preferable.
5. **An unfinished night ends as `LOSS_UNRAVELLED`.** This is a printed game loss, distinct from Nightfall and software diagnostics. The Play page shows the deadline and Last Stitch status; recovery buttons name the target and Memory cost. Experiment summaries count the new ending as a loss, and the general loss filter includes it.

There is no fixed global Nightfall round for this scenario. The deadline depends on actual deck exhaustion, is recorded once, and follows the night clock rather than counting earned extra turns as new night rounds. Existing Flashback/evolution discounts are unchanged.

## What the rejected prototypes taught us

All development uses already consumed **133000–133049** seeds. These are investigations and selection evidence, not independent confirmation or preferred-win-rate tuning.

| Draft | Finding and disposition |
|---|---|
| A: three-round final phase only | The four budget cases become explicit losses, but the basic prepare-and-wait routine still wins 50/50. Finite endings alone do not address automatic play. |
| B: A plus one recovery | The four cases can win, but the same routine remains 50/50. Not sufficient. |
| C: add late Toy exile, without recovery | Adds pressure but leaves the old cases without a useful last recovery. Retained as a comparison. |
| D: pressure plus one recovery | Scoring wins 48/50, tactical 42/50; the basic routine wins 25/50. A stronger routine then chooses Echo Bear through the whole-deck tutor, declines optional sacrifices and protects Bear from exile: **50/50 primary wins**. Rejected as the final design. |
| E: offer First Memory from groups | Initially appeared promising, but both prototype and integration shared a setup bug: the reused handler placed scenario-seven First Memory in play. The intended rule requires hand. Its favorable observations are not evidence for the intended setup. |
| F: correct hand placement and shuffle | Development records scoring 5 primary / 43 alternative / 2 losses; tactical 8 / 31 / 11. Basic and stronger routines win 22/50 and 36/50. Frozen before fresh confirmation. |

The setup bug came from a scenario-number test in an older shared handler. Destination now follows the setup component's actual meaning. The new scenario explicitly requests its post-choice shuffle. Independent opening/zone tests were checked before confirmation. `setup-correction.json`, the E source archive and the original projection remain visible; matching two implementations had not proved rule fidelity.

A–E trace files are unofficial developer subclasses over the frozen 1.12 runtime. Their inherited base version labels do not make those experiments official 1.12 rules or compatible stored notebooks. Their source scripts are necessary to reproduce them. Only the formal control/candidate jobs below use the canonical stored-experiment protocol and exact runtime identities.

## Fresh frozen confirmation

Seeds **134000–134099**, 100 per player, selected before running. Each row has the same seed range in both arms, but setup/rules changes can alter subsequent draws and event consumption. P/A/L/D means primary / alternative / printed loss / software diagnostic.

| Player | Control 1.12 P/A/L/D | Current 1.13 P/A/L/D |
|---|---:|---:|
| Random | 12 / 87 / 0 / 1 | 6 / 58 / 36 / 0 |
| Scoring | 5 / 90 / 0 / 5 | 7 / 85 / 8 / 0 |
| Tactical | 14 / 83 / 0 / 3 | 32 / 48 / 20 / 0 |

All **300 candidate attempts are valid endings**: 236 wins and 64 unravelling losses, with no engine/action/turn-budget diagnostics. The control has 291 valid wins and nine diagnostic stops. Diagnostics are not losses or wins; paired win comparisons exclude invalid baseline pairs and report those exclusions. This is a deliberate change to challenge and endings, not a win-preserving tactical repair or proof of a population-wide difficulty improvement.

Both victory routes occur under each purposeful player. Scoring still mostly takes the alternative; tactical obtains more primaries and loses more often. Neither is an expert model. Route counts alone do not establish strategic richness or rewarding difficulty.

Two separate scripted counterfactuals use the same block:

| Routine | Control | Current prototype |
|---|---|---|
| Prepare and wait: free Toys, guaranteed Memory Loop, reserve one recovery, then pass | 80 primary / 20 alternative | 22 primary / 11 alternative / 67 losses |
| Prepare and protect: prefer offered Echo Bear, decline optional Toy sacrifices, use Bear against exile | 98 primary / 2 budget stops | 59 primary / 41 losses |

These routines are developer mixins, not permanent players or extra independent samples. Their results support the narrow claim that the sampled automatic recipes no longer guarantee victory. They do not rule out every repetitive strategy. Strong protection remains useful when offered; it is not erased to force a preferred rate.

The four original diagnostic seeds now all end before a budget: scoring 133004 and 133016 win the alternative in rounds four and six; tactical 133004 wins the alternative in six and 133015 the primary in twelve. These are whole-redesign comparisons on consumed seeds, with changed openings. They are not direct interventions into the exact old terminal positions.

## Decisions and saved-game recovery

Three automated public-option recipes use normal setup/resources, without injected goal counters or fixture mana:

| Seed and recipe | Ending | Night round | Accepted choices |
|---|---|---:|---:|
| 133000, primary-oriented | Primary, Last Stitch used | 12 | 52 |
| 133003, ordinary public-menu | Alternative, Last Stitch used | 15 | 41 |
| 133011, ordinary public-menu | Unravelled at its deadline | 19 | 55 |

All export/restore to their exact final hashes. Each cold-reopens a Last Stitch request and a Creep exile request, then follows the saved continuation exactly. The loss example pauses inside Creep after the deadline is armed. Undoing Last Stitch restores its unused flag, Memory and pending request; replaying the accepted action consumes it once again. These are automated interface fixtures, not actual human observations or optimal strategies.

The primary example also supplies a decision branch. At the identical round-twelve Last Stitch request, recovering **Plushcaller** leads to the recorded primary win. Recovering **Ghost Doll** instead, then using the same primary-oriented public recipe, ends in an unravelling loss in round fifteen. Both exports restore correctly. Later random-event consumption can diverge; this does not prove the other choice is always wrong or that another continuation could not recover. It does show different consequences of a visible, one-use resource decision.

The current sixteen-route matrix now has **four ordinary-opening scripted routes** (both Loop and both Infinity routes) and twelve declared controlled positions. Two additional controlled Infinity examples and two old Loop examples remain separately labeled. No matrix is sixteen independent natural-deal wins.

## Verification, scope and recovery

- **51 focused pre-confirmation checks passed** for the ending, fixed deadline, refill, extra turns, win priority, exact recovery cost, one-use limit, unavailable targets, exile/protection, all-eight human completion and earlier route examples. **Three reveal/privacy checks** then covered the authorized visible group and existing hidden/search boundaries before freezing.
- **31 final integration checks passed** for current normal-opening routes, ending labels through the in-memory HTTP handler, undo/cold recovery, stale/illegal input, old-build protection and legacy compatibility. These selections overlap; do not sum them as independent observations. No full suite was run.
- **600 formal games strictly replay** under their respective actual 1.12/1.13 runtimes. Another **140 sampled final hashes match across the other seven scenarios**. Every card byte and the other seven objective dictionaries match the control.
- The new exile primitive uses the central movement/protection path. Removing its one handler branch restores the former effect handler AST exactly. Payment, movement/prevention, draw, card play and existing tactical-choice method bodies remain unchanged. New Last Stitch scoring uses public board deficits and offered targets, not hidden order or future RNG.

The formal phase contains six experiment IDs / 600 attempts: 591 valid and nine diagnostic attempts, all diagnostics in the control. Development probes, recipes, compatibility runs, witnesses and decision branches are separate. The new clock and recovery-use flag are serialized for Infinity; old records are not rewritten or migrated. Human saves bind the updated adapter as well as engine/catalog, so earlier nights still require their original builds.

Evidence is in `results/studies/2026-10-18-infinity-ending/`. `final-plan.json` freezes the corrected source/data, samples and gates. `before-runtime.tar.gz` recovers 1.12; `final-runtime.tar.gz` preserves 1.13. The E archive is an explicitly rejected development integration, not a release. Current experiments can be inspected with:

```sh
python3 main.py serve --database results/studies/2026-10-18-infinity-ending/candidate.sqlite3
```

The portable `2026-10-18-infinity-ending-round.zip` includes plans, prototypes and counterexamples, correction evidence, databases/results, strict witnesses, current route examples, paused/full human exports, test receipts, source archives and a SHA-256 manifest. Expanded runtime directories and caches are omitted. `results/` is Git-ignored; include the ZIP explicitly in a handoff.

No browser render, actual voice/device use, enjoyment observation, commit, push, deployment or publication is implied. The overall goal remains active: this creates clearer choices, a recovery opportunity and a real ending in a previously non-ending scenario; actual fairness, clarity and repeated-play preference remain unverified.
