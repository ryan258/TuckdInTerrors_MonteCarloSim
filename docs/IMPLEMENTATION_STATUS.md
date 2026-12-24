# Implementation status and evidence — updated 2026-12-24

## Current revision

The [playtest-system update](PLAYTEST_SYSTEM.md) adds frozen cross-runtime plans, focused rule gates, seed reservations/history, route-preservation gates, checkpointed repetitive-strategy probes, bounded replay grouping, interactive decision branches and transcript-anchored observations. The game engine, human adapter and catalog bytes stay unchanged at **1.13.0**. Verification includes the archived 1.12/current 1.13 workflow and focused protocol/HTTP/recovery checks; human enjoyment and browser/device acceptance remain open.

The runtime remains **1.13.0** after the [ordinary-opening round](ORDINARY_OPENINGS_2026-10-18.md). All sixteen victory routes now have complete normal-opening guided-choice examples; twelve new cases verify literal counters, exact restore and cold resume. Fourteen controlled positions and two legacy Loop cases remain separate. A saved Storm branch retains an alternative when an early cast gives up the recorded primary. The basic Choir driver's action-budget stall remains visible, and the development screens are not pooled as independent samples. **32 route cases and one branch case pass**; no full-suite or human acceptance is implied.

Current model/package **1.13.0** gives Infinity a defined final phase after exhaustion, late Toy exile pressure, a visible three-card First Memory offer to hand, and one two-Memory Last Stitch. Both victory conditions are unchanged. All 300 final candidate games have valid endings and both purposeful players reach both routes. The two scripted waiting/protection routines no longer win automatically. All 600 formal games strictly replay in their actual builds; 140 sampled hashes match across the other seven scenarios. All card bytes and the seven other objective dictionaries are unchanged. Normal-opening primary/alternative/loss examples verify cold reopen, interruption inside Creep, Last Stitch undo and exact export/restore. The initial setup destination bug and rejected automatic recipes remain explicit. See [the Infinity review](INFINITY_ENDING_2026-10-18.md) for focused checks, limits and archived builds. Browser/device and human preference remain unverified.

Previous model/package **1.12.0** gives Last Thread an optional First Memory discard-to-hand recovery after drawing one, while Nightlight retains the temporary sacrifice reward. Cost/quantity stay unchanged; thirty other cards, all objectives and the human adapter were unchanged in that pass. Only current tactical's `yes` method added a scoped refusal for a secured Threadbare primary. The screen had unchanged outcomes; confirmation recorded one lost First Night scoring win and one recovered Choirbox tactical win. Four Infinity budget cases remained in both arms; no new diagnostic seed/status appeared. The first failed evaluator and its correction to the written gate remain explicit. All 517 primary outcomes and 883 alternative outcomes from consumed Threadbare regression were retained, with two primary states changing. See [the role study](LAST_THREAD_ROLE_2026-10-18.md) for its exact evidence scope.

Previous model/package **1.11.1** integrates the reviewed Loop opening and the Threadbare reservation correction. Loop starts Memory Loop, offers First Memory from the visible hand, uses a three-design hand-recovery alternative and ends in round six. Both routes have ordinary-opening scripted sessions with exact save/restore and cold resume; one skipped-main-phase example recovers a round later. All 300 frozen final-confirmation games strictly replay under their actual 1.11.0 runtime and match the integrated 1.11.1 hashes. Another 140 hashes per runtime match across the other seven scenarios. The seven-round waiting exploit and six-round/no-cue failure remain explicit rejected drafts. See [the Loop review](LOOP_OPENING_REVIEW_2026-10-18.md) for its outcomes, source boundaries and acceptance limits.

The separate **1.11.1 Threadbare correction** permits current tactical to reserve a useful midgame Goodbye despite Beloved Friend's optional protection. It recovers original loss **76083**, leaving **27** in that inventory. Across 1,500 paired seeds, all **517 primary hashes** and **882 previous alternative outcomes** are preserved. The two fresh 100-seed blocks have identical hashes and no additional recoveries. Another 200 compatibility hashes and 98 strict witness replays match. Only the reservation method changes in that pass; card/objective data and the human adapter are unchanged from its starting checkout. See [the protected-reservation study](THREADBARE_PROTECTED_RESERVE_2026-10-18.md) for its exact scope, focused verification and archived runtimes.

