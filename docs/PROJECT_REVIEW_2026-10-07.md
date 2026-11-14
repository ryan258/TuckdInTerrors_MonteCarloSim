# Tuck'd-In Terrors project review and development proposals

Reviewed October 7, 2026. Source baseline: `21511ab14721ce94d5089294c3e913cbc0269761`, project version 0.3.1.

The project has a useful Python simulation skeleton and a substantial game-content draft, but it is not yet a reliable model of Tuck'd-In Terrors. The main obstacle is disagreement between the content schema, loaders, rules execution, objective tracking, and reporting. More simulations currently measure those disagreements as well as the game. Repairing that chain is the prerequisite for credible balance decisions.

The intended destination is a local game-design workbench: edit a rule or card, validate it, reproduce a game, compare a variant, inspect why an outcome changed, and resume the work later with minimal reconstruction. Professional quality should mean traceable rules, trustworthy experiments, useful diagnostics, and accessible operation. Accounts, cloud deployment, monetization, and team administration are not prerequisites for Ryan's personal tool.

## Evidence and limits

This review traces both entry points, the complete engine and AI modules, both JSON catalogs, reporting components, web templates and JavaScript, packaging, setup script, documentation claims, tests, historical results, and local Git differences. Static findings below are grounded in the checked-out source. Short execution probes exercised real content and selected boundary failures.

- Inventory: 31 card definitions, comprising 13 Toys, 11 Spells, and 7 Rituals; 8 objectives; 48 card effect definitions; 40 declared deck copies currently reduced to 31 by setup; 4,421 lines under `src`; 94 test functions in the test sources.
- Sixteen targeted existing tests passed on Python 3.14.7: turn manager, action resolver, and Nightmare Creep. This is not a full-suite result or proof of game fidelity.
- Eight short smoke games, one per objective with Scoring AI, confirmed setup/runtime problems. These are diagnostic examples, not win-rate estimates. AI randomness is independently seeded internally, so setting the global random seed does not reproduce these runs.
- Direct probes confirmed draw-count mismatch, free unpaid activation, rejected tap abilities, parsed-cost failure, no-op Nightmare choice, reporting schema mismatch, and source-tree import failure.
- Flask and Matplotlib were unavailable in the inspected Python environment. Web failures were established by tracing calls to absent methods, not by claiming an HTTP/browser acceptance pass. No dependencies were installed, full suite or long benchmark run, or GitNexus index generated.
- No standalone authoritative tabletop rulebook was found in the tracked inventory. JSON text, JSON parameters, and the user guide disagree. Those conflicts need explicit design decisions before behavior can be called correct.

## Git state and change review

At review start, the working tree and index were clean, with no staged, unstaged, or untracked changes. `main` was one commit ahead of the locally recorded `origin/main`, with none behind. No fetch was performed; this is local tracking information, not a statement about the current remote server.

The one local-ahead commit is `21511ab`, titled `chore(system): retire GitNexus skills and standardize agent bootstraps`. Its changes are tooling/documentation maintenance, not simulator implementation:

- Deletes six repository-local GitNexus skill documents and the generated GitNexus-only `AGENTS.md` and `CLAUDE.md` files.
- Rewrites `.gitignore` line endings; ignoring end-of-line whitespace leaves one semantic change: removal of the `.gitnexus` ignore entry.
- Changes no game engine, content, tests, packaging, or web files.

No game regression is attributable to that diff. Maintenance opportunities: retain a small checked-in operator capsule if desired, and decide whether future generated `.gitnexus` data should remain ignored. The title mentions standardized bootstraps, but this repository's diff only removes its old bootstrap files; it adds no replacement. The user-supplied operator instructions remain applicable to this review.

The earlier `ba23d96` commit introduced the web MVP; its current integration gaps are reviewed below. Historical review documents are not validation evidence. The existing `review.md` reports 9/10 maturity and Phase 6 completion, while also acknowledging an unverified testing environment. Current source does not support its overall conclusion.

Only this new review document is added by this task. Existing code, content, and review history remain untouched; no staging, commit, push, deployment, or publication is part of the review.

## How the project currently works

The conceptual game is solo nightmare survival through eight objective scenarios. Toys and Rituals remain in play; Spells generally resolve and go to discard. Mana pays for cards, Spirits contribute to wins and costs, and Memory Tokens are intended to enable advanced effects. A designated First Memory gives scenario/card bonuses. Nightmare Creep escalates pressure, and most scenarios end at Nightfall.

The implementation builds a singleton deck from all card definitions, applies a limited subset of scenario setup, shuffles, draws a starting hand, attaches an AI, and repeatedly executes beginning/main/end phases. Each main phase asks the action generator for plays and abilities, lets the AI select one, and invokes the action resolver. The effect engine mutates game state and invokes the win checker. A 20-action phase cap and 100-turn runner cap limit execution.

```mermaid
flowchart TD
  C[Card and objective JSON] --> L[Data loaders]
  L --> G[GameData]
  G --> S[Game setup and mutable GameState]
  S --> T[TurnManager]
  T --> A[ActionGenerator and AI]
  A --> R[ActionResolver]
  R --> E[EffectEngine]
  E --> W[WinLossChecker]
  T --> W
  W --> F[Final state]
  F --> D[CLI DataLogger]
  F --> B[Separate web result serializer]
  D --> P[Analysis and reports]
  B --> P
```

The module boundaries are worth retaining. Definitions versus card instances, separate AI policies, a runner, and independent reporting are sensible foundations. The problem is that these boundaries lack shared enforced contracts. Data loaded successfully is treated as supported; offered actions are not necessarily legal; execution can silently ignore mechanics; reports interpret absent fields as zero.

| Area | Current standing | What is needed |
|---|---|---|
| Game content | Rich 31-card design catalog and eight thematic scenarios | Canonical rules, references, schema validation, implementation coverage |
| Core engine | Partial mutable-state implementation | Complete costs, choices, triggers, replacements, timing, invariants |
| Objectives | All 16 win-condition branches exist | Real gameplay producers for progress and scenario-specific rules |
| AI | Three heuristic profiles | Legal actions, objective-specific policies, seeded decisions, observed-information boundaries |
| Simulation | Sequential single-game loop plus batches | Reproducibility, diagnostic outcomes, experiment manifests, resumable jobs |
| Statistics | Descriptive rates, means, histograms, scorecards | One result schema, uncertainty, controlled comparisons, honest validity labels |
| Web | Form, progress polling, results template | Functional backend contracts, recoverable jobs, accessibility and browser validation |
| Documentation | Extensive but inconsistent | Concise authoritative entry points and evidence-backed status |
| Testing | 94 source test functions, mainly unit tests | Real-content integration, rule fixtures, invariants, application contract tests |

