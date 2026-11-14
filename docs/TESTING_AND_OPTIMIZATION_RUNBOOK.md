# Tuck’d-In Terrors: junior tester’s testing and optimization runbook

**Audience:** an entry-level tester or game-design assistant working with Ryan.  
**Updated:** 2026-10-18.  
**Goal:** find reproducible problems, test small design changes fairly, and deliver evidence Ryan can use to improve the game.

**Current prototype:** model 1.13.0 gives [Infinity a printed final phase and one Last Stitch](INFINITY_ENDING_2026-10-18.md), with normal-opening primary/alternative/loss examples. All 300 final candidate attempts have valid endings; the control has nine diagnostics. Rejected automatic recipes and a corrected setup bug remain explicit. Earlier spell-role, Loop, Threadbare and conformance studies retain their original evidence scopes. [Guided Play](GUIDED_PLAY.md) supports choices and recovery; browser/device/human acceptance remains open. Use [game-completion evidence](GAME_COMPLETION.md) for the full scope. Larger operator-run campaign/full-suite guidance below still applies.

You do not need to be a Python developer for the browser-based work. Coding tasks are explicitly marked **developer work**. This guide describes the current tool; it does not assume that planned roadmap features already exist.

## Updated study protocol

Use [the frozen study workflow](PLAYTEST_SYSTEM.md) for planned comparisons. It now supplies separate source snapshots, declared focused rule checks, consumed-seed tracking, discovery/confirmation blocks, strict route-preservation gates and simple repetitive-strategy probes. The training experiment below still teaches the notebook; it is not a substitute for a frozen confirmation plan.

In Play, **Explore another choice** creates a new save at an earlier decision, preserving the original. **Keep a note about this moment** anchors a short observation to the current request and retains that context through undo/export. Experiment comparisons show route transitions and lost-win seeds; **Inspect next 10 losses or diagnostics** groups provisional mechanical clues through strict replays. Passing tests cannot prove their expectations independent, and these tools cannot establish human enjoyment.

## Read this first

The workbench is functional. The game has **not** been established as optimized or balanced. A simulation measures the rules implemented in software and the decisions made by a particular simulated player. A high win rate is not automatically good design. A low win rate may mean a weak player policy or a rules bug.

Your job is to answer a specific question, preserve the evidence, and recommend an action. Do not promise that a game is “balanced,” “perfect,” or “fully tested” from a passing test command or one attractive percentage.

**Start with sections 1–4.** Read the later sections when you reach that work. Do not launch a large study on your first day.

### First-session checklist

- [ ] Obtain the current project files and an agreed place to save your work.
- [ ] Record the project state and Python version.
- [ ] Validate the catalog and run the focused smoke checks.
- [ ] Launch your own test notebook, separate from Ryan’s existing experiments.
- [ ] Run 20 games of OBJ01 with the scoring policy.
- [ ] Inspect one win and one loss if both exist; record missing outcome types honestly.
- [ ] Export the experiment and complete the session report in section 12.

**First-session deliverable:** one named experiment, its JSON export, at least one annotated replay observation, test output, and a short report. No base game changes are required.

## 1. Responsibilities and boundaries

| Work | Your responsibility | Who decides or implements |
|---|---|---|
| Launch, browser checks, existing tests, exports | Run documented workflows and record evidence | Tester |
| Inspect traces and compare rules | Write the expected behavior before checking the software | Tester; Ryan resolves disputed design intent |
| Numerical experiments | Create isolated variants of costs, quantities, deadlines, or thresholds | Tester proposes; Ryan decides whether to adopt |
| Interpret ambiguous rules | Explain the ambiguity and provide an example | Ryan, with developer input |
| Add or repair engine tests and rules | Supply a minimal reproducible case | Developer; tester verifies the repaired behavior |
| Build a stronger AI policy | Collect missed-decision examples and compare versions | Developer |
| Commit, push, deploy, publish, or distribute project changes | Do not do these without Ryan’s explicit delegation | Ryan |

Preserve all existing work. Do not run `git reset`, `git clean`, discard changes, or overwrite the card catalog to “get a clean start.” Do not run `SetupMyTuckInTerrorsSim.ps1`; it is a retired scaffold generator.

**Repository snapshot:** the complete workbench, canonical source (`src/tuck_in_terrors_sim/`), assets, test suite (`tests_workbench/`), scripts, documentation (`docs/`), and reference exports are committed directly in Git. Do not copy credentials, private environment files, or unrelated folders. Work in a separate copy if Ryan is continuing development.

