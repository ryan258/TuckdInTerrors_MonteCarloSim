# Ordinary opening examples for all sixteen victory routes

**October 18, 2026. Model 1.13.0 unchanged.** Every victory route now has a complete ordinary-opening guided-choice example. Twelve newly recorded examples join the four existing Loop and Infinity examples. Rules, cards, objectives, permanent player policies and the human adapter are unchanged. This establishes selected legal routes from ordinary setup; human enjoyment, rewarding difficulty and replay preference remain open.

## What changed

The earlier route matrix used four ordinary openings and twelve supplied positions. Supplied positions independently checked goal mechanics, but could not establish that ordinary deals supplied the required resources. The current matrix uses sixteen ordinary-opening sessions. Fourteen current controlled examples and two historical Loop examples remain supplementary checks with distinct names.

The new recipes answer only actual guided-play requests. They do not move cards, set counters, supply mana, replace dice or inspect future random values. The basic recipe reuses the existing offered-action heuristic. Goal-directed recipes prioritize effect mana, repeated First Memory reanimation, or Storm sequencing. The final Storm recipe also retains useful cheap non-Toys during discard decisions. These are example drivers, not new permanent AI profiles or claims of expert play.

The selected examples, seeds, night rounds and accepted choice counts are listed in [the current route matrix](CARD_AND_ROUTE_EXAMPLES.md#the-sixteen-victory-checks). Choice counts include target selection and ordering prompts; they do not measure meaningful decisions or play duration.

## Discovery and rejected routines

The first plan froze a 20-seed development block, **135000–135019**, for six objectives lacking ordinary guided-route examples. The basic recipe completed 120 attempts: 47 primary wins, 52 alternative wins, 20 Nightfall losses and one action-budget diagnostic. It found nine of the twelve missing routes. First Night's alternative, Whisper Wake's primary and Threadbare's primary were not observed. Those absences were not treated as impossibility.

A goal-directed recipe then reused the same consumed block for those three objectives, 60 attempts. First Night produced five alternative wins and fifteen losses; Threadbare produced fifteen primary wins and five losses. Whisper Wake produced thirteen alternatives and seven losses, with no primary. This is development evidence, not independent confirmation or a comparison of game difficulty.

The known historical Storm seed **2060** was separately checked under the current runtime. Canonical tactical still wins its primary, while the basic and first goal-directed guided recipes lose. That discrepancy directed attention to the recipes' card retention and choices rather than a rule change.

A revised Storm recipe keeps both Fluffstorm and useful cheap non-Toys, while sequencing other casts before Fluffstorm. Across the consumed 20-seed block it produces two primaries, eleven alternatives and seven losses. Seed 2060 separately produces an alternative. The first new primary, **135008**, is the selected normal-opening witness. All attempts and the unsuccessful earlier recipes remain in the study; the selected witness is not a fresh holdout result.

The three screens contain 120, 60 and 21 attempts with deliberately overlapping seeds. The historical check adds three observations under different drivers; the saved-choice branch is a separate intervention. Tests, restore operations and repeated replays are verification, not additional independent games. No combined win percentage is reported.

## One decision preserves a fallback route

At seed **135008**, round three, saved request index nine, Fluffstorm is legal. The recorded primary line instead plays The Moment Before Falling Asleep, retains its enablers and later casts Fluffstorm after five earlier non-Toy casts. It wins the primary in round five.

Changing only the answer at that identical request to cast Fluffstorm immediately, then continuing with the same deterministic recipe, wins the alternative in round six without a qualifying Storm event. The original prefix and request token match, and both final exports restore exactly. The original save is unchanged.

This is a concrete example of an early resource decision changing the route while retaining a fallback win. It does not establish that the earlier cast always gives up the primary, that every later continuation loses that opportunity, or that a person would discover either plan. Later random-event consumption may diverge. The branch and its limitation are recorded in `storm-counterfactual.json`; [the executable branch case](../tests_workbench/test_storm_opening_recipe.py) reproduces it.

## A diagnostic that remains visible

The basic Choir recipe at seed **135004** repeatedly sacrifices and replays remembered Keeper with Dirge present. It reaches the 200-action software limit after 99 cycles while accumulating effect mana and Memory without winning. This is `BUDGET_ACTIONS`, not Nightfall, a new printed loss, or proof that no useful action existed.

The canonical player already has a public-resource stopping safeguard for this pattern; the deliberately simple menu driver bypasses that policy selection. This result is a limitation of the example driver. Its full diagnostic trace remains available, and no global balance conclusion is drawn from the screen. Future driver screens should include a declared no-progress check rather than silently raising the budget.

## Verification and remaining work

**32 focused route cases passed in 10.70 seconds:** sixteen ordinary-opening routes, fourteen supplied-position examples and two historical Loop examples. Each of the twelve new ordinary routes checks literal goal counters, exact export and restore, and cold reopening at a pending public choice followed by its accepted continuation. During those new cases, base simulated-player `choose`, `yes` and `decide` methods are replaced with failures, checking that the guided game supplies those decisions through its own interface.

**One focused branch case passed in 0.25 seconds.** It verifies the identical request and prefix, the round-five primary versus round-six alternative, exact restore of the changed line, and preservation of the original saved session. These selected cases are not a full-suite run.

The assembled matrix restores all sixteen current full transcripts under their actual engine, adapter and catalog identities. Frozen source hashes match both discovery plans. The catalog and production runtime remain byte-identical to the start of this round. The new curated example database passes SQLite integrity checking.

Reachability is now supported for all sixteen routes. Still open: independent remaining card branches, the undefined generic Memory Anchor note, strategy dominance, route discoverability, human clarity and rewarding losses, actual desire to replay, and Ryan's browser/voice/device acceptance. The ordinary examples should guide those investigations; their existence does not close them.

## Evidence and recovery

Study folder: `results/studies/2026-10-18-ordinary-openings/`. The three plans, recipe source hashes, every attempted outcome, selected complete sessions, requests, traces, paused saves, diagnostic, branch and audit are retained. `current-route-matrix.json` identifies the sixteen ordinary routes separately from supplementary cases. The curated `route-examples.sqlite3` holds the sixteen completed sessions for local review; it is not a populated experiment-results campaign.

To inspect those saved nights through the existing local Play interface:

```sh
python3 main.py serve --database results/studies/2026-10-18-ordinary-openings/route-examples.sqlite3
```

The portable `2026-10-18-ordinary-openings-round.zip` preserves the study, current source archive and a SHA-256 manifest. `results/` is ignored by Git, so include that ZIP explicitly in a handoff. Earlier source archives and reports retain their original scopes; stored hashes are not migrated. Work remains local and uncommitted.