## Corrections required before trusting results

P1 means a blocker to reliable simulation or a normal advertised workflow. P2 means important reliability or usability debt. P3 means cleanup. These priorities describe this tool's use, not a security incident classification.

### P1 Content and engine contracts

**C01 — The loader drops costs, conditions, and usage restrictions.** All 48 content effects use `conditions`; the loader reads singular `condition`. Ten effect records use `activation_costs`; the loader reads `cost`. `is_once_per_turn` is not loaded. Cradle Song can activate twice with zero mana and gain two Spirits without tapping a Toy. An unsupported condition being ignored is particularly dangerous because it permits an effect that should have been restricted. Sources: `data/cards.json`; `game_elements/data_loaders.py:131`; `game_logic/action_resolver.py:156`.

Proposal: define one versioned effect schema, explicitly migrate legacy fields, reject unknown mechanical fields, preserve conjunctions of conditions, and model activation costs as a validated list. Acceptance: every production card's costs and conditions survive loading; Cradle cannot activate without both required resources; once-per-turn abilities cannot repeat.

**C02 — Shared action names still disagree about parameters.** `DRAW_CARDS` reads `count`, while Echoes of Bedtime Stories supplies `amount: 3`; the real card draws one. Token creation has the same `count`/`amount` disagreement. Return effects expect `card_id`, while data uses `card_to_return_id: FIRST_MEMORY`; conditional actions use `action_if_true` or `action_if_true_sequential`, while execution expects `on_true_actions`. Some nested structures bypass recursive normalization. Nonmechanical metadata also drifts: the loader reads `flavor_text`, while cards supply `text_flavor`, so card flavor is lost in loaded definitions; `rarity` is also discarded. Sources: `effect_engine.py:174`, `:234`, `:284`; data catalog.

Proposal: typed parameters per action, one count convention, explicit symbolic targets, and recursive validation/migration. Acceptance: data-loaded draw-three draws three; First Memory references resolve correctly; both conditional branches execute in fixtures; malformed nested definitions fail before a batch.

**C03 — Most declared action types have no executor.** A recursive source audit finds 50 distinct card action identifiers, 38 without a matching executor branch. Including objective penalties gives 55 identifiers, 43 without a branch. This counts action names, not percentages of playable cards; even matched actions can be incomplete. Missing families include browsing, reanimation, sacrifice, dice, exile play, temporary effects, modal choices, and Creep modifications. Unknown actions only log warnings. Sources: `effect_engine.py:166–375`; both catalogs.

Proposal: implement primitives and supported compositions, register their capabilities, and reject experiments using unsupported mechanics. A restricted verified ruleset can be useful during development, but must have its own explicit identity and cannot be presented as the full game. Acceptance: no run classified as valid contains an unsupported-action diagnostic.

**C04 — Declared triggers and replacements are not wired into game events.** Zone movement ends with a TODO for events. Card data contains leave-play, sacrifice, reanimation, counter, combined play/begin-turn, end-turn, and replacement triggers. Execution primarily dispatches `ON_PLAY`, `ACTIVATED_ABILITY`, and `AT_BEGINNING_OF_TURN`; the latter is not the spelling used by the content's beginning-turn effects. Replacement cancellation currently logs rather than cancels. Sources: `game_state.py:239`, `:296`; `turn_manager.py:110–148`, `:225`; `effect_engine.py:347`.

Proposal: explicit events with before/after state, a deterministic resolution queue, a replacement/prevention window, and terminal checks at defined rules checkpoints. Acceptance: Toy Cow leaves play and creates its Spirit; Dirge Bear reacts to another Toy; Ghost Doll replacement prevents the original move; beginning/end-turn effects run exactly once; cancelled events cannot partially commit.

**C05 — Action generation and resolution disagree.** The generator offers `TAP_ABILITY`, but the resolver only accepts `ACTIVATED_ABILITY`. It does not check real costs and consults `effects_applied_this_turn`, while execution uses `effects_active_this_turn`. A properly parsed `Cost` raises `AttributeError` because the resolver calls dictionary `.get()` on it. Sources: `ai/action_generator.py:48`; `action_resolver.py:153–192`; `card.py:13`.

Proposal: one legality/cost evaluator shared by action enumeration and execution, with typed choices and targets. Validate fully before atomic cost payment. Acceptance: every offered action is executable from the unchanged state; rejected actions leave state unchanged; taps, sacrifices, discard costs, mana restrictions, and usage limits are enforced.

**C06 — The simulation skips turn 1.** Setup returns `current_turn = 1`; `execute_full_turn()` increments before beginning the turn. Smoke logs begin at turn 2, bypassing the first-turn mana override and shortening the intended decision sequence. Existing tests manually reset turn 0 or assert an increment, so they miss the integrated error. Sources: `game_setup.py:288`; `turn_manager.py:275`; `tests/game_logic/test_turn_manager.py:44`.

Proposal: give one component ownership of turn advancement. Acceptance: setup → first full turn executes exactly turn 1, correct first-turn mana/draw/Creep, then progresses through the deadline without skipping or duplicating phases.

**C07 — Nightfall representation and timing are inconsistent.** Stitched Infinity uses `nightfall_turn: 0` to represent the guide's unlimited duration; `current_turn > 0` causes a setup loss at turn 1. For finite objectives, winning is checked before expiry, and some effects may resolve on the first expired turn before a deadline check. Sources: `win_loss_checker.py:24–41`; OBJ07 data; user guide objective table.

Proposal: represent no deadline explicitly, separate the simulation safety budget, and specify exact Nightfall timing and precedence. Acceptance: OBJ07 reaches gameplay; an expired scenario cannot gain an unauthorized extra action or effect; simultaneous-win/deadline cases match the chosen rule.