Read these current references:

- [README](../README.md): launch commands and recovery.
- [Executable rules](RULES.md): the model being tested and its open interpretations.
- [Implementation status](IMPLEMENTATION_STATUS.md): what has and has not been verified.
- [Roadmap](../ROADMAP.md): planned features and acceptance tasks.

The historical guide, phase-completion documents, old modules, and `tests/` are not the current runtime authority. Current tests live in `tests_workbench/`.

## 2. Set up a separate test workspace

### 2.1 Open a terminal in the project folder

Your editor’s “Open integrated terminal” is usually easiest. Confirm that you can see `main.py` and `pyproject.toml` in that folder. Do not type Ryan’s machine-specific path on your own computer.

Check Python:

**macOS/Linux**

```sh
python3 --version
python3 -m venv .venv-tester
source .venv-tester/bin/activate
```

**Windows PowerShell**

```powershell
py --version
py -m venv .venv-tester
.\.venv-tester\Scripts\Activate.ps1
```

Use Python **3.10 or newer**. If activation is blocked, do not weaken machine security settings. You can replace `python` in later commands with `.\.venv-tester\Scripts\python.exe` on Windows or `.venv-tester/bin/python` on macOS/Linux. Ask for setup help if Python itself is missing.

After activation, all commands below use `python`. The app uses the standard library. Only the automated tests need pytest:

```sh
python -m pip install pytest
```

This downloads a development dependency. If your machine cannot access the package registry, report that as an environment problem; it is not a game failure.

### 2.2 Create your evidence folder

Use `study-01` for your first study. If that folder already contains another study, choose `study-02` and substitute that name in the commands throughout this guide. Do not reuse export names across different experiments.

```sh
python -c "from pathlib import Path; Path('results/studies/study-01').mkdir(parents=True, exist_ok=True)"
python --version > results/studies/study-01/python-version.txt
```

If this is a Git checkout, record:

```sh
 git rev-parse HEAD > results/studies/study-01/git-head.txt
 git status --short > results/studies/study-01/git-status.txt
 git diff --stat > results/studies/study-01/git-diff-summary.txt
```

A commit ID does not capture uncommitted or untracked files. Preserve the supplied working snapshot as well as the experiment exports. If this is a folder supplied without `.git`, write “supplied snapshot; no Git metadata” and its folder/version/date in your report instead.

`results/` is ignored by Git. Evidence saved there will not automatically accompany a commit or project handoff. Include the study folder explicitly when returning results to Ryan.

### 2.3 Understand the two ways to operate

- **Browser:** use forms, save notes when creating an experiment, inspect results, and export JSON. Best for most junior testing.
- **CLI:** use commands for exact configurations and trace files. Useful for repeatable runs and packaging checks.

Use only **one active process per database**. Stop your browser server with Ctrl+C before running CLI simulations or CLI resume against that same database. Do not open a second server against it. Your separate study database lets Ryan keep using his own notebook independently.

## 3. Check that the tool works before testing balance

### 3.1 Validate the catalog

```sh
python main.py validate
python main.py catalog
```

The current base catalog should report **31 card designs, 40 copies, and eight objectives**. Record the printed content identifier. If counts differ, first determine whether Ryan supplied a deliberate new catalog; do not change data to force the old counts.

**Stop gate:** if validation fails, retain the exact error and send it to the developer. Do not proceed to balance conclusions.

### 3.2 Run a small automated smoke check

```sh
python -m pytest -q tests_workbench/test_engine.py::test_full_deck_quantities_and_reserved_duplicate tests_workbench/test_engine.py::test_first_turn_mana_and_deadline tests_workbench/test_engine.py::test_rejected_action_does_not_mutate tests_workbench/test_experiments.py::test_persistence_pause_resume_and_replay > results/studies/study-01/smoke-tests.txt 2>&1
```

Open `smoke-tests.txt`. Expect a passing summary. A missing test name after a project update is a documentation/version mismatch: report it rather than silently skipping that coverage. Failed tests require investigation before balance work.

These checks cover a small set of known behaviors. Passing them does not prove that every card or interaction is correct.

### 3.3 Launch your study notebook

```sh
python main.py serve --port 8767 --database results/studies/study-01/workbench.sqlite3
```

