# Experience audit and Wild Night agency revision

**Date:** October 18, 2026. **Current prototype:** 1.8.0. **Overall game-completion goal:** active and unproven. **Adopted local change:** Wild Night candidate B, with deliberate First Memory selection and a Memory-based primary.

## What the broader goal changed

Improving Threadbare's player was useful, but recovering more simulated wins does not establish that the game is fun, rewarding or replayable. A small current-state screen checked all eight scenarios, then followed the clearest early-finish problem in Wild Night. The next open design lead is Loop's guaranteed three-turn recipe. [Game completion evidence](GAME_COMPLETION.md) retains the full objective, requirements and missing human/playable-material evidence.

The current app remains a simulation workbench. A human-play session, accessible play route and enjoyment/replay evidence have not been fabricated from these results. The goal is not complete.

## Current eight-scenario screen

Model 1.7.0, 20 seeds **90000–90019** per cell, scoring and tactical. All 320 attempts were valid; observed runs reproduce their stored final-state hashes. P/A/L means primary / alternative / Nightfall loss. These are exploratory cells, not precise difficulty estimates.

| Scenario | Scoring P/A/L | Tactical P/A/L | Relevant observation |
|---|---:|---:|---|
| OBJ01 | 16 / 1 / 3 | 13 / 1 / 6 | Introductory routes both appeared. |
| OBJ02 | 0 / 13 / 7 | 1 / 11 / 8 | Only one tactical primary; Storm route remains a design/policy investigation. |
| OBJ03 | 10 / 7 / 3 | 10 / 10 / 0 | Both routes appeared under both players. |
| OBJ04 | 10 / 0 / 10 | 20 / 0 / 0 | Tactical won all 20 on turn three with the guaranteed opening recipe. |
| OBJ05 | 0 / 17 / 3 | 5 / 13 / 2 | Tactical found both routes; five primaries in this small cell. |
| OBJ06 | 11 / 8 / 1 | 4 / 13 / 3 | Many short wins; opening repetition needs human inspection. |
| OBJ07 | 4 / 16 / 0 | 4 / 16 / 0 | Both routes appeared, with some dead turns; no diagnostics in this screen. |
| OBJ08 | 19 / 1 / 0 | 20 / 0 / 0 | Both players won all 20; tactical all primary, usually before Creep. |

Opening diversity here counts distinct visible action forms, including cards and payments. It does not measure decision depth. A repeated opening may be a useful teaching recipe; a different shuffled opening may still produce the same strategy. Loop's deterministic recipe and Wild Night's early automatic goal are concrete investigation signals, not human fun verdicts.

## Wild Night: the adopted rules

The nine-round clock, Doll roll goal of 10, five exile-play alternative, starting hand, starting two Memory, quantities and banned cards stay intact. The new scenario rules are:

1. **Either win requires an established First Memory.** Dreamcatcher must have exiled a Toy and marked that identity. It may later change zones; remaining exiled is not required.
2. **Primary Memory target is five**, counting held tokens plus tokens already spent. The two starting tokens count. Spending resources is not penalized by a hoarding requirement.
3. **A deliberate remembrance option:** before First Memory exists, Dreamcatcher may exile a Toy from your visible hand instead of its normal deck exile. Choose before seeing the top card. Declining or having no hand Toy keeps the original deck exile. A hand Toy can still be remembered with an empty deck. After the identity exists, Dreamcatcher returns to normal deck exile.

The hand option makes keeping a Toy for remembrance a real available decision. It trades playing that Toy now against establishing an identity that unlocks both goals. It is a scenario modification, not a global change to the Dreamcatcher card. All 31 card definitions and the other seven objective definitions are unchanged.

The ordinary policies are still heuristics. They do not consistently plan to keep a hand Toy or prioritize the new prerequisite. Their results should not be interpreted as expert human performance.

## Rejected approaches and the fairness correction

Raising only the Memory target to 3, 5 or 7 did not solve the early-route problem. A deliberately minimal main-action player still won every development game through primary or automatic/free-play exile progress. That player plays Doll when possible, otherwise takes the first offered action (normally pass); it still accepts optional free plays and uses normal effect choices. It is not literally a no-choice player.

Candidate A added the shared First Memory prerequisite and primary Memory 5. On 50 fresh seeds **93000–93049**, scoring won 47/50 and tactical 45/50, with both routes. It passed numeric reachability/agency proxies. However, every tactical loss lacked First Memory despite Dreamcatcher having been played. Some sequences kept exiling non-Toys from the deck while accumulating more than enough other counters. The detailed loss review exposed a potentially frustrating chance gate, so A was replaced rather than accepted from its percentages.

Candidate B adds the optional visible-hand remembrance choice. It was frozen before new seeds **94000–94049**. The prototype gate was clarified before B testing: at least half of successful scoring/tactical games should reach Creep's night round four, rather than relying on a mean that could be inflated by long outliers. No changes were tuned on B's confirmation outcomes.

The developer deadline probe also inspected shorter clocks; no deadline change was adopted. Candidate B retains the nine-round clock to leave room for recovery.

## Final fresh-seed results

Each cell contains 50 valid games under the same compatible 1.8 engine. Classic content omits the new flags and retains its former semantics; candidate B uses the adopted catalog. P/A/L counts include every valid attempt.