**C08 — Eleven unresolved card IDs appear 33 times in objectives.** Placeholder IDs remain in starting cards, searches, bans, featured cards, and win requirements even though corresponding cards have stable catalog IDs. They produce warnings or silently ineffective references. Sources: `data/objectives.json`; reference mapping below.

Proposal: migrate references to canonical IDs, fail on dangling references and duplicate IDs, and validate generated documentation against the catalog. Acceptance: every mechanical reference resolves before setup.

**C09 — Deck quantities and card bans are ignored.** The catalog declares 40 copies across 31 definitions, including nine cards with quantity two. Loading drops `quantity_in_deck`, and setup adds only one copy of each definition. This changes draw probabilities and contributes to the Toy Cow setup conflict. Setup also reads `card_rotation.banned`; the JSON supplies `banned_card_ids`. Even correctly named banned cards, such as `TCRIT001`, remain eligible. Sources: `data/cards.json`; `data_loaders.py:237`; `game_setup.py:20`.

Proposal: one deck-recipe schema with explicit quantities, exclusions, required cards, and setup reservations. Acceptance: every objective's final multiset is explainable and contains no banned cards; necessary guaranteed cards cannot disappear due to initialization order.

**C10 — Six First Memory setup modes and many scenario parameters are unsupported.** Only OBJ01/02 modes are recognized. OBJ03–08 log unknown setup types. Starting tokens, initial discard, setup exile, extra starting draws, searches, and mana modifiers are ignored. OBJ08 begins with five cards and zero Memory instead of its specified seven and two. OBJ01 reserves Toy Cow in play, then cannot also supply the guaranteed copy in hand. A second latent duplication path exists when an already-instanced First Memory is also named in `start_cards_in_play`. Source: `game_setup.py:91–287`.

Proposal: explicit setup operations and choices; honor the declared deck-copy rule unless deliberately revised; reserve instances transactionally. Acceptance: scenario fixtures assert all zones, tokens, First Memory identity, deck multiset, and setup choices. OBJ08's delayed First Memory assignment must be tested at its triggering exile event, not required prematurely at setup.

**C11 — Objective checks exist without gameplay tracking.** Loop counts, returned/reanimated identities, spell diversity, sacrifices, dice totals, spent Memory, exile plays, and spirit-generator sets are initialized/read but lack normal gameplay updates. OBJ02's primary-win flag is never produced. Its test manually sets that flag. Sources: `game_state.py:128`; `win_loss_checker.py`; `action_resolver.py`; `tests/game_logic/test_win_loss_checker.py:78`.

Proposal: derive progress from authoritative events or current state, distinguishing definition identity from instance identity and per-turn from per-game scopes. Acceptance: all 16 win paths have scripted real-content positive and near-miss tests without directly setting progress flags.

**C12 — Scenario special rules are stored as prose, not executed.** First Memory ongoing effects are loaded but unused. Hand-size restrictions, draw limits, reanimation penalties, discounts, exile play, Flashback, evolving memories, and several setup bonuses have no integrated rule implementation. Sources: `objective.py`; `game_setup.py`; `turn_manager.py:233`; `ai/action_generator.py`.

Proposal: turn mechanical prose into typed scenario modifiers with scope/duration; retain narrative-only requirements as clearly labeled human experience. Acceptance: each scenario rule has an executable fixture or an explicit non-simulated classification.

**C13 — Nightmare Creep can choose a penalty without paying it.** Common objective choices provide a prompt and choice type but no discard/sacrifice actions. Execution selects a branch with an empty action list. A direct probe retained both five hand cards and two Spirits. Later penalties such as `SACRIFICE_SPIRIT`, `MILL_DECK`, and dice penalties also lack handlers. Source: `effect_engine.py:296–346`; objective penalty definitions.

Proposal: implement Creep penalties with the same cost/choice primitives as player actions, define failure-to-pay behavior, and validate escalation order. Acceptance: each objective's exact escalation boundary changes the correct resources/zones once, including insufficient-resource cases.

### P1 Application and reporting contracts

**C14 — Source-tree startup depends on an undeclared import arrangement.** Entry points import `src.tuck_in_terrors_sim`, but the resolver imports `tuck_in_terrors_sim`. A plain root-process import fails with `ModuleNotFoundError`; tests compensate through `pythonpath = ['src']`. The declared `run-sim = main:main_cli` points outside packages discovered under `src`, and data/web assets have no packaging configuration. Sources: `main.py:10`; `action_resolver.py:6`; `pyproject.toml`.

Proposal: a single `tuck_in_terrors_sim` namespace, packaged CLI module and resources, a documented editable-install path, optional web/chart dependency groups, and a dependency lock. Acceptance: install into a fresh environment and run the CLI and web launcher outside the checkout. Wheel behavior is a static packaging concern here, not a claimed build test.

**C15 — Web results cannot complete their current analysis path.** `AnalysisEngine.generate_summary()` does not exist. After that is fixed, `Visualizer()` lacks required `output_dir`; both requested `generate_*` methods are absent; existing plot methods return no paths. Scorecard generation passes an objective object in place of its ID and omits difficulty. Source: `web_app/app.py:80–115`; corresponding report classes.

Proposal: a shared simulation application service returning typed results, summary, scorecard, and optional chart artifacts. Acceptance: one valid job completes from form submission through results, charts on/off, and JSON download; failures show a recoverable error. Test Flask routes and a real browser flow after dependencies are available.

**C16 — Result field drift corrupts derived statistics.** The CLI emits `final_turn`, `spirit_tokens`, and no AI identity. Scorecards/balance analysis expect `turns_taken`, `final_spirits`, `final_mana`, and `ai_profile`. A constructed four-turn win with three Spirits reports zero average turns, zero Spirits, unknown AI, and a zero cumulative win curve. Web separately serializes a different shape and drops sets/dictionaries. Sources: `data_logger.py:29`; `scorecard_generator.py:88`; `balance_analyzer.py:60`; `web_app/app.py:44`.

Proposal: one versioned `GameResult` and summary schema, strict required fields, explicit missing values, and legacy migrations. Acceptance: CLI/web/export/report all agree on the same fixture; unknown outcomes cannot silently enter win/loss totals.

**C17 — Grades and recommendations exceed their evidence.** An A–F grade rewards higher win rate irrespective of intended difficulty. Zero/one observed wins can be labeled very consistent because missing/undefined dispersion defaults to zero. “Smart AI” underperformance is treated as a hard objective even though its strategy coverage is narrow. One alternative win is taken as evidence of good design. Sources: `scorecard_generator.py:144–317`; user guide statistics and AI sections.