Open **http://127.0.0.1:8767**. Keep the terminal open. This guide uses 8767 to avoid the demonstration server’s 8766. If occupied, choose another free local port and use the matching URL; do not terminate an unknown process.

Perform and record these browser checks:

| Check | Steps | Expected result |
|---|---|---|
| Startup | Open the page | Nursery artwork, navigation and experiment controls load |
| Navigation | Open Card library and Rules & evidence, then Experiments | Correct view appears; controls remain usable |
| Search | Search the card library for `Whispering` | The Whispering Doll appears with its rules |
| Short run | OBJ01, scoring policy, 20 games, seed 0; name `S01 OBJ01 scoring smoke` | Job finishes, counts and outcomes are shown |
| Persistence | Reload the page; select the saved experiment | Saved results remain available |
| Return shortcut | Select Return to last experiment on the home page | Latest created experiment opens and its heading receives focus |
| Replay | Select a game and Inspect replay | A verified replay is shown, or a clear error requiring investigation |
| Export | Select Export JSON | A JSON file downloads; move it into your study folder |
| Keyboard | Use Tab, Shift+Tab and Enter without the mouse | Focus remains visible; inputs and actions can be reached |
| Narrow window | Reduce browser width; inspect form and results | No inaccessible controls or unwanted page-wide sideways scrolling |

For the short run, record wins, valid games, diagnostics, and the displayed interval. Do not use an earlier run’s 13/20 result as a universal expected value. That example depends on its exact engine, content, policy and seeds.

**Stop gate:** any diagnostic outcome or failed replay must be recorded and understood before making a balance recommendation for that configuration. Other independent usability checks may continue.

## 4. Inspect what actually happened

A **seed** is a number that starts the random sequence. A **policy** is the simulated player’s decision method. A **replay** regenerates a game from the recorded configuration and checks its final-state fingerprint. Matching fingerprints establish repeatability, not independent rules correctness.

For each configuration, inspect these examples when they exist:

1. One primary win.
2. One alternative win.
3. One printed game loss: Nightfall, or Infinity's unravelling ending. Keep software stops separate.
4. Every distinct diagnostic/error category found.

Use the game-outcome filter and selector. If a category is absent, write “not observed in this sample.” Never invent a witness or call an unobserved win path tested.

In the trace, use **Player actions**, **Choices**, **Dice**, **Zone changes**, and **Turn snapshots** to reduce clutter. Expand entries as needed. Record the game’s seed, visible game number, and event sequence number. A card’s physical instance ID is different from its catalog/design ID.

Questions to answer:

- Did setup include the right guaranteed cards, quantities and bans?
- Did the game begin at turn 1? Do extra turns and the night clock follow the rules ledger?
- Was each card or ability affordable, including additional costs?
- Did a sacrificed, discarded, returned or exiled card go to the correct zone?
- Did the same physical First Memory stay designated through zone changes?
- Did triggers and once-per-turn restrictions behave as specified?
- Does the recorded win follow from the state? Was an alternative win missed?
- Did the policy pass or spend resources when a clearly better legal action was available?

Tactical decision events list offered legal actions and heuristic scores. They do not prove which action is best or explain every later consequence; other policies have less decision detail. A suspicious move is a **policy investigation request**, not proof that a better move was legal. Ask the developer to check the state and legality.

### Optional CLI trace export

Stop the server using this study database first. Find the experiment ID:

```sh
python main.py history --database results/studies/study-01/workbench.sqlite3
```

In the next command, replace `EXPERIMENT_ID` with the actual identifier. The final number is a **zero-based game index**, not the seed: `0` means the first game, `1` the second.

```sh
python main.py replay EXPERIMENT_ID 0 --database results/studies/study-01/workbench.sqlite3 > results/studies/study-01/replay-game-1.json
```

If replay fails, preserve the error. Do not edit the engine hash or rules version in the database to force replay. Retain the original working snapshot or run a new baseline under the new engine.

## 5. Establish rule accuracy before serious optimization

### 5.1 Make a coverage checklist

Create a sheet or Markdown table with one row per card. Use the Card library or `data/cards.json` to get all 31 IDs/names. Add separate rows for the primary and alternative win condition of each of the eight objectives: **16 paths**. Add rows for the shared timing and Memory rules.

Use these columns:

```text
Case ID | Card/objective ID | Rule being checked | Written expectation |
Fixture or experiment/seed/event | Observed behavior | Status | Question/bug link
```

Statuses: `NOT TESTED`, `PASS`, `FAIL`, `RULE DECISION NEEDED`, `DEVELOPER FIXTURE NEEDED`.