Previous model/package **1.10.0** corrects Fluffstorm's empowerment after Shadow Puppet replaces Spirit creation with Memory. Only `execute_effect` changed in that round; card/objective bytes, policy methods and human adapter remained unchanged. **105 focused checks passed**, including representative behavior and literal paid costs for all 31 designs and sixteen scoped victory examples. Fifteen route examples use declared positions; one records a normal-opening scripted session. They are not sixteen natural-deal wins or exhaustive conformance. All 1,300 stored Threadbare hashes matched, preserving 451 primary and 757 alternative wins. See [the examples](CARD_AND_ROUTE_EXAMPLES.md) and [the conformance round](CONFORMANCE_ROUND_2026-10-18.md).

Guided human play is now implemented at `/play`, with the short `./play` launcher. It offers legal actions, public card/goal/resource views, human choices inside effects, automatic local transcripts, undo and exact-build export/restore. Forty focused checks and persistent scripted primary/alternative/loss and mid-effect recovery witnesses support the functional claim. The HTTP handler was exercised in memory; no browser render, voice/device acceptance or human enjoyment has been verified. See [guided-play evidence](GUIDED_PLAY.md). That delivery used engine/content model 1.9.0; current human sessions additionally bind the current engine and their adapter hash. The [two-origin Loop proposal](LOOP_CHOICE_PROBE_2026-10-18.md) was rejected because a new fixed Keeper opening still wins on turn three.

Previous policy revision **1.9.0** changes only Threadbare tactical's recognition and optional-protection choice during the verified final-night Goodbye finish. The original inventory falls from 31 to 28 remaining losses. Across 1,300 paired seeds, all 451 primary hashes and 749 alternative outcomes are preserved; eight losses become alternatives, including one fresh confirmation recovery. Another 200 compatibility hashes match. Card/objective bytes are unchanged from 1.8. The [Beloved Friend study](THREADBARE_BELOVED_FINISH_2026-10-18.md) records the frozen builds, per-seed gates, 151 passing focused tests, witnesses and verification limits.

Previous game revision **1.8.0** makes Wild Night require established First Memory for either route and 5 total held/spent Memory for the primary. A new optional Dreamcatcher hand-exile choice gives direct control over establishing that identity. The final fresh 50-seed cells yield 34 primary / 12 alternative / 4 losses for tactical, 32 / 11 / 7 for scoring, and 13 / 7 / 30 for random. These are scenario-specific prototype observations, not a fun or universal-difficulty verdict. All 280 stored state hashes across the other seven scenarios matched the new runtime, and all card definitions are unchanged. See [Wild Night agency](WILD_NIGHT_AGENCY_2026-10-18.md) and [open game-completion evidence](GAME_COMPLETION.md). Scoring remains default, with historical tactical players preserved. The earlier [Theater study](THREADBARE_THEATER_FINISH_2026-10-18.md) and preceding studies retain their original runtime/content identities. Historical verification below describes the earlier 1.0.0 runtime; it is not a fresh full-suite result.

The project now has a working local design workbench and a new canonical runtime. It is ready for small, inspectable experiments under the documented rules model. Exceptional game balance, expert strategy and comprehensive human acceptance are still work to establish. This document supersedes earlier phase-completion claims.

## What changed