Proposal: replace overall grades with target-distance and uncertainty, require sufficient valid observations, show policy/rules versions, and distinguish hypothesis from design conclusion. Acceptance: empty/one-win/invalid samples show insufficient evidence; a hard scenario inside its intended target is not graded as failure.

## Important reliability and usability corrections

| ID | Priority | Finding and consequence | Solution and acceptance evidence |
|---|---|---|---|
| C18 | P2 | Global shuffle/discard RNG, independently seeded AI RNG, and process-global instance counters prevent reproducible experiments. | Per-game seed schedule, separate named RNG streams, game-local IDs, stable event ordering; a recorded game replays identically in isolation and batch order. |
| C19 | P1 | The 20-action cap silently truncates real loops or repeated invalid/no-op choices; outcomes are still counted as ordinary wins/losses. The runner's turn safety limit is recorded as a loss. | Explicit engine-error, unsupported, action-budget, turn-budget, cancelled, and valid-game outcomes; report excluded counts and reasons. Detect repeated states/no-progress separately from legitimate loops. |
| C20 | P2 | Main-phase targets are not forwarded; target selection ignores filters; several choice types/aliases have no handling. | Typed observation, legal target sets and choice responses; tests for required/optional/empty/invalid targets and paid yes/no choices. |
| C21 | P2 | Zone state has multiple mutable representations; draw/mill bypass central movement, callers pop before movement, `hand` alias becomes stale when setup replaces its list. Cards can retain state across zones without specified reset rules. | One mutation API and authoritative zone collections; invariants for conservation, unique membership, controller/owner, resource bounds, and specified counter/tap resets. |
| C22 | P2 | Trigger ordering sorts definition-prefixed instance strings, not a true entry sequence; `turns_in_play` is never advanced. | Monotonic game-local entry/event sequence and explicit elapsed-turn semantics, tested for simultaneous entries and repeated reentry. |
| C23 | P2 | Definitions are mutable and shared across games; snapshots deep-copy cumulative state/logs. Routine runs also accumulate verbose/debug text. | Immutable compiled definitions, isolated run state, selectable structured trace sinks, periodic snapshots plus events; profile only after correctness. |
| C24 | P2 | The loader writes a predictable `cards.json.tmp` beside its input, creating write-permission and concurrent-loading risks; serialization does not round-trip through the loader's field names. | Normalize in memory, validate a canonical schema, support semantic round-trip serialization; concurrent reads never write catalog files. |
| C25 | P2 | Web requests accept unvalidated AI IDs, fail on malformed shapes/numeric conversions, start unbounded daemon threads, and use collision-prone millisecond IDs. | Request schema, AI registry validation, UUID job IDs, status registration before scheduling, bounded local worker queue, cancellation, and process-safe chart work. |
| C26 | P2 | Web jobs/results disappear on restart; no retention or cancellation; files accumulate. Polling overlaps and a connection failure leaves the form disabled. | SQLite jobs/artifacts, retention controls, restart recovery, sequential polling with backoff, recover/resume controls; test disconnect and restart. |
| C27 | P2 | `--verbose` is parsed but unused; deep-dive log filtering expects `[Tn:` while emitted logs start `[LEVEL][Tn]`; snapshots are per turn rather than per action. | Shared structured event trace and action replay; verify known actions and final outcome appear once in deep-dive/export. Separate diagnostic games from experiment samples by default. |
| C28 | P2 | Default scorecard/balance output may fail if the results directory does not exist; names overwrite prior runs; exceptions print without a failing process exit. Invalid CLI counts/profiles/objectives are not rejected early. | Validate arguments once, create unique run directories, atomically write artifacts, return useful exit codes; test fresh directory, invalid args, and write failure. |
| C29 | P2 | Web progress lacks announced status/progress semantics; alerts require interruption; motion has no reduced-motion handling; results use ASCII boxes; CDN styling requires network. | Native progress/live status, persistent inline errors with focus recovery, semantic tables/text alternatives, reduced motion, local CSS, keyboard and voice-friendly controls. Source assessment only; device/AT acceptance remains necessary. |
| C30 | P2 | README commands contain Markdown URLs inside shell blocks and refer to a missing root requirements file; web guide declares a server currently running; roadmap marks all phases complete and web as future. | Replace with one verified quick start and a live capability matrix; archive completion narratives as historical; link to this review until remediation has evidence. |
| C31 | P2 | PowerShell “Setup” script force-writes old stubs into an existing project path. | Archive or rename as a historical scaffold and refuse existing targets; test only in a disposable folder. It is not an installer. |
| C32 | P2 | Unit fixtures often replace real effects/costs or manually set progress; no simulation/report/web integration test directories or checked-in CI workflow were found. | Add regression fixtures tied to findings, content conformance tests, result-contract tests, reproducible replay, and packaged-entry smoke checks. Run focused gates per change. |
| C33 | P3 | Placeholder modules, unused imports, extensive patch-history comments, inconsistent enum aliases, and permissive dictionary payloads obscure actual support. | Remove dead scaffolding once consumers are checked; consolidate enums and registries; add formatting/type checking with a bounded migration. Cleanups follow rule repairs. |

## Objective coverage and content decisions

“Reachable” below means the checker has an update path or direct state predicate. It does not mean the current implementation faithfully models that objective or that a calibrated winning strategy exists.