Reading the printed text, finding a handler, or seeing the card once in a game does not test every branch. Separate normal behavior, First Memory bonuses, costs, optional choices, empty-target behavior, and timing interactions where applicable.

### 5.2 Write independent examples

Write the expected result **before** looking at what the engine does. Use the printed card, the scenario, and [RULES.md](RULES.md). Where they disagree, record a decision request rather than choosing whichever matches the implementation.

Example case:

```text
Case: COW-ENTRY-01
Question: Does an ordinary Cow entrance create the printed Spirit?
Setup: Active main phase, no other cards/effects that replace or add to Spirit
creation, zero Spirits, one Cow in hand, and enough mana to pay its cost.
Action: Play the Cow by the normal paid action.
Expected: Cow moves to play; its mana cost is paid once; one Spirit is created;
the physical card remains in exactly one zone.
Evidence: Developer fixture or a matching, annotated replay.
```

A natural replay with different modifiers is not the same fixture. Do not manipulate the production database to manufacture a board state.

**Developer work:** guided Play supports normal scenario setup and explicit choices, but has no arbitrary-state fixture editor. If you cannot find an exact natural example, mark `DEVELOPER FIXTURE NEEDED` and provide the setup/action/expected result. A developer should implement the case in `tests_workbench/` using real content and the public action path. Setting a win counter directly is not sufficient evidence that gameplay can reach that win.

Prioritize these edge cases:

- Additional costs, restricted mana and insufficient resources.
- Leave prevention versus paying a sacrifice cost.
- Reanimation, First Memory identity, and Flashback exile during entrance effects.
- Once-per-turn restrictions across leaving and re-entering play.
- Storm counting and compound effect timing.
- Extra turns, Nightfall, and the unlimited OBJ07 scenario.
- No eligible targets, depleted deck, and replacement effects.
- All 16 objective paths, including a just-below-threshold non-win and a threshold-reaching win.

### 5.3 Resolve open design interpretations

The current ledger explicitly discusses Memory Anchor, evolution, Wild Night’s exiled-First-Memory doubling, generator eligibility, “remains in play,” and hand-limit counting. Existing executable interpretations can be tested for consistency, but they are not evidence of Ryan’s final design approval.

For each disputed rule, submit one concrete situation, the competing interpretations, and how the difference changes play. Ryan decides the intended behavior. A developer updates the ledger, code and fixtures together. Restart affected experiments afterward.

## 6. Build a small baseline across the game

A **baseline** is the unchanged configuration against which a variant is compared. First collect behavior samples; do not declare balance while rule accuracy or policy quality is unresolved.

Use 20 games and starting seed 0 for each initial matrix cell. This means seeds 0–19. In the browser, give each experiment a name such as `S01 OBJ04 random smoke`.

| Objective | Scenario | Run each policy |
|---|---|---|
| OBJ01 | The First Night | random_ai, greedy_ai, scoring_ai |
| OBJ02 | The Whisper Before Wake | random_ai, greedy_ai, scoring_ai |
| OBJ03 | Choir of Forgotten Things | random_ai, greedy_ai, scoring_ai |
| OBJ04 | The Loop That Loved Too Much | random_ai, greedy_ai, scoring_ai |
| OBJ05 | Threadbare Moon | random_ai, greedy_ai, scoring_ai |
| OBJ06 | The Creaking Choirbox | random_ai, greedy_ai, scoring_ai |
| OBJ07 | Stitched Infinity | random_ai, greedy_ai, scoring_ai |
| OBJ08 | Wild Night | random_ai, greedy_ai, scoring_ai |

That is **24 experiments / 480 attempted games** if every cell is run once. Complete one scenario at a time, inspect it, then continue. Stop the affected configuration when diagnostics appear; do not create a large queue of repeats. An already completed matching smoke experiment can fill its matrix cell if the engine/content have not changed.

Record for each cell:

- Experiment ID, objective, policy, starting seed and planned game count.
- Rules version, engine hash and content hash from Manifest & provenance.
- Valid games and each diagnostic category.
- Primary wins, alternative wins, losses, win rate and 95% interval.
- Mean turns to win/lose, actions and dead turns.
- At least one inspected replay and a brief observation.

**Policy caveat:** Random includes passing. Greedy and scoring are heuristics. A better score from one does not establish expert play. Collect missed opportunities for the developer; do not compensate for an obviously weak player by immediately making the game easier.