| Area | Current implementation | Evidence / limit |
|---|---|---|
| Content | 31 unique designs, 40 base copies, all eight objectives; real objective references; quantities and bans applied | Catalog validation and real-data setup regressions. Full nested parameter schema remains future work. |
| Engine | Legal-action enumeration; payments; turn/night clocks; central zone transitions; triggers, replacements, recursion guards; per-game state | Current 56 registered action names have branches. This is not 56 independently certified semantics. |
| Memory | Stable physical First Memory identity, Flashback, evolution, scenario modifiers, delayed rewards | Explicit new decisions in RULES.md; generic Memory Anchor remains undefined/unimplemented. |
| Players | Four current players and preserved Tactical 1.1/1.2; separate policy/environment randomness | Both route outcomes observed under current Threadbare tactical play; frozen control methods/hash checks and limitations are linked above. No expert/optimal-play claim. |
| Experiments | Frozen catalog snapshot, seed schedule, rule version, engine hash, notes and numerical changes | SQLite checkpoints, pause/resume/recovery, same-engine baseline validation. One process per database. |
| Analysis | Valid/diagnostic separation, outcome counts, Wilson interval, length distribution, dead turns, paired differences | Synthetic statistical cases plus persisted experiment integration. No causal card attribution or multiple-testing correction. |
| Replay | Regenerated trace with choices, dice, actions, movements and turn states; final checksum | Verified in tests and in the browser. Requires the original engine implementation. |
| Browser | Local assets, notebook, variants, comparison, library, native charts, trace filters, export/print; new guided Play page | Browser baseline → variant → comparison → replay and notebook reload exercised. Print output and assistive technology not formally accepted. |
| CLI | Source launcher, installed entry declaration, validation/catalog/run/history/resume/replay/serve | Source CLI/catalog verified. Wheel build/install not verified in this environment. |
| Documentation | Current quick starts, rules ledger, capability evidence, staged roadmap, retained review and historical guide | Old phase/scorecard/review documents now carry historical banners; PowerShell scaffold exits before writing. |

## Architecture

```mermaid
flowchart TD
  JSON[Card and objective JSON] --> Catalog[Catalog validation and numerical variants]
  Catalog --> Game[Game state, legal actions, effects and outcomes]
  Policy[Seeded player policies] --> Game
  Game --> Experiments[Experiment service and statistics]
  Experiments --> DB[(SQLite manifests and game checkpoints)]
  DB --> Replay[Seeded replay and checksum]
  Replay --> Game
  Experiments --> CLI[CLI adapter]
  Experiments --> HTTP[Local HTTP adapter]
  HTTP --> UI[Browser notebook, cards and traces]
```

- `catalog.py`: content loading, bounded numerical changes, references, registries and content fingerprint.
- `engine.py`: authoritative state, rules execution, choice/AI policies, scenario modifiers, diagnostics and deterministic result.
- `experiments.py`: persistence, job state, summaries, paired comparison and replay service.
- `cli.py` / `__main__.py`: all command-line entry points. Root `main.py` is a checkout launcher.
- `web.py`: loopback-only HTTP, one background worker, bounded queue, same-origin checks and local assets.
- `assets/`: semantic HTML, local CSS, browser rendering and sequential progress polling.
- `tests_workbench/`: current targeted regression suite.

The old `game_logic`, `game_elements`, `ai`, remaining `simulation` (`balance_analyzer.py`, `scorecard_generator.py`, `simulation_runner.py`), old browser assets and `tests/` remain as historical/reference code; unreferenced legacy simulation modules (`analysis_engine.py`, `data_logger.py`, `visualizer.py`) and unused imports/helpers were pruned without altering canonical `engine.py`, `play.py`, or `catalog.py` bytes (preserving the 1.13.0 `ENGINE_HASH`). They are not called by the current CLI/browser entry points. Do not import them to extend the current workbench. Their eventual archival/removal is a deliberate follow-up; mixing old result types with this runtime would recreate the original integration failures.

The engine is currently one substantial module with scenario-specific branches. That keeps the initial repair inspectable but is not the final extensibility architecture. Extract primitives, event handling, objective modifiers, observations and policies after golden traces stabilize. Avoid a generic plugin framework before the current game's rules are settled.

## Verification performed

Runtime: local Python 3.14. These are targeted checks and the full workbench regression suite, not the historical/retired 1.0.0 suite.