| Objective | Current primary and alternative paths | Required work |
|---|---|---|
| 01 The First Night | Toy/Spirit and effect-mana counters have update paths; baseline rules are still wrong. | Resolve 3/3 parameters versus 4/4 description; First Memory versus guaranteed Toy Cow; turn/mana/deadline; real mana abilities and Creep. |
| 02 The Whisper Before Wake | Primary event flag has no producer; total-Spirit alternative has a producer. | Canonical Fluffstorm ID, five prior casts and six actual Spirits event, hand limit 4, conditional search, correct bans and costs. |
| 03 Choir of Forgotten Things | Spirit-control predicate is reachable; alternative set is never populated. | First Memory setup, initial Spirit, Beloved Friend, generator classification/FM double-count, sacrifice restrictions and penalties. |
| 04 The Loop That Loved Too Much | Both paths depend on trackers without producers. | Define a loop precisely, implement return/replay events, Memory creation, FM discard setup, one-draw restriction, bans and Creep. |
| 05 Threadbare Moon | Both reanimation paths depend on missing tracking and effects. | FM/discard setup, three additional discarded Toys, Memory token, real reanimation, hand cost escalation, shrinking hand size, prevention. |
| 06 The Creaking Choirbox | Both spell-diversity sets lack producers. | Define “non-Toy spell” to include/exclude Rituals explicitly; implement mana progression, discounts, searches, discard play and bans. |
| 07 Stitched Infinity | Direct empty-deck predicate exists, but normal setup immediately loses; sacrifice alternative never increments. | Explicit unlimited Nightfall, draw every third turn, setup exile/search, mill escalation, low-deck Memory, sacrifice/FM weighting. |
| 08 Wild Night | Dice and exile-play trackers have no producers. | Stable card references, seven-card hand/two Memory, dice events, delayed FM assignment, exile visibility/play, doubling, end-turn exile and penalties. |

The content has a coherent thematic core: First Memory identity, recursion, sacrifice, and the tradeoff between creating Spirits and retaining them. The eight scenarios explore materially different design questions. Preserve that variety while making the mechanics auditable.

Resolve these design ambiguities in a short decision ledger rather than guessing during repairs:

1. Official base mana progression and phase order; first-turn draw; one free Toy per turn.
2. End-of-turn Nightfall versus start of the next turn; simultaneous win precedence; explicit unlimited scenarios.
3. Confirm the declared 40-card deck and nine duplicate pairs; whether a guaranteed card can also be the First Memory; setup selection and order.
4. What counts as a spell, a play, reanimation, a loop, a sacrifice, and a distinct card.
5. Whether returning/replaying resets counters and once-per-turn usage; how old a reanimated Toy is.
6. Whether resources are required costs or optional effects; failure to pay; replacement order and cancellation.
7. Storm text says “before this turn” while the counter resets each turn; choose exact intended timing.
8. Draw-from-empty behavior, real infinite combinations, extra turns, and Creep progression under extra turns.
9. Flashback/evolution unlocks: independent scenario configuration or persistent campaign state; exact costs and limits.
10. OBJ01 3/3 versus 4/4; OBJ06 mana text “start with 3, then 5” versus the generic progression.
11. Nightlight Glimmer and Last Thread currently have near-identical mechanical text. Decide whether this is intentional redundancy in a singleton deck or a content duplication.
12. Narrative instructions such as naming seven Spirits belong in human playtest prompts. Mechanical simulation should not imply they were evaluated.

The placeholder migration has an evident name-based proposal, subject to the chosen content canon:

| Placeholder suffix | Proposed real ID |
|---|---|
| FLUFFSTORM | TCSPL003 |
| LAST_THREAD | TCSPL007 |
| BELOVED_FRIEND | TCTOY010 |
| DREAMCATCHER | TCRIT006 |
| DIRGE_BEAR | TCTOY005 |
| WHISPERING_DOLL | TCTOY011 |
| PLUSHCALLER | TCTOY003 |
| MEMORYS_LAST_ECHO | TCSPL005 |
| LAUGHTER_AMBER | TCSPL009 |
| NIGHTLIGHT_GLIMMER | TCSPL006 |
| MEMORY_LOOP | TCRIT004 |

## AI capability and interpretation

RandomAI chooses uniformly among non-pass actions when any exist. It is not uniformly random over all legal moves and never voluntarily passes while another action is offered. A Toy can have both paid and free variants in the list, affecting sampling weights. End-turn discards use global randomness instead of the policy interface.

GreedyAI prioritizes playing Toys only for OBJ01's particular primary-condition type; otherwise it falls back to RandomAI. It does not distinguish an already-played Toy definition from a new one or consistently prefer its free play.

ScoringAI gives bonuses for Toys and directly declared Spirit-creation actions under OBJ01's condition type, and otherwise falls back to RandomAI when scores are at most one. It does not model the alternative mana win, compare successor states, or understand the other seven objectives. It inherits most random choices and prefers sacrificing a Spirit at Creep when one exists, regardless of whether retaining Spirits is the actual objective. The three profiles are useful implementation baselines; none is currently evidence of an expert or representative human player. Source: `ai/ai_profiles/`.

Improve these in order: legal and executable action sets; intentional sampling and pass behavior; per-objective primary/alternative features; costs, opportunity costs and duplicate-card identity; scenario-aware choice/target/discard policies; then bounded lookahead. Keep policy identity and parameters in every result so a stronger policy cannot silently redefine the meaning of historical difficulty.

## Professional workbench proposals

The distinguishing capability should be an explanation chain from rule change to observed behavior to design decision. A polished percentage dashboard alone cannot supply it.