| Player | Classic P/A/L | Candidate B P/A/L | Candidate mean elapsed turns, wins | Candidate mean night round, wins |
|---|---:|---:|---:|---:|
| Random | 25 / 9 / 16 | 13 / 7 / 30 | 6.25 | 5.75 |
| Scoring | 50 / 0 / 0 | 32 / 11 / 7 | 4.42 | 3.86 |
| Tactical | 49 / 1 / 0 | 34 / 12 / 4 | 4.59 | 3.98 |

Scoring wins 43/50 and tactical 46/50, versus random's 20/50. Both stronger players have primary and alternative witnesses. At least half their wins reach Creep. All candidate victories have an established First Memory. Tactical confirmation remembers **12 distinct Toy designs**; this is identity variety, not proof of 12 materially different strategies.

The minimal-main-action player changes from **32 primary / 18 alternative / 0 losses** under classic content to **8 / 32 / 10** under B. Its mean winning night round rises from **3.68 to 5.83**. It still wins 40/50: optional exile play is a viable route, and ordinary heuristic effect choices still supply substantial decision support. This is evidence against the former early primary shortcut, not proof that active main turns are universally necessary.

The gates required zero diagnostics, every candidate victory remembering First Memory, both routes observed for each stronger policy, at least 30/50 stronger-policy wins, each stronger policy beating random by at least 10/50, the majority-Creep check, and reduced/delayed minimal primary wins. B passed. These are prototype checks, not statistical proof of fun, fairness, expert difficulty or noninferiority.

A and B use different fresh blocks; their percentages are not a paired comparison against each other. The classic/B comparisons within the final block are paired. Lower success is an intentional challenge experiment; the earlier Threadbare policy requirement to retain individual wins is not being used as a universal rule against changing a different scenario's difficulty.

## What remains uncertain

All seven scoring and four tactical B losses still lacked First Memory. The new choice removes reliance on deck luck when a Toy is retained in hand, but it does not guarantee that a heuristic reserves that Toy or deploys Dreamcatcher effectively. Players need a clear explanation that remembrance unlocks both routes. Actual play must establish whether that pressure is satisfying or merely a new gate.

Post-confirmation counterfactuals tested a visible-state policy that retains one hand Toy while Dreamcatcher is in play or hand. Only one of the four tactical losses recovered; the other three remained losses. Board-only and hand/board probe results are preserved. They are diagnostic witnesses, not independently confirmed improvements, and no such policy was adopted. These results argue for investigating engine deployment/choice explanations rather than declaring the game finished.

Loop still has the guaranteed turn-three tactical solution in the current screen. All 16 victory paths and 31 card semantics still need independent examples, and manual/physical play, clarity, rewarding losses, actual replay preference and Ryan's accessibility workflow remain unverified. The overall goal stays active.

## Verification and provenance

**43 focused tests passed in 0.32 seconds.** They cover both prerequisite gates, primary priority, held/spent Memory, unrelated exile, original catalogs, real Dreamcatcher hand/deck choices, decline/fallback, hidden-order/RNG independence, empty-deck remembrance, identity persistence and strict boolean flags, plus existing Wild Night, Theater, persistence/replay and old-engine checks. No full suite was run.

All **280 original final-state hashes** across scoring/tactical and the other seven objectives matched after the final code/data change. Catalog remains 31 designs / 40 copies / eight objectives. Tests and replay hashes are implementation evidence, not independent tabletop correctness.

The saved structured studies contain **44 distinct experiment IDs / 1,240 recorded attempts**, all valid: 320 in the all-scenario screen, 160 Memory-only development, 160 prerequisite development, and 300 each in A and B confirmation. Minimal-player probes, qualitative inspections, counterfactuals and compatibility replays are separate and never pooled as extra independent samples.

Scoring remains the default; no permanent policy profile was added. Work stays local and uncommitted, with no staging, push, deployment, publication or external provider calls. Human enjoyment and completion are not claimed.

## Recovery

Current engine SHA-256: `197d45f2eacedde73f3511ca71d2656899dc9c872f9cc64b44a7ae0d3ad08eea`.

Current content SHA-256: `4a8e4f9bf3f0ef01537ce0ad06ba0845de35263ae43ed151271903e7e1a10f96`.

The final notebook is `results/studies/2026-10-18-wild-night-agency/confirmation-b.sqlite3`:

```sh
python3 main.py serve --database results/studies/2026-10-18-wild-night-agency/confirmation-b.sqlite3
```

Current code replays B's classic and candidate snapshots. Earlier screens require their evaluated runtimes. `before-runtime.tar.gz` preserves model 1.7 before the optional prerequisite; `candidate-a-runtime.tar.gz` preserves A's compatible 1.8 build; `final-runtime.tar.gz` preserves B. The prerequisite development screen used A's identical engine with model identifier 1.7: `prerequisite-runtime.tar.gz` reconstructs that known version pin and classic semantic catalog without changing stored manifests, with its basis recorded in `prerequisite-runtime-reconstruction.json`.

The bundle includes both studies, plans, catalogs, candidates, witness traces, comparisons, tests, archives and this report. Expanded runtimes/caches are omitted because archives recover them. `results/` is Git-ignored; include the ZIP explicitly in a handoff. `docs/GAME_COMPLETION.md` carries the complete objective and the open requirements, rather than treating this one revision as completion.
