# Playtest studies and decision investigations

The playtest system now preserves a question, freezes its two runtimes, checks declared rule examples, tracks seed use, and evaluates victory routes separately. Guided Play can branch from a saved decision and attach an observation to the exact moment. These changes implement lessons from Threadbare's tactical repairs, Infinity's shared setup bug, and the ordinary-opening route investigation. The game remains model **1.13.0**; its engine, human adapter and catalog are unchanged.

## Start or return to a study

From the checkout on this Mac:

```sh
./study init --objective OBJ05
```

This creates `study-plan.json` without replacing an existing file. It supplies runtime paths, the two players, focused rule checks, seed blocks, strategy probes and preservation flags. The question and success criteria should describe the intended improvement. The default compares scoring with tactical as a player investigation; it is not a preapproved game redesign. An assistant can prepare the plan from a short spoken request.

Once the plan describes the intended investigation:

```sh
./study create
./study run
```

The first command freezes one candidate and its control. The second verifies the named checks, then executes the declared discovery cells. Repeating it returns the saved report or resumes the existing experiment after interruption. It does not create another independent sample. The latest study is selected automatically; an explicit ID can be supplied when several studies are active.

After discovery passes its declared gates, confirmation is a separate deliberate command:

```sh
./study run --phase confirmation
```

Use `./study` to list studies and `./study show` to inspect the latest plan and reports. `python3 main.py study ...` is the equivalent entry point. The protocol runner requires a source checkout and uses POSIX file locks; browser play and ordinary experiments retain their existing launch paths.

## What the plan enforces

- **Separate study purposes.** A `player_repair` must retain every sampled primary and alternative outcome. A `game_redesign` declares intentional tradeoffs through its acceptance flags and written criteria. Primary final-hash retention, observing both routes and a minimum recovered-loss count are optional explicit gates. Any candidate diagnostic fails the automated gate.
- **Frozen runtimes.** Each arm has a private source, catalog and test snapshot. Different historical runtimes are supported without importing them into the same interpreter. Numerical changes are materialized in that private catalog before both checks and simulation. Hash changes in the frozen plan, source or strategy support stop execution. Original source files are not rewritten.
- **Rules before balance.** A plan names 1–12 exact test functions and their written expectations. The runner executes those focused checks in each arm; whole-suite paths are rejected. Failed checks preserve receipts and stop game execution. Passing establishes those cases, not the independence or completeness of their expectations. A literal setup/zone example is needed to catch bugs shared by multiple implementations.
- **Consumed seeds.** Discovery and confirmation blocks cannot overlap. Confirmation cannot use ranges already recorded as consumed or reserved for that objective. Discovery may reuse consumed data, with that prior use recorded, but cannot consume another study's reserved confirmation. A second check at confirmation catches intervening consumption.
- **One recorded candidate.** An edited candidate requires another study; rejected results remain intact. Reports do not pool development, confirmation, compatibility replays and verification into an independent win-rate estimate.
- **Recovery.** Each completed canonical game and each strategy-probe game is saved. A resumed worker finds its existing cell by its stable identity. A lock inherited by the subprocess prevents another invocation from restarting a worker that is still alive. SQLite holds authoritative receipts and reports; JSON files provide exports.

The per-cell worker timeout is 60 seconds. A timed-out cell preserves its existing experiment and consumed block for resumption. Large campaigns and broader suites remain deliberate operator work. The service has no authority to declare a game fun or accept a redesign on Ryan's behalf.

## Seed history and its limits

The shared registry is `results/playtests.sqlite3`. Import earlier canonical experiment records and exported development attempts with:

```sh
./study import-history results/studies
```

The update imported **593 records** from the available local evidence. Imports are idempotent for the same source/range. Planned saved experiment ranges are conservatively treated as consumed, including unfinished ones. Registered current study folders are skipped to avoid treating their own confirmation jobs as outside contamination.

For a separately inspected block, record the exposure directly:

```sh
./study consume --objective OBJ05 --seed 150000 --games 20 --note "Inspected during developer investigation"
```

That command is an example, not a recommendation to consume those seeds. The registry covers recorded exposures. It cannot detect an unrecorded notebook, informal analysis, or prototype format that the importer does not understand. “Fresh” in a report means unused relative to this registry. Keep the registry with the study folders when backing up. Frozen records retain original absolute paths; automatic relocation of an existing registry is not implemented. Game exports instead start a new registry with conservative seed-history records.

