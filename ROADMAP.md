# Roadmap — from executable model to exceptional design tool

Updated 2026-12-24. The current workbench is delivered locally; this roadmap is not a claim of finished game balance. See [implementation evidence](docs/IMPLEMENTATION_STATUS.md) and the [full review and opportunity inventory](docs/PROJECT_REVIEW_2026-10-07.md).

## Delivered foundation

- One engine shared by browser and CLI, 40-copy deck construction, eight scenario setups, legal actions/costs, zone events, registered card effects, deterministic policies and traces.
- Versioned rules decisions, resolved objective references, explicit diagnostics, checked replay, frozen content snapshots.
- Persistent/resumable experiments, numerical variants, paired seed comparisons, uncertainty, JSON export and browser reports.
- Offline card library, accessible native controls, notebook notes, short launch command, targeted regressions.

## Remaining work from the implementation handoff

Unchecked items below remain **planned and open**. The delivered foundation above does not imply completion of these follow-ups. Check an item only after its acceptance evidence is recorded in [implementation status](docs/IMPLEMENTATION_STATUS.md).

The next priorities, in order, are:

1. **Independent rule examples:** establish expected tabletop sequences for all 31 cards and all 16 win paths, including Memory and zone interactions (section 1).
2. **A stronger planning player:** evaluate a public-information planning policy against the existing baselines on held-out seeds (section 1).
3. **Broader experiments:** add objective × policy matrices, parameter sweeps, card-exposure analysis, and independent confirmation runs (section 2).
4. **Human play:** guided play and version-linked local records are implemented; verify the browser and Ryan's workflow, then evaluate clarity, tension and enjoyment (section 3).

Authoring, maintainability, recovery, packaging, and acceptance work in sections 4–6 support those priorities. Keep a numerical variant experimental until its evidence supports adoption; the saved 20-game Cow comparison is a workflow example, not an approved balance change.

## 1. Establish tabletop truth and reliable strategy

**Outcome:** a number in the workbench can be traced to an agreed rule and a plausible player decision.

- [x] Write representative behavior and literal paid-cost examples for all 31 designs, plus sixteen scoped victory examples with initial positions/transitions/outcomes. See [the conformance matrix](docs/CARD_AND_ROUTE_EXAMPLES.md).
- [x] Supply complete ordinary-opening guided-choice examples for all sixteen routes, with exact restore and recovery evidence. The [ordinary-opening study](docs/ORDINARY_OPENINGS_2026-10-18.md) adds twelve examples; controlled and legacy cases remain separate. Reachability is not a route-frequency or human-experience claim.
- [ ] Extend those examples to remaining nested/empty-target/replacement-order branches. The full golden-sequence requirement remains open. See [the current matrix](docs/CARD_AND_ROUTE_EXAMPLES.md).
- [ ] Resolve the explicit open interpretations in `docs/RULES.md`: Memory Anchor, evolution, exiled-FM doubling, generator eligibility, “remains,” and hand-limit counting. Acceptance: printed rules and executable examples agree.
- [ ] Add a limited-depth planning policy using a public-information state view. Keep random/greedy/scoring baselines and measure decision cost. Acceptance: wins improve on held-out seeds without accessing hidden cards.
- [ ] Add principled no-progress/cycle diagnosis that reports the repeated state and available actions. Keep computation budget outcomes separate from losses. Acceptance: known infinite loops produce a useful witness.
- [x] Investigate Infinity's four paired budget cases and supply a printed ending/recovery prototype. [The Infinity review](docs/INFINITY_ENDING_2026-10-18.md) records why passing stalled, rejected automatic recipes, the corrected opening and 300 valid candidate endings. Human fairness and exhaustive no-progress analysis remain open.
- [x] Give Nightlight and Last Thread distinct mechanical roles with paid examples, optional-choice recovery and a frozen comparison. See [the role study](docs/LAST_THREAD_ROLE_2026-10-18.md). Human preference and overall replayability remain open.

## 2. Make experimentation effortless

**Outcome:** Ryan can change a design, resume later, and understand the evidence with minimal typing.

- [ ] Named reusable experiment presets and a one-action objective × policy matrix.
- [ ] Parameter sweeps with candidate manifests, seed blocks, progress and stop/resume.
- [ ] CSV exports, effect activation/resource timelines, card draw/play/sacrifice/exile frequencies, and dead-card reports. Report exposure denominators; do not confuse correlation with a card's causal value.
- [ ] Card removal/replacement experiments and interactions after the single-change workflow is dependable.
- [ ] Holdout seed sets, practical-effect thresholds, multiple-comparison cautions, and bootstrap intervals for non-binomial metrics.
- [x] Frozen two-arm study runner with structured questions/gates, consumed-seed reservations/history, focused rule checks, three simple strategy probes, per-seed route transitions and saved reports. Archived/current runtime execution and interrupted-cell recovery are verified; broader probe coverage and statistical planning remain open. See [the protocol](docs/PLAYTEST_SYSTEM.md).
- [ ] Acceptance: reproduce a saved study from its manifest, explain every exclusion, compare against an independent seed block, and return to an unfinished question without re-entering its configuration.

## 3. Bring humans into the same rules loop

**Outcome:** simulated findings become understandable tabletop decisions.