**Developer work:** build and evaluate a planning policy using only information available to the player. Keep old policy results; compare on known tactical fixtures and independent seeds. The tester supplies examples and reports, not a claim to have implemented this future feature through a browser setting.

## 7. Test one proposed improvement fairly

### 7.1 Write the experiment question first

Use this short proposal:

```text
Study / candidate ID:
Scenario and intended player experience:
Observed problem and supporting replay:
Proposed single numerical change:
Why this might help:
Primary metric:
Smallest improvement worth acting on:
Possible downside / guardrail metric:
Policy or policies:
Fixed discovery sample and seed block:
Reserved confirmation sample and seed block:
Decision owner: Ryan
```

Examples of problems: frequent turns with no meaningful action; an introductory scenario that offers no recovery after one mistake; a card that arrives too late to be useful; a dominant loop that replaces interesting decisions with repetition.

Choose the desired experience with Ryan. There is no universal “correct” win rate. A five-percentage-point increase might be useful for one question and harmful for another.

Before a larger candidate campaign, run a small declared repetitive-strategy screen when relevant: mostly pass, repeat one engine, or pursue only the easiest goal. This is currently developer work; no generic exploit-screen button exists. Record the routine's actual choices and limitations. Loop's seven-round draft observed both routes but still failed this check when a mostly-pass routine won 40/50. A better main-policy win rate would not have answered that design question.

Separate the acceptance contract for a **player repair** from a **game redesign**. A narrow player repair can require retaining every sampled primary/alternative win, as in Threadbare. A redesign may intentionally remove an automatic win; declare that tradeoff and the desired decisions before running it. A threshold increase alone is not evidence of rewarding challenge. Inspect changed decisions and recovery examples, retaining rejected candidates and consuming any confirmation seeds used to tune a later revision.

### 7.2 Browser procedure

1. Run a fresh, unchanged baseline for the chosen objective and policy. A practical discovery starting point is **100 games, seed 1000** (seeds 1000–1099). This is an exploratory sample, not a guarantee of precision.
2. Inspect its results and diagnostics. Export it.
3. Select **Use as baseline**. Keep objective, policy, starting seed and game count unchanged.
4. Add **one** change: card cost, card quantity, Nightfall round, or objective threshold.
5. Give the candidate a specific name, such as `S01 C01 OBJ01 Cow cost 1 discovery`. Put the hypothesis in the notes before running.
6. Run, inspect and export the candidate. Record all candidates, including disappointing ones.
7. Inspect a changed outcome: select the same seed in both runs and identify where behavior diverged.

The initial example may be a Cow cost reduction from 2 to 1. That is a training example, not a recommended permanent change. Quantity changes alter the deck and draw probabilities; a ban or setup requirement can also affect whether a quantity change is legal. The current tool does not enforce a constant deck size for every variant.

Changing objective, policy, seed, or count clears the browser’s comparison baseline. Re-select a matching completed baseline if needed. A comparison must use the same engine version. Numerical changes belong to the experiment; they do not change the source catalog. Printed text can still show the original numerical wording: use the experiment manifest to confirm the override.

The UI can include multiple changes, but a junior first study should vary one factor at a time. Advanced combinations need a deliberate study plan.

### 7.3 Exact CLI alternative

Use this instead of duplicating the same browser study. Stop the server using this database first.

Run the discovery baseline:

```sh
python main.py run -o OBJ01 --ai scoring_ai -n 100 --seed 1000 --name "S01 OBJ01 baseline discovery" --database results/studies/study-01/workbench.sqlite3 --output-dir results/studies/study-01 --output-file baseline-discovery.json
```

Record the ID printed after `Experiment`. Create a plain-text file named `cow-cost-1.json` inside `results/studies/study-01/` with exactly:

```json
[{"kind":"card","id":"TCTOY001","field":"cost","value":1}]
```

Replace `BASELINE_ID` below with the actual baseline ID, then run:

```sh
python main.py run -o OBJ01 --ai scoring_ai -n 100 --seed 1000 --name "S01 C01 Cow cost 1 discovery" --variant results/studies/study-01/cow-cost-1.json --baseline BASELINE_ID --database results/studies/study-01/workbench.sqlite3 --output-dir results/studies/study-01 --output-file cow-cost-1-discovery.json
```

`--output-file` is relative to `--output-dir` unless it is an absolute path. Do not repeat the entire folder in both arguments. Use new output names for later candidates; existing export filenames can be overwritten.