| Opportunity | Proposed solution | Evidence of usefulness |
|---|---|---|
| E01 Rules authority | Versioned rulebook, glossary, decisions, and machine-readable ruleset; every mechanical paragraph links to a rule/test. | A disputed result can be traced to the exact rule version. |
| E02 Card and objective editor | Forms for supported primitives, validation on edit, human-readable preview, immutable draft variants and diff. | Change a cost without editing JSON, see all affected rules/experiments, undo safely. |
| E03 Content support inspector | Per-card trigger/action/condition/cost coverage with unsupported reasons and test links. | Impossible experiments are blocked before consuming time. |
| E04 Scenario and deck builder | Explicit quantities, bans, guaranteed starts, custom opening hands, resource/turn settings. | Reproduce a tabletop situation and test a card in isolation. |
| E05 Human sandbox | Manual legal choices using the same engine, undo/replay checkpoints, rule explanations. | Inspect whether one decision or one rule caused a loss. |
| E06 Deterministic replay | Seed plus immutable rules/content/policy versions, recorded choices and events, state checksums. | Open any result and reproduce its complete sequence. |
| E07 Decision inspector | List legal alternatives, costs, AI scores, chosen targets and changes in objective progress. | Explain why Scoring AI wasted a turn or missed a winning line. |
| E08 Experiment manifests | Saved objective/deck/policy/variant matrix, seed schedule, stopping budget and requested metrics. | Repeat or resume an experiment with one click or short command. |
| E09 Baseline versus variant | Paired seed schedules, separate environment/policy randomness, reported differences and uncertainty. | Measure changing Nightfall or a card cost against a named baseline. |
| E10 Parameter sweeps | Bounded grids for costs, thresholds, starting resources, and Creep timing; preserve every tested variant. | Identify sensitivity and tradeoffs without manual command loops. |
| E11 Uncertainty-aware statistics | Binomial intervals for win rate, sample counts, turn quantiles, paired difference intervals, explicit invalid/censored counts. | Small samples and no-win samples cannot masquerade as precise conclusions. |
| E12 Controlled stopping | Fixed sample budgets first; later, a documented sequential method if adaptive stopping is wanted. | Report precision honestly without repeatedly peeking at ordinary intervals. |
| E13 Policy portfolio | Random legal baseline, novice heuristics, objective-specific policies, alternate-win specialists, bounded search. | Distinguish policy weakness from scenario difficulty; compare consistent budgets. |
| E14 Information boundaries | Give agents only the player's visible state; label omniscient test agents explicitly. | Search agents cannot exploit hidden deck order or face-down exile. |
| E15 Tactical solver | Exact search on small scripted states, then bounded lookahead on the verified engine. | Prove known winning lines and detect impossible goals independently of a weak policy. |
| E16 Card contribution study | Track drawn/available/played/activated card exposure and timing; run removal/replacement interventions. | Separate correlation with winning from causal contribution. |
| E17 Combo and exploit search | Detect repeated states, positive resource cycles, dominant action patterns, and cost bypasses. | Export a minimal reproducible action sequence for every flagged exploit. |
| E18 Pacing and agency metrics | Dead turns, available choices, resource starvation/overflow, objective distance, comeback paths and action counts. | Explain why similar win rates can produce different play experiences. |
| E19 Robustness analysis | Compare novice mistakes, imperfect target choices, alternative policies and unlucky opening hands. | Find brittle designs and first-play frustration without declaring AI equivalent to humans. |
| E20 Human playtest capture | Short session forms tied to rules version, setup, decisions, confusion, tension, duration and outcome. | Check model predictions against actual play; preserve qualitative feedback. |
| E21 Printable prototypes | Generate cards, objective sheets, rule summaries and change sheets from the same canonical content. | Tabletop testers use the exact version simulated; symbols also have readable labels. |
| E22 Persistent project history | SQLite experiments plus immutable JSON/CSV artifacts, named baselines, notes, tags, and comparison history. | Returning Ryan can see last question, result, conclusion and next action immediately. |
| E23 Accessible operation | Saved presets, aliases such as quick/check/replay, voice-friendly names, large controls, keyboard navigation, low-motion views. | Routine runs and resumption require no repeated long commands or raw JSON editing. |
| E24 Recoverable execution | Pause/cancel/resume batches, finished-game checkpoints, bounded process workers, clear disk/CPU budgets. | An interrupted session retains completed work and resumes predictably. |
| E25 Decision reports | Export a compact HTML/text report with hypothesis, configuration, validity, uncertainty, trace examples and unresolved questions. | The report supports a design decision and remains understandable weeks later. |
| E26 Benchmarking | After correctness, measure games/sec and peak memory by scenario/policy/trace mode on named hardware. | Performance claims have reproducible configurations; optimization preserves seeded results. |
| E27 Experiment hygiene | Separate exploratory tuning from held-out evaluation seeds; record all tried variants and multiple-comparison limits. | Repeated tuning does not produce an overstated “best” design. |
| E28 Automated regression review | A small deterministic correctness gate plus an owner-run larger policy/seed matrix with tolerances and trace links. | A change shows which behaviors and distributions moved, not merely a total pass count. |

## Target architecture and delivery order

Keep a modular Python application and local web interface. A distributed system would add effort before it solves the actual problems.

- **Content layer:** strict versioned definitions, schema migration, rule registry, reference validation, immutable compiled content.
- **Engine layer:** one authoritative state, typed commands, shared legality, atomic costs, choice protocol, event queue, scenario modifiers, invariant checks, explicit terminal outcomes.
- **Policy layer:** visible-state observations, seeded decision streams, registry and policy configuration, explainable scoring.
- **Experiment layer:** manifest, deterministic per-game seed assignment, job lifecycle, checkpointing, optional bounded process parallelism.
- **Analysis layer:** one result schema, validity filtering with explicit counts, descriptive metrics, uncertainty, comparisons and reports.
- **Interface layer:** thin CLI and Flask adapters calling the same application service; persistent experiment store and artifact management.

Start with a trustworthy vertical slice, while honestly labeling the remaining unsupported catalog. Completing all 31 complex cards at once would obscure regressions.

| Stage | Bounded deliverable | Exit criteria |
|---|---|---|
| 1 Restore truth and contracts | Rules decision ledger, support matrix, strict catalog loading, canonical imports/results, corrected documentation status. | No ignored mechanical fields or dangling IDs; one fresh-install entry path and one coherent synthetic result through all reports. |
| 2 Verify the core loop | Real-content fixtures for setup, turn 1, Nightfall, cost payment, tap actions, movement and Creep; seeded runner and explicit invalid outcomes. | Known legal scenarios match hand-worked expectations; illegal actions are atomic; replay is stable. |
| 3 Complete rules and scenarios | Trigger/replacement/choice system, then each card family and each objective's setup, modifiers and both win paths. | All 31 cards and all 16 win paths have behavioral evidence; no unsupported diagnostics in accepted ruleset runs. |
| 4 Make experiments dependable | Persisted manifests/results, paired comparisons, intervals, policy capability labels, replay from every result. | Baseline and variant reports can be regenerated; diagnostics and uncertainty remain visible. |
| 5 Make the workbench accessible | Functional web pipeline, saved presets, recovery, comparison/replay views, editor and local assets. | Complete configure → run → inspect → change → compare → resume flow, including keyboard and user-assisted voice/AT checks. |
| 6 Add design insight | Human playtest capture, contribution experiments, tactical solver, exploit search, print/export and measured performance. | At least one real game-design question is answered with simulation evidence and corroborating human playtest feedback. |

No time estimate is asserted before the rule ambiguities and supported slice are chosen. The highest-value first implementation is stages 1–2, not MCTS, reinforcement learning, cloud hosting, or additional chart types.

## Validation strategy