- [x] Guided manual play through `legal_actions`/`apply`, with automated primary, alternative and loss witnesses, plus resumable choices inside effects. See [guided-play evidence](docs/GUIDED_PLAY.md).
- [ ] Independent scenario fixtures for all 16 routes and actual human acceptance of the Play page.
- [x] Named legal-action buttons, visible costs and counters, transcript undo, optional observations, and exact-build export/restore.
- [ ] Actual browser/keyboard/voice acceptance, direct board interactions, and more explanatory legality feedback. Native controls are not device acceptance.
- [x] Alternate-action branches at saved guided-play decisions, with preserved originals and exported provenance; moment observations retain their transcript through undo.
- [ ] Rich replay bookmarks, complete “why this action?” rationale and an automatic reproducible bug bundle.
- [x] Local observation fields linked to engine, human-adapter and catalog hashes; no human feedback fabricated.
- [ ] Collect actual human playtest observations: confusion, tension, downtime, dominant decisions, accessibility friction, and subjective enjoyment.
- [ ] Acceptance: replay a real playtest with explicit choices and locate its first divergence from the model.

## 4. Improve authoring and maintainability

**Outcome:** editing a card or rule cannot silently corrupt an experiment.

- [ ] Full schemas and parameter validation for every effect, condition, cost and scenario; validate all recursive triggers and optional branches.
- [ ] Separate rule primitives, event handling, scenario modifiers and policies from the current compact engine. Preserve deterministic golden traces while extracting modules.
- [ ] Draft card/rule editor with validation and textual diff before adoption; immutable release catalogs and schema migrations.
- [ ] Print-and-play cards and scenario sheets generated from the same validated content; distinct rules, flavor and implementation notes.
- [ ] Archive the remaining obsolete engine/reporting/tests after migration evidence is sufficient (unreferenced `simulation/analysis_engine.py`, `data_logger.py`, and `visualizer.py` plus dead imports/helpers have been pruned while preserving 1.13.0 `engine.py` bytes). Update or remove historical CI that invokes them.
- [ ] Acceptance: a new card either validates with complete executable support and examples or gives a precise author-facing error; it cannot silently no-op.

## 5. Finish the personal professional workbench

**Outcome:** daily use is reliable and comfortable, not merely technically possible.

- [ ] Test with Ryan's actual voice/keyboard workflow, large text, zoom, screen reader, narrow display, reduced motion and fatigue conditions.
- [ ] One-click full preset restoration, stable focus during progress, collapsible detail, persistent search, and failure recovery that retains input.
- [ ] Verify source launch and installed wheel on supported Python/OS combinations; add focused CI, package smoke checks and deterministic artifacts.
- [ ] Database schema migrations, portable import/restore, backup UX, and historical engine replay strategy.
- [ ] Performance profiling before batching or workers; no need for accounts, billing, cloud orchestration or commercial features.
- [ ] Acceptance: a clean machine can launch, run, stop, resume, export, restore and replay a documented experiment with no hidden setup.

## 6. Close the remaining verification gaps

These are explicit acceptance tasks, separate from implementing the features. Run targeted checks while developing. Ryan runs full suites, large experiment campaigns, and other long commands locally; provide a ready-to-copy command and record his returned evidence rather than launching those workloads automatically.

- [ ] **Installed-package acceptance:** build a wheel, install it into a clean environment, and launch from outside the checkout. Verify `run-sim validate`, a short experiment, browser assets/catalog loading, export, and replay. Record Python version, platform, wheel identity, and outcomes. Source-launch success does not close this item.
- [ ] **Platform acceptance:** define the supported Python/OS matrix and verify the documented launch, stop, resume, and recovery workflows on macOS and Windows across the declared supported Python versions. Record unsupported combinations explicitly.
- [ ] **Content conformance:** independently check all 16 objective paths, every card's effects and costs, nested optional branches, simultaneous triggers, replacement/prevention ordering, and representative multi-card interactions. Tie each case to a written expectation; handler presence and deterministic replay alone are insufficient.
- [x] **Current-suite integration gate:** complete current workbench suite run (`tests_workbench/`): 485 passed in ~22s under Python 3.14. Inventory the historical suite separately; migrate relevant expectations before retiring obsolete tests.
- [ ] **Substantial balance campaign:** once the rules and player policies are credible, prepare an owner-run study across all eight scenarios and multiple policies, with independent seed blocks, recorded exclusions, practical-effect thresholds, and held-out confirmation. Do not adopt a change solely from the existing 20-game example.
- [ ] **Accessibility acceptance:** exercise Ryan's actual voice/keyboard workflow, screen reader, large text/zoom, narrow display, reduced motion, and fatigue/resumption needs. Record observed friction and verify fixes with that workflow; markup checks alone do not close this item.
- [ ] **Print acceptance:** inspect printed/PDF experiment reports for complete tables, readable charts, pagination, and provenance. Apply the same review to print-and-play cards and scenario sheets when those are implemented.
- [ ] **Stress and recovery acceptance:** test bounded-queue behavior, rapid pause/resume, interrupted writes, restart recovery, and large histories within the supported one-process-per-database model. Measure throughput, memory, and UI responsiveness before making performance claims or adding parallel workers.
- [ ] **Human rules and game acceptance:** review the open interpretations in the rules ledger through tabletop examples, record adopted decisions, and synchronize printed rules, engine behavior, and fixtures. Capture enjoyment, clarity, tension, randomness agency, repetitive play, and accessibility observations independently of simulated win rate.

## Game-design decisions to evaluate, not predeclare

Keep the eerie toy/Memory identity. Test whether each scenario introduces one understandable new pressure; whether Memory creates interesting decisions; whether loop and Storm goals permit recoverable mistakes; whether randomness adds tension with agency; and whether winning strategies require repetitive busywork. Use policy comparisons and traces to find candidates, then use human play to decide whether they are better. A target win-rate band alone cannot establish an exceptional game.
