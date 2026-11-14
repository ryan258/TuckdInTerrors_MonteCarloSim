# Tuck’d-In Terrors — game-design workbench

A local guided game and Monte Carlo workbench for the solo card game: run a question, change a cost or threshold, compare the same seeds, and inspect exactly what a simulated player did. The current runtime needs **Python 3.10+ and no third-party packages**.

Storyweaver now provides a shared app entry: start `../storyweaver/sw` and choose
**Terrors** to play, resume individual nights, inspect experiments, return to
frozen studies, or download the playable game. The engine, human-play adapter,
catalog and records remain here. Stop a standalone Terrors server before
switching; the two apps share an exclusive workspace lock. Existing launchers
below remain available. See [the integration and recovery notes](docs/STORYWEAVER_INTEGRATION.md).

Storyweaver's separate **Monte Carlo** entry now brings the updated experiment
and frozen-study workflow to its own saved games. Its main example is a
self-contained copy of this tuned 1.13.0 game and matching runtime, with
separate example saves. Grove remains a small fixture for Storyweaver's
limited survival model. The focused browser check passes experiment and
study save/resume, restart recovery and replay with disposable saves. See
[the saved-game workflow notes](docs/STORYWEAVER_INTEGRATION.md#monte-carlo-for-storyweaver-games--2026-10-19).

## Start here

From this project directory:

```sh
python3 main.py serve
```

Open **http://127.0.0.1:8765**. If that port is occupied, use `python3 main.py serve --port 8766`. On Windows use `py main.py serve`. Keep the terminal open while using the browser; Ctrl+C stops it. Saved games survive shutdown.

For a short, voice-friendly launcher on macOS/zsh, optionally add this alias to your own shell configuration:

```sh
alias terrors='python3 /Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/main.py serve --database /Users/ryanjohnson/Projects/TuckdInTerrors_MonteCarloSim/results/workbench.sqlite3'
```

### Play one night yourself

Run `./play` from this folder, or `python3 main.py play` (`py main.py play` on Windows), then open **http://127.0.0.1:8765/play**. Restart any workbench process that predates this update once, then its **Play a night** link also works. Legal-action buttons handle the choices; the engine handles cards, costs and the clock. Every accepted choice is saved locally. Close and return to the same pending choice; undo, export and exact-build restore are available. Starting another night keeps old saves.

See [the guided-play guide](docs/GUIDED_PLAY.md) for recovery, short launch options and verification limits. Play records and optional observations are separate from AI experiments. A [focused Storyweaver browser check](docs/STORYWEAVER_INTEGRATION.md#authorized-focused-browser-check--2026-10-18) passes saving and resumption through reload, tab closure, a server restart and a fresh browser context. Ryan's actual voice/fatigue workflow and broader rendering still need acceptance; automated checks do not establish fun.

### Export the current game

Run `python3 scripts/export_game.py` to create a ZIP under `exports/`. Extract the whole ZIP and open `START_HERE.html`; on a Mac, `Start Game.command` starts the guided game. The bundle includes the matching runtime, all card/scenario data, an offline reference, sixteen automated ordinary-opening route examples, and the playtest tools. It requires Python 3.10+ for play. It is the current prototype, not a finished print-and-play deck or human-accepted release.

### Run a frozen study

Use `./study init --objective OBJ05`, then `./study create` and `./study run` after the generated plan describes the question. `./study run --phase confirmation` uses its separately reserved block only after discovery passes. Commands return to the latest study without retyping its ID. The [playtest-system guide](docs/PLAYTEST_SYSTEM.md) explains separate runtime snapshots, focused rule checks, consumed seeds, route-preservation gates, repetitive-strategy screens, branches and moment observations. Study checks use the optional pytest development dependency; ordinary play remains dependency-free.

### The design loop

1. Choose an objective and **Quick · 20**. Give the question a short name, or leave it blank.
2. Run and inspect a win and a loss using **Inspect replay**. Resolve diagnostics first.
3. Select **Use as baseline**, open the variant controls, and change one cost, quantity, deadline, or win threshold.
4. Run again on the same seed schedule. Read the paired difference and its uncertainty; a small sample is a behavior check.
5. Save your interpretation in the experiment notes. Export JSON or print the report. Increase the sample only when the rules and policy are answering the right question.

The interface includes all 31 card designs, printed rules and flavor, executable definitions, eight scenarios, six player choices (four current players plus preserved Tactical 1.1/1.2 controls), a saved experiment notebook, progress, pause/resume, native charts, outcome filters, and per-game verified traces. It uses local assets, native controls, focus outlines, reduced-motion support, and no accounts or external model calls.

The current local prototype is **1.13.0**. Infinity now offers First Memory from visible groups, adds late Creep pressure on Toys, and fixes a final deadline when the deck first empties. One Last Stitch can spend two Memory to recover a Toy or Ritual to hand. All 300 final candidate games reached defined endings; scoring recorded 7 primary / 85 alternative / 8 losses, tactical 32 / 48 / 20. Two simple routines no longer automatically win the sampled openings. [The Infinity review](docs/INFINITY_ENDING_2026-10-18.md) preserves rejected drafts, a corrected setup bug, normal-opening wins/loss and interrupted recovery evidence. [Earlier spell roles](docs/LAST_THREAD_ROLE_2026-10-18.md) and [Loop](docs/LOOP_OPENING_REVIEW_2026-10-18.md) remain unchanged. [Current examples](docs/CARD_AND_ROUTE_EXAMPLES.md) distinguish normal setups from declared positions; [game completion remains unproven](docs/GAME_COMPLETION.md).

## Evidence and boundaries

This is a **functional experimental workbench**, not a claim that the tabletop game is balanced or that every rules interpretation is final. The current executable model identifier is `1.13.0`; the identifier also tracks policy changes so replay cannot silently substitute a newer player. [Rules and decisions](docs/RULES.md) states what it means, including ambiguous source text. [Implementation status](docs/IMPLEMENTATION_STATUS.md) separates delivered work, verification, and remaining opportunities. Simulation can guide further local iteration while human playtesting is unavailable.

Win rates describe a policy, scenario, and content snapshot. Scoring AI is a heuristic, not expert play. Wilson 95% intervals cover sampling uncertainty, not rules mistakes or weak strategy. Engine errors and budget-limited games are **diagnostics**, excluded from win rates and shown separately; this exclusion can bias conclusions. An unlimited scenario can reach a computation budget without losing the game.

## Command line

```sh
python3 main.py validate
python3 main.py catalog
python3 main.py run -o OBJ01 -n 20 --seed 0 --name "First Night baseline"
python3 main.py history
python3 main.py replay EXPERIMENT_ID 0
python3 main.py resume EXPERIMENT_ID
```

`run`, `history`, `replay`, `resume`, and `serve` accept `--database PATH`. The default is `results/workbench.sqlite3`, relative to the launch directory. Use an absolute database path when launching from elsewhere. Run `python3 main.py run --help` for exports and compatibility switches. JSON export includes the original catalog snapshot, rule/engine/content identifiers, notes, changes, results, and statistics.

Numerical variants are lists of changes. For example, save this as `variant.json` and run `python3 main.py run -o OBJ05 -n 20 --variant variant.json`:

```json
[{"kind":"card","id":"TCTOY003","field":"cost","value":2}]
```

Use `--baseline EXPERIMENT_ID` with the same objective, policy, seed, and game count to compare. Card costs/quantities allow 0–100; objective thresholds require positive integers; Nightfall 0 means unlimited. Required setup copies cannot be removed. A baseline link does not silently inherit its variants: the supplied changes describe the complete variant relative to the source catalog. The browser copies the baseline's change list for convenience.

## Persistence and recovery

Each completed game is committed separately to SQLite. Pause takes effect between games. Restarted queued/running jobs become paused; use Resume to continue. Run only one workbench process per database. Export JSON for portable evidence; preserve the SQLite file for resume. For a consistent database backup, stop the server first or use SQLite's backup API; copying just a live database file can omit WAL data.

Replay regenerates a game and verifies its final-state checksum. It requires the recorded engine hash and rules version. Save the code revision alongside exports when preserving long-term experiments. Replay is not an independent second implementation of the rules.

## Development

The canonical path is `catalog.py → engine.py → experiments.py → cli.py / web.py`, under `src/tuck_in_terrors_sim/`. The HTTP and CLI adapters share the same application service. Human play adds `play.py`, a version-bound transcript adapter over the same engine. Runtime data lives in `data/`; browser assets ship with the package. Legacy modules and tests remain for reference and are not the current runtime. See [architecture and status](docs/IMPLEMENTATION_STATUS.md).

Optional installation: `python3 -m pip install .` provides `run-sim`. Development tests require `python3 -m pip install '.[dev]'`. Target the relevant tests when changing a rule:

```sh
python3 -m pytest -q tests_workbench/test_engine.py
```

The HTTP regression needs permission to bind a loopback port. The default pytest test directory is `tests_workbench`; `tests/` is the earlier implementation's historical suite. Do not use the retired PowerShell scaffold generator to install the project.

## Project documents

- [Rules and interpretation ledger](docs/RULES.md)
- [Delivered architecture, evidence, and remaining work](docs/IMPLEMENTATION_STATUS.md)
- [Prioritized roadmap](ROADMAP.md)
- [Comprehensive pre-rebuild review](docs/PROJECT_REVIEW_2026-10-07.md) — 33 corrections and 28 enhancement proposals, all cards/scenarios, and Git review.