- Full workbench test suite (`tests_workbench/`): **485 passed in ~22s** across 22 test modules covering engine mechanics, all 31 card designs and behaviors, all 16 victory routes with ordinary-opening guided traces, frozen study runners, and HTTP workbench hosting.
- Initial current-engine/experiment regressions: **56 passed**, HTTP test excluded because the sandbox initially could not bind a port.
- HTTP create → results → export → replay/origin check, with loopback access: **1 passed**.
- New delayed-memory, two-evolution, Wild Night double-target and worker-resume regressions: **4 passed**.
- After final engine/worker changes, focused replay/persistence/changed-rule/HTTP selection: **30 passed, 31 deselected**. This repeats relevant earlier cases; it is not 30 additional unique tests.
- Same-engine baseline/replay rejection case added afterward: **1 passed**. There are **63 collected cases** in the new suite; counts above include overlapping selections.
- Final Flashback entrance/exile regression plus seeded replay selection: **25 passed, 32 deselected**. The local demonstration experiments were regenerated after this engine change; both seed-0 replays were verified again.
- Source catalog validation: **31 designs, 40 copies, eight objectives**, no unresolved current IDs or unsupported registered action names.
- JavaScript syntax check passed; Git whitespace check passed with `core.whitespace=cr-at-eol` for the existing CRLF files.
- Browser: saved a 20-game First Night scoring-policy baseline on seeds 0–19; opened a verified seed-0 loss replay; used the baseline to reduce only Cow mana cost from 2 to 1; ran 20 paired games; reloaded and reopened persisted results. Card-library search and the in-app rules view were also exercised, with no browser console errors observed. Native focus now moves to a selected result, reducing scrolling on a narrow display.

The browser example is stored in the ignored local `results/workbench.sqlite3` database:

| Example | Result | Meaning |
|---|---|---|
| First Night verification baseline | 13 wins / 20 valid games; 0 diagnostics; Wilson interval 43.3–81.9% | Workflow smoke example |
| Cow cost 1 comparison | 14 wins / 20 valid games; 0 diagnostics; 20 valid pairs; +5 percentage points | One changed outcome; too small for a balance verdict; no paired interval shown below 30 pairs |

These numerical examples are not adopted game changes. Base card costs remain unchanged. Other scenarios' difficulty and policy strength have not been established by a large experiment campaign.

## Verification not claimed

- No full historical test suite or large simulation campaign was run.
- No installed wheel smoke test: the active Python lacks setuptools, and the system Python's setuptools predates the declared build requirement. Source execution needs neither package installation nor downloads.
- No Windows/other-Python runtime acceptance, formal screen-reader/voice/zoom acceptance, print review, stress/concurrency study, or measured performance guarantee.
- No claim that all card combinations, all 16 win paths, or every nested optional branch have independently witnessed expected outcomes.
- No human tabletop fun/balance validation or approval of the rule interpretations.

For a later owner-run packaging check in a development environment, `python3 -m pip wheel . --no-deps -w dist` builds the artifact; install that wheel in a clean environment and run `run-sim validate` from outside the checkout. Build tooling may need downloading. Do not infer successful installation from the source launcher.

## Review disposition and next decisions

The pre-rebuild [review](PROJECT_REVIEW_2026-10-07.md) remains the comprehensive inventory: **33 correction proposals and 28 enhancement proposals**. It describes the original code at review time, not a second list of current defects.

The largest correction groups now have replacements: data/cost execution, missing actions, objective IDs/setup/timing, randomness, diagnostic outcomes, CLI/web/report integration, persistence, progress/accessibility primitives and contradictory launch/completion documentation. Closure is partial where a proposal also required exhaustive semantic fixtures, full schema validation, retention/restore, independent replay or device acceptance. Those are not silently marked complete.

Enhancement proposals now represented include a rules ledger, numerical authoring, persistent experiment manifests, basic statistical comparison, trace inspection, offline content access and accessible input controls. Advanced card authoring, general sweeps/matrices, strong planning AI, card-exposure analysis, finished printable game material and complete content conformance remain in the [prioritized roadmap](../ROADMAP.md), with concrete acceptance criteria.

## Git and delivery state

The 1.13.0 canonical runtime, workbench regression suite, standalone export tooling, compatibility web launcher, and updated documentation are committed on `main` (`c3a7e43`..`f38fae4`). Subsequent maintenance removes unreferenced legacy simulation modules (`analysis_engine.py`, `data_logger.py`, `visualizer.py`) and unused imports/helpers across legacy modules, `web.py`, and test suites while keeping `engine.py`, `play.py`, and `catalog.py` byte-identical to 1.13.0 so existing `ENGINE_HASH` replays and exports remain valid. The local server is for personal use on loopback, not a hosted multi-user service.