A baseline link does not automatically inherit its changes in the CLI. The JSON file must describe the entire candidate relative to the base catalog. The browser copies a baseline’s change list, so inspect that list before adding a change to a previously modified baseline.

### 7.4 Read the result correctly

| Result | Interpretation and action |
|---|---|
| 14 wins instead of 13 out of 20 | One changed outcome. Useful for trace inspection; not a balance verdict. |
| Higher win rate | The selected policy won more often under this model. Check pacing and downside metrics too. |
| A wide interval | Evidence is uncertain. Report “inconclusive” rather than inventing precision. |
| Difference interval includes zero | This study does not clearly distinguish the candidate’s win rate from baseline. |
| Difference interval excludes zero | Evidence of a difference under this study’s assumptions; not proof of practical value or fun. Check effect size, validity, policy and holdout results. |
| Diagnostics were excluded | The percentage may be biased. Do not accept the candidate from this summary alone. |
| Scoring wins much less than another policy | Investigate decisions and legality before assuming the scenario needs balance changes. |
| No primary wins | Primary victory was not observed here. It is not proved impossible. |

A change from 65% to 70% is **+5 percentage points**. The displayed win-rate interval is a Wilson interval over valid games. The paired difference interval is an approximation and is only shown for 30 or more valid pairs. Compare paired differences directly; overlapping individual win-rate intervals are not a substitute for that comparison.

Matching seeds makes runs comparable, but changed actions may consume random events differently. The rest of two games need not have identical shuffles or dice events.

Do not stop a study the moment a favorable number appears. Finish the predefined sample. Do not try dozens of changes, report only the best one, and treat its ordinary interval as if you had tested only that candidate.

### 7.5 Confirm a promising candidate on unused seeds

Freeze the candidate before confirmation. As an example plan, reserve **1,000 games starting at seed 100000** for baseline and candidate (100000–100999). Have the human operator run this larger campaign deliberately after the earlier gates, not as an automatic next step or an agent background job. Record the chosen budget before starting; 1,000 is a practical example, not a mathematical guarantee of sufficient evidence.

Create a **new unchanged baseline** with that count and seed block, then compare the frozen candidate to its new baseline ID. Reuse the exact policy and configuration. The discovery baseline ID cannot be used because its seed/count differ. Repeat relevant policy checks; do not silently change the player between baseline and candidate.

If you change the candidate after reading confirmation results, those seeds become development evidence. Reserve another untouched seed block for the revised candidate. Do not keep calling the same data a holdout.

**Adoption gate:** no unexplained diagnostics, credible rules/policy evidence, useful improvement against the declared goal, acceptable downsides, confirmation evidence, human play feedback, and Ryan’s decision. The tester submits a proposal; the base catalog remains unchanged until that decision is implemented and checked.

## 8. Human playtests: test the experience the numbers cannot measure

The current app provides [guided Play](GUIDED_PLAY.md) through `./play`, including explicit legal choices, local saves, undo and exact-build transcript export/restore. Use that for ordinary-opening tests. It has no arbitrary-state fixture editor or generated print-and-play deck. Physical tests need a clearly versioned prototype set; the generated nursery artwork is not a playable card set.

Run a small exploratory playtest first. Explain the rules without coaching every decision. Record assistance when it occurs. Respect breaks; do not interpret fatigue or accessibility friction as poor play.

Capture:

```text
Session ID / date / tester alias:
Rules and prototype version / variant:
Objective / prior familiarity:
Outcome / elapsed time / turns:
Help given:
Confusing rule or moment (exact example):
Most interesting decision:
Repetitive or empty stretch:
Random event that felt fair or unfair, and why:
Could the player recover after a mistake?
Input, reading, symbol, handling or fatigue difficulty:
Would they want another game? Why?
One proposed improvement:
```

Use consented, minimal notes. Real names and recordings are not required. Record subjective feedback separately from the simulator’s statistics. A few sessions identify issues; they do not establish a population-wide preference.

In guided Play, begin with its single optional ending observation rather than requiring every field above. A short dictated note about one interesting/confusing moment or desire for another game is enough. Keep the exported session so the moment can be located. The longer template is an investigation aid, not mandatory input after every game. Automated scripted sessions must be labeled as fixtures and never filled with invented human observations.

For Ryan, specifically check short/voice-friendly labels, visible focus, zoom, returning after a break, and how much information must be remembered or re-entered. Ask one concise question at a time and allow brief or lettered responses.