Use focused verification for each repair. Preserve existing tests where they reflect intended rules, but replace fixtures that hide the production schema. Do not “fix” failures by merely setting counters to the value the win checker expects.

1. **Catalog conformance:** all IDs unique; references resolve; nested effects parse; costs/conditions retained; every required handler registered; round-trip is semantic identity.
2. **Rule examples:** authored initial state, legal action sequence, expected state/events. Include positive, negative, boundary, and replacement/cancellation cases.
3. **Objective witnesses:** real action sequences achieving each primary and alternative win plus near misses; setup checked independently.
4. **Invariants:** every instance occupies one zone; card quantities conserved except explicit creation; no negative resources; no unpaid cost; no mutation after terminal state; bounded effect queues.
5. **Determinism:** one seed/config/decision sequence produces the same events and checksum in isolation, restarted batches, and worker-count changes.
6. **Application contracts:** fresh install, CLI exit codes, Flask requests, job failure/recovery, charts, export, missing data and disk failures.
7. **Statistical fixtures:** known synthetic outcomes yield exact descriptive results; intervals and comparison calculations have transparent assumptions; invalid games stay visibly accounted for.
8. **Human acceptance:** compare printed rules and scripted tabletop examples; test keyboard/voice/assistive workflows; capture confusing game states and actual pacing.

The targeted check used for this review was:

```bash
python3 -m pytest -q tests/game_logic/test_turn_manager.py tests/game_logic/test_action_resolver.py tests/game_logic/test_nightmare_creep.py --disable-warnings --tb=short
```

It passed 16 tests in 0.06 seconds. The current machine lacked Flask/Matplotlib, so no full application acceptance is implied. A full suite or large simulation matrix can be run locally by the owner after the relevant repairs; it is not needed merely to repeat the already-established defects.

`results/run_01.json` contains 1,000 historical records: 74 primary wins and 926 Nightfall losses. It lacks seed, AI identity, engine/content hashes and an experiment manifest. Preserve it as a legacy example, not a calibration baseline or evidence for the guide's advertised policy win rates.

## Detailed card capability audit

The following inventory is derived from all production card definitions. Missing executor names are recursive static matches against the current effect engine, including nested actions. A blank missing-action list does not establish a working card: trigger, parameter, cost and condition defects still apply. No card is certified complete by this table.

| Card | Current implementation gap |
|---|---|
| TCTOY001 — Toy Cow With Bell That Never Rings | Only play-time Spirit creation is directly wired; leave/reanimation/Creep hooks and Browse are missing. |
| TCSPL001 — Echoes of Bedtime Stories Never Finished | Draw 3 becomes draw 1; First Memory condition is dropped; Browse is absent. |
| TCRIT001 — Recurring Cuddles That Leave Bruises | Sacrifice cost and once-per-turn restriction are lost; return-self executes but reanimation does not. |
| TCTOY002 — Ghost Doll With Hollow Eyes | Leave-play and pre-move replacement events are not dispatched; conjunctive conditions are lost. |
| TCSPL003 — Fluffstorm of Forgotten Names | Base Spirit and Storm primitives exist; primary objective flag and empowered Spirit capability do not. |
| TCTOY003 — Plushcaller of Lost Things | Core reanimation, exile replacement, and delayed First Memory bonus are missing. |
| TCTOY004 — Feeding Chair With Too Many Teeth | Tap action is offered but rejected; sacrifice cost, threshold trigger and sacrifice executor are missing. |
| TCTOY005 — Dirge Bear Who Hums At Midnight | Both reactive triggers are unwired; First Memory doubling parameter is not enforced. |
| TCTOY006 — Echo Bear Who Remembers Your Name | First Memory return target uses an incompatible key; condition is dropped; leave prevention is not functional. |
| TCTOY007 — Quilt-Scrap Tower That Sways When You Sleep | Tap action is rejected; restricted mana is represented as unrestricted integer mana. |
| TCTOY008 — Brush Scout From Under The Bed | Search, ordering, First Memory recovery and immediate-play choices are not executed. |
| TCTOY009 — Stitched Keeper of Discarded Dreams | Discard-play trigger is unwired; tap action rejected; sacrifice cost and symbolic FM target missing. |
| TCTOY010 — Beloved Friend Who Died For You | Protection target, replacement decision and sacrifice resolution are absent. |
| TCTOY011 — The Whispering Doll | Combined play/begin-turn trigger is unwired; dice, reroll and extra-turn mechanics absent. |
| TCTOY012 — The Midnight Animator | Combined trigger, dice adjustments, granted temporary abilities and sacrifice outcomes absent. |
| TCTOY013 — Shadow Puppet From The Night Lamp | Skip/cancel Creep and Spirit-to-Memory replacement absent; sacrifice cost dropped. |
| TCRIT002 — Survival of the Cuddliest (Softest Die) | Discard cost dropped; deck search absent; nested conditional action uses incompatible shape. |
| TCRIT003 — Midnight Offering of Thread and Buttons | Sacrifice cost dropped; mana bonuses, age test, Memory bonus and extra Creep absent. |
| TCRIT004 — Memory Loop of Scratched Records | First Memory target key mismatch; every-other-turn trigger and return/Creep advancement absent. |
| TCRIT005 — Cradle Song That Never Resolves | Mana and tap costs dropped; repeated free Spirit creation confirmed; FM conditional shape/Browse missing. |
| TCRIT006 — Dreamcatcher With Nightmares Trapped Inside | End-turn exile trigger unwired; free exile play and sacrifice absent; once-per-turn limit dropped. |
| TCRIT007 — Theater of Forgotten Birthday Parties | Beginning-turn and sacrifice triggers unwired; payment choice and move replacement absent. |
| TCSPL002 — Stuffing Burst From Ripped Seams | Sacrifice requirement dropped; draw/token amount mismatch; conditional FM bonus shape and Creep delay missing. |
| TCSPL004 — Whisper of the Wisp That Used To Be You | Core return choice and optional play-from-discard sequence absent. |
| TCSPL005 — Memory's Last Echo | Reveal/select/free-play/bottom-order sequence absent. |
| TCSPL006 — Nightlight Glimmer In Empty Rooms | Draw uses the shared primitive; temporary sacrifice-trigger effect and FM replacement absent. |
| TCSPL007 — Last Thread Clinging To Your Finger | Same principal gaps as Nightlight Glimmer; review intended mechanical duplication. |
| TCSPL008 — Arms That No Longer Hold | Modal choice, age-based sacrifice draw and exile-to-Memory absent; age tracking incomplete. |
| TCSPL009 — Laughter Preserved In Amber | Memory conversion absent; nested FM-return conditional and symbolic target incompatible. |
| TCSPL010 — Last Goodbye Squeezing Tight | Toy transformation, FM return/bonus and next-Creep protection absent. |
| TCSPL011 — The Moment Before Falling Asleep | Modal choice, exile cost, symbolic FM movement and next-Creep replacement absent. |