## Repetitive strategy probes

Plans can include three study-only probes:

| Probe | Actual routine |
|---|---|
| `wait` | End the main phase without voluntary actions; compulsory setup, Creep and triggers still resolve. |
| `prepare` | Take an offered free Toy play, then end the turn; other choices use the base scoring behavior. |
| `protect` | Prepare as above, prefer offered Echo Bear for remembrance/exile choices, decline optional Toy sacrifices, and decline Theater's optional payment. |

These are intentionally simple counterfactual subclasses, not new permanent players or expert strategies. Their source is frozen alongside the study, and their results are stored separately from canonical experiment games. They reuse the study's seed block and are not additional independent samples. An optional `reject_sampled_universal_screens` gate rejects a candidate when one probe wins every sampled game; it requires at least twenty discovery seeds. Passing does not rule out other automatic strategies. Candidate probe diagnostics remain visible and fail the automated gate.

## Find what changed

Paired comparisons show the primary/alternative/loss transition counts and the exact seeds that lost a sampled victory route. Candidate diagnostics also appear in preservation flags; they remain excluded from statistical win-rate differences and are never relabeled as game losses.

In an experiment, **Inspect next 10 losses or diagnostics** runs at most ten strict replays. It groups mechanical clues, shows replay failures and supports the next batch. Repeated actions are clues, not proof of an infinite loop. Budget stops, printed losses and runtime errors remain distinct. No category says “unwinnable.”

A paired replay also shows the first recorded event difference from its baseline. That locates a starting point for investigation, not necessarily the cause of the outcome. Changed choices can consume random events differently.

## Explore another legal choice

In guided Play, expand **Explore another choice**, select **Show saved decisions**, choose a decision and create an exploration branch. The new night pauses at the exact original request with the accepted prefix. It copies no later answers, undo revisions or observations. The original night stays unchanged. Continue the branch through ordinary legal buttons and return to the original with the branch banner.

Branch provenance records the parent, decision index, request token and original answer. Export preserves it. When imported, the parent identity is retained as historical provenance rather than linked to a possibly unrelated local save. A branch changes information exposure and is exploratory evidence, not an independent human session or controlled population comparison. It supplies no automatic expert continuation or optimality claim.

## Keep an observation with its context

Expand **Keep a note about this moment**, optionally dictate a short observation, and choose a tag. The system saves the night round, exact pending request or ending hash, and accepted transcript at that point. No note is required. Tags cover interesting choices, confusion, fairness, repetition, recovery and replay preference; replay preference is not automatically scored as positive.

Observations survive later undo because they retain their original transcript, and restore validates each anchor before saving anything. The existing ending reflection remains available. Automated fixtures stay labeled as fixtures; the interface does not invent human feedback or calculate a fun score.

## Verification and evidence

**26 focused cases passed in 6.25 seconds**, followed by one passing HTTP inspection/divergence case after correcting its objective-ID fixture. These selections cover 27 distinct cases and do not constitute a full suite. The targeted receipt is `results/studies/2026-10-18-playtest-system/final-focused-tests.txt`. It covers frozen plans and source, focused-check failures, real candidate catalog materialization, seed reuse, cross-phase gates, resume and live locks, preservation failures hidden by higher aggregate wins, branching, anchored notes across undo/export, bounded inspection, local HTTP origin checks and existing persistence behavior. Initial report-serialization and latest-study lookup failures were corrected; their earlier receipts remain preserved.

A separate workflow smoke study runs an archived **1.12** control and current **1.13** candidate with two games per arm per phase, plus the three probes. Discovery, confirmation and returning the saved report pass. Those eight canonical attempts and twenty-four probe attempts verify the workflow; they are not a balance campaign. The engine, adapter and catalog hashes, and the sixteen existing ordinary-opening transcript endings, are checked separately.

JavaScript syntax and static element references are checked. Browser rendering, actual voice/device operation and human feedback remain unverified. No listening server, full test suite, deployment or Git publication is part of this update. Remaining opportunities include public-information planning search, stronger scenario-specific exploit probes, principled state-cycle analysis and richer decision/pacing measures without a synthetic enjoyment score.