## 9. Diagnose problems without corrupting evidence

| Problem | What to do |
|---|---|
| `ENGINE_ERROR` | Save experiment export and seed; inspect trace if possible; send a bug report. Halt balance interpretation for that configuration. |
| `BUDGET_ACTIONS` / `BUDGET_TURNS` | Record as an unresolved diagnostic, not a game loss. Look for repetition/no progress. Do not raise limits or reclassify it merely to get a result. |
| `LOSS_UNRAVELLED` | Valid Infinity ending under its printed exhaustion deadline. Check the recorded first-empty round, fixed deadline and goal counters. This is distinct from an unresolved software limit. |
| OBJ07 reaches a budget | Nightfall is unlimited by design. Ask whether this is a legitimate long game, a loop, or policy failure. It is not automatically a rules defect. |
| Rule disagreement | Record the situation and alternatives; request a decision. Do not silently rewrite the expectation. |
| Replay checksum/version error | Preserve export and original code snapshot. Do not edit stored hashes. Request developer help or start a new baseline under the new version. |
| `ModuleNotFoundError: pytest` | Check your virtual environment; install the test dependency there. |
| Port already used | Choose another free port for your own server; do not kill unknown processes. |
| HTTP test cannot bind a socket | Record the environment restriction. Arrange a permitted local test; do not mark it passed. |
| Job interrupted | Restart your study server once; interrupted queued/running jobs become paused. Resume in that server. Never start a second server on the database while the first is running. |
| CLI interrupted and status remains running | Restart the study server to recover the status, then use its Resume action. A CLI resume alone does not perform startup recovery. |
| Variant rejected because setup needs a card | Keep the error; restore the required quantity in the proposed variant. Do not bypass setup validation. |
| Poor win rate with no apparent rules error | Investigate the policy and scenario design; submit evidence, not an immediate global difficulty reduction. |

CLI run exit codes: **0** means the command completed without reported diagnostic games; **1** is a request/job/file error; **2** means diagnostic game outcomes were reported. Exit 0 is not a balance certification. Pytest uses its own exit-code scheme; read its summary and failures.

### Bug report template

```text
Bug ID / short title:
Category: environment / rule execution / policy / statistics / UI / unclear rule
Severity: blocks trustworthy results / blocks workflow / minor usability
Project snapshot + rules/engine/content identifiers:
Objective / policy / variant / game count / seed block:
Experiment ID / game number / zero-based index / game seed:
Steps to reproduce:
Expected behavior and its written rule source:
Actual behavior:
First relevant trace event number:
Attachments: experiment JSON, replay, test output, optional screenshot
Reproduces on retry: yes / no / not checked
Work stopped or still safe to continue:
```

For a developer repair, request a regression case that fails before the fix and passes afterward, then rerun the relevant focused cases. Refresh affected baselines after rules or policy changes. Keep earlier evidence labeled with its original version.

## 10. Later acceptance checks

These come after the short workflow and focused fixes. This document provides commands for the **human operator** to run locally. Do not have an agent launch full suites or long campaigns automatically. Do not repeat a full suite after every small change.

### 10.1 Current workbench suite

When the milestone is ready for a broader check:

```sh
python -m pytest -q tests_workbench > results/studies/study-01/workbench-suite.txt 2>&1
```

Inspect the saved output. Record actual counts, failures and runtime; do not require an old fixed test count. The HTTP regression needs permission to bind a loopback port. This is the current suite, not the old implementation’s `tests/` directory.

### 10.2 Installed-package smoke test

This checks delivery separately from source execution. Use a fresh environment and the exact wheel filename produced by the build. Commands may download build tools; if that is not available, mark the check blocked.

From the project folder, while your test environment is active:

```sh
python -m pip wheel . --no-deps -w results/studies/study-01/wheels
```

Then:

1. Record the absolute path of the new `.whl` file.
2. Open another terminal and create/activate a fresh virtual environment using section 2’s platform instructions, in a temporary folder **outside the checkout**.
3. Install the wheel with `python -m pip install "ABSOLUTE_PATH_TO_WHEEL"`, replacing the placeholder. Do not use an editable install for this check.
4. Still outside the checkout, run:

```sh
run-sim validate
run-sim run -o OBJ01 -n 1 --seed 42 --name "Installed package smoke"
run-sim serve --port 8768
```