### Missing action executor inventory

These are implementation requirements from the current catalog, not a request to preserve every bespoke action name. Many can be replaced by tested compositions of generic primitives.

| Missing card action | Referencing cards |
|---|---|
| `ADD_MANA_WITH_BONUSES_AND_PENALTIES` | TCRIT003 |
| `ADVANCE_NIGHTMARE_CREEP_TRACK` | TCRIT004 |
| `APPLY_TEMPORARY_EFFECT_PLAYER` | TCSPL006, TCSPL007 |
| `BROWSE_DECK` | TCTOY001, TCSPL001, TCRIT005 |
| `CANCEL_IMPENDING_MOVE` | TCTOY002 |
| `CANCEL_NIGHTMARE_CREEP_EFFECT` | TCTOY013 |
| `CHOOSE_AND_REANIMATE_TOY_WITH_FM_BONUS` | TCRIT001 |
| `CHOOSE_OTHER_TOY_TO_PROTECT` | TCTOY010 |
| `CONVERT_MEMORY_TOKENS_TO_SPIRITS_AND_DRAW` | TCSPL009 |
| `CREATE_SPIRIT_UNLESS_FM_THEN_MEMORY_TOKEN` | TCSPL006, TCSPL007 |
| `DELAY_NIGHTMARE_CREEP_TURNS` | TCSPL002 |
| `EMPOWER_RECENTLY_CREATED_SPIRITS` | TCSPL003 |
| `EXILE_CARD_FROM_HAND_PLAYER_CHOICE` | TCSPL011 |
| `EXILE_OLD_TOY_FOR_MEMORY_BY_TURNS` | TCSPL008 |
| `GRANT_TAP_ABILITY_TO_TOYS` | TCTOY012 |
| `LOOK_AT_TOP_X_PLAY_TOY_NO_COST` | TCSPL005 |
| `MODIFY_NEXT_NIGHTMARE_CREEP_EFFECT` | TCSPL011 |
| `PLAYER_CHOICE_MODAL` | TCSPL008, TCSPL011 |
| `PLAYER_CHOICE_RETURN_CARD_FROM_DISCARD_TO_HAND` | TCSPL004 |
| `PLAYER_CHOICE_SACRIFICE_TOY` | TCRIT006 |
| `PLAYER_CHOICE_TRANSFORM_TOY` | TCSPL010 |
| `PLAY_RANDOM_EXILED_CARD_NO_COST` | TCRIT006 |
| `PROTECT_FROM_SACRIFICE_SPIRITS_NEXT_NC` | TCSPL010 |
| `REANIMATE_TOY_FROM_DISCARD` | TCTOY003 |
| `REPLACEMENT_EFFECT_SPIRIT_TO_MEMORY` | TCTOY013 |
| `RETURN_DIFFERENT_TOY_FROM_DISCARD_TO_HAND` | TCRIT004 |
| `RETURN_SACRIFICED_CARD_TO_TOP_DECK` | TCRIT007 |
| `ROLL_DICE_SELECT_EFFECT` | TCTOY011, TCTOY012 |
| `SACRIFICE_CARD_IN_PLAY` | TCTOY004 |
| `SACRIFICE_RANDOM_TOY_AND_CREATE_MEMORY_TOKENS` | TCTOY012 |
| `SACRIFICE_THIS_CARD_TO_SAVE_OTHER` | TCTOY010 |
| `SACRIFICE_TOY_FOR_DRAW_BY_TURNS` | TCSPL008 |
| `SEARCH_DECK_FOR_CARD_TYPE_TO_HAND` | TCRIT002 |
| `SEARCH_DECK_FOR_TOY_INTERACTION` | TCTOY008 |
| `SKIP_NIGHTMARE_CREEP_EFFECT` | TCTOY013 |
| `TAKE_EXTRA_TURN` | TCTOY011 |
| `TRIGGER_NIGHTMARE_CREEP_ADDITIONAL` | TCRIT003 |
| `VIEW_EXILED_CARDS_PLAYER_CHOICE` | TCRIT006 |

Objective penalties additionally require `SACRIFICE_SPIRIT`, `DISCARD_CARDS_RANDOM_FROM_HAND`, `INCREASE_HAND_CARD_COSTS`, `MILL_DECK`, and `ROLL_DICE_FOR_PENALTY`, or validated migrations to equivalent supported primitives.

## Source navigation

- [Card definitions](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/data/cards.json:1)
- [Objective definitions](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/data/objectives.json:1)
- [Catalog loader](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_elements/data_loaders.py:131)
- [Cost and card models](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_elements/card.py:13)
- [Game setup](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/game_setup.py:1)
- [State mutation](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/game_state.py:239)
- [Turn loop](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/turn_manager.py:268)
- [Action legality](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/ai/action_generator.py:12)
- [Action resolution](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/action_resolver.py:1)
- [Effects and choices](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/effect_engine.py:166)
- [Nightmare Creep](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/nightmare_creep.py:81)
- [Win conditions](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/game_logic/win_loss_checker.py:14)
- [Simulation runner](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/simulation/simulation_runner.py:44)
- [CLI result schema](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/simulation/data_logger.py:29)
- [Balance analysis](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/simulation/balance_analyzer.py:32)
- [Scorecards](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/src/tuck_in_terrors_sim/simulation/scorecard_generator.py:65)
- [Web pipeline](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/web_app/app.py:30)
- [Web polling](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/web_app/static/js/main.js:70)
- [Package metadata](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/pyproject.toml:1)
- [Previous review](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/review.md:1)
- [Roadmap claims](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/ROADMAP.md:1)
- [User guide](/Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/USER_GUIDE.md:200)