5. Open http://127.0.0.1:8768. Verify the nursery artwork, card catalog, saved one-game result, and its replay. Export the result, stop the server and preserve the evidence.

A missing image or catalog outside the checkout is a packaging defect even if source launch works. Record OS, Python version, wheel name and exact failure. Supported OS/Python combinations need individual checks; success on one machine does not close the whole matrix.

### 10.3 Recovery, accessibility, print and performance

- Test pause/resume in your own study database. Pause takes effect between games. If the run finishes too quickly, record “pause not exercised” and use the existing automated regression or arrange a larger dedicated recovery test; do not claim a pause happened.
- After stopping the server, preserve the database and any remaining SQLite sidecar files together. For a backup made while running, request the developer’s SQLite backup procedure; copying only a live `.sqlite3` file may miss WAL data.
- Check keyboard operation, large text/zoom, narrow displays and the actual assistive technology being accepted. Record tool/browser versions. Visual inspection alone is not screen-reader acceptance.
- Print an experiment report or save it as PDF. Check that names, figures, charts, counts and provenance are readable and not clipped.
- Keep **performance optimization** separate from **game balance optimization**. Measure wall-clock time and memory on named hardware with fixed objective/policy/seeds/trace settings. Any code speedup must preserve the expected rules and seeded results, unless a deliberate behavior change is documented. Profiling or parallel-worker implementation is developer work.

## 11. What the current UI cannot do yet

Do not spend time searching for these controls: they are roadmap items.

- An arbitrary starting-state fixture editor. Normal-opening manual decisions are available in guided Play.
- A planning/expert policy beyond the six existing policy choices. Tactical is a heuristic, not a planning search; two choices preserve earlier tactical baselines.
- A general six-policy matrix/preset UI or parameter sweeps. Frozen studies already execute their declared objective list across two arms.
- Complete plain-language explanations for every policy decision. Tactical traces already record offered action scores; those are heuristic scores, not proven action values.
- Automatic expert continuations or an independent rules validator. Guided Play now supports saved-choice branches; exact-build replay is repeatability evidence.
- CSV card-exposure reports or causal card-contribution analysis.
- A general card-effect editor, print-and-play generator or portable experiment import/restore UI. Individual human nights already have export/restore.

Use the manual matrix and numerical-variant workflow in this guide. Submit structured evidence and requests for developer-only work. Retention, backup and historic-version replay need explicit handling rather than assumptions.

## 12. Deliver a short decision report and the evidence

Keep one `session-report.md` in your study folder. Notes in the current browser are supplied at experiment creation; maintain later observations in this report rather than assuming saved notes can be edited in the UI.

```markdown
# Study report: [ID and question]

## Resume here
- Last completed step:
- Next action:
- Blocking question, if any:

## Configuration
- Supplied project snapshot / Git status:
- OS / Python / browser:
- Rules version / engine hash / content hash:
- Objective / policy / variant:
- Baseline and candidate experiment IDs:
- Fixed sample sizes and seed blocks:

## Checks performed
- Commands and their saved output files:
- Browser checks:
- Rule cases checked; cases still untested:
- Diagnostics / exclusions:

## Findings
| Candidate | Valid / attempted | Primary / alternative wins | Win rate and interval | Paired change and interval | Pacing/other tradeoff |
|---|---|---|---|---|---|

- Most informative baseline/candidate replay pair:
- Human playtest observations:
- Known uncertainty and rule/policy limitations:

## Recommendation
- Keep baseline / investigate bug / gather more evidence / propose candidate:
- Why this addresses the original design goal:
- Why it might be the wrong change:
- Decision needed from Ryan:

## Evidence index
- Catalog/version records:
- Test logs:
- All attempted variant definitions and JSON exports:
- Relevant replay files, event numbers and screenshots:
- Human playtest records:
```

Before handing it back:

- [ ] Every percentage has a denominator and identifiable configuration.
- [ ] Diagnostics, failed candidates and missing coverage remain visible.
- [ ] Discovery and confirmation evidence are labeled separately.
- [ ] Proposed changes are distinguished from adopted source changes.
- [ ] A new reader can locate and reproduce the key result.
- [ ] Export files and the supplied code snapshot are preserved; ignored `results/` files are included explicitly.
- [ ] The next action and any unresolved question are stated plainly.

**Successful completion of this assignment means Ryan receives trustworthy, reproducible findings and a justified recommendation—not a promise that every optimization opportunity is finished.**
