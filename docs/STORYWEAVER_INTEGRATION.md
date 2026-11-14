# Storyweaver app integration — 2026-10-18

Ryan selected app integration first: Terrors is available within Storyweaver
while its runtime, saves and study records remain in this checkout. This is
local personal-tool work. No repository-history merge, data relocation,
provider call, publication or game-rule change is part of it.

## Monte Carlo for Storyweaver games — 2026-10-19

Ryan selected bringing the updated experiment and study workflow to saved
Storyweaver games, starting with one checked game. Storyweaver now has a
separate **Monte Carlo** navigation entry, saved-game and draft-preview links,
and an explicit **Add checked Grove example** action. That action creates a
separate saved fixture; it never changes a personal game automatically.

The app now supplies durable experiments, automatic per-game checkpoints,
explicit pause/resume after interruption, strict seed replay, bounded failure
inspection, matched-seed comparisons with per-seed regressions, and two-arm
frozen studies. Study creation captures both arms, a question, criteria,
settings, literal model checks and acceptance gates. Discovery and confirmation
reserve distinct seed blocks. Confirmation requires discovery to pass and
checks for later exposure again. Earlier inspections can be declared in the
app. A zero-hand-action waiting probe is recorded separately on the same
seeds; it is not an independent sample or exhaustive exploit screen.

This is a connection to Storyweaver's current **survival model**. Its engine
uses damage to reduce incoming pressure, armor to restore the first resource,
and a configured turn limit for survival. Card costs, arbitrary card/objective
prose, custom stats and deck-empty loss prose are not executable rules in this
model. Unsupported stats are rejected explicitly, including the current demo
generator's resolve/momentum/shield fields. The checked Grove fixture proves
the connection without pretending those semantics exist. The literal checks
document setup, unpaid printed costs, movement, damage/armor and endings.
They do not certify a generated game's prose or human experience.

Storyweaver stores this workflow under `projects/.montecarlo/`, with one SQLite
database, captured sources/GDS data and relative snapshot references. It shares
the app's existing serial worker. The existing engine and GDS files retain
their exact previous bytes. Terrors keeps its own runtime and original record
locations above. No new third-party dependency or provider call is required.

Evidence exports contain the matching model, schemas, game data, recorded
Python/dependency versions and standalone strict replay. Study exports also
preserve both captured arms and the protocol source. Environment or protocol
drift stops execution; intact old evidence stays exportable. Storyweaver
backup now includes its Monte Carlo database, snapshots and seed ledger under
the same exclusive locks. This does not replace the separate Terrors backup.

Sixteen new focused checks and seven selected existing checks passed. The
Terrors navigation case was initially skipped without its fixture source;
it passed when rerun with that source configured. JavaScript syntax and
undefined/unused Python-name checks passed. A separate installed-copy smoke
used temporary saved Grove data: one game checkpoint survived app restart,
the same experiment resumed to three games, a two-seed-per-phase study ran
eight canonical attempts and eight separate waiting attempts, and an extracted
experiment ZIP reproduced its exact first recorded result. The study compared
the same model to prove transport and protocol behavior; its small blocks and
disabled optional waiting gate were declared before freezing. It supplies no
game-improvement or independent balance claim.

At initial implementation the new Monte Carlo pages had not had a browser pass.
The later authorized check and copied example are recorded below. All checks used
temporary saves, and no personal save or original game definition was changed.
No full suite, long campaign, live provider, Git publication or deployment ran.
Receipts and extracted-runtime evidence are under
`results/integrations/storyweaver-montecarlo-2026-10-19/`; the user guide is
`../storyweaver/docs/MONTE_CARLO.md`.

### Focused browser check and copied tuned example · 2026-10-19

Ryan authorized a focused browser check with temporary saves and asked for the
tuned Terrors game to be copied over as the example. **Monte Carlo → Open
tuned Terrors example** now opens a self-contained 1.13.0 copy in Storyweaver,
including 31 designs, 40 physical copies, eight scenarios, sixteen victory
routes, the matching source/assets and sixteen automated ordinary-opening
route examples. Its pinned export manifest covers 107 files. The copied game
uses its native engine; the Grove/GDS survival model stays separate.

The copy is `../storyweaver/examples/Tuckd-In-Terrors-1.13.0/`, with its own
Python import namespace and records under Storyweaver's
`projects/.terrors-example/`. The original Terrors entry retains this checkout
and its existing saves. Opening the copy works without the sibling checkout.
The export's 600 prior seed records are retained conservatively as consumed;
separate compatibility declarations cover subsequent tests and browser checks.
Example experiments record planned seed use and reject reserved confirmation.
The new **Freeze recovery study** action saves a two-seed-per-phase unchanged
control/candidate fixture before execution; it does not claim an improvement.
Storyweaver backup includes the example's records and snapshots. Native study
paths retain their existing absolute-path recovery limitation.

Nine focused source cases passed. The browser then exercised the installed app
using a disposable workspace and isolated contexts:

- Grove and native Terrors experiments were saved through browser forms,
  paused while queued, then reached a forced one-game checkpoint using existing
  store budget/progress hooks. A process restart and new browser context with
  empty local/session storage restored each specific ID at one of three games.
  Explicit Resume completed each run; its original first result stayed exact.
- Grove's frozen study resumed its same first cell after restart, preserving
  the first game and plan. Both phases passed their declared gates; eight cells
  were recorded and the existing first cell retained its identity. Its twelve canonical games and twelve
  waiting-probe games are separate workflow fixtures.
- The native Terrors plan was frozen through the browser, restored after
  restart before execution, then completed both phases with eight canonical
  attempts and no probes. Confirmation appeared only after discovery passed.
  Both players used the unchanged scoring policy; this is a recovery check.
- Browser replay verified both saved experiments. The browser-created Grove
  evidence ZIP was also extracted outside both checkouts and strictly replayed.
- Both study views fit at 720 pixels with reduced motion enabled and visible
  keyboard focus. The checked native requests/assets returned 200/304 and the
  console checks were clear. The GDS report order was corrected to discovery
  then confirmation and rechecked after app restart.

All temporary app saves were removed, test tabs closed and the loopback server
stopped. Original game bytes, catalog data and personal saves were unchanged.
No provider calls, full suite, long campaign or Git publication ran. Seven compatibility
exposure blocks are recorded in this checkout's seed ledger and shipped with
the copied example for future workspaces. The original frozen studies were
not migrated or replayed. The evidence, archives and checkpoint comparisons
are in `results/integrations/storyweaver-montecarlo-browser-2026-10-19/`.

## Use and return

Start the sibling app with `../storyweaver/sw` or its existing
`Storyweaver.command`. Choose **Terrors** in the navigation, Workbench or Saved
games. The entry page provides:

- Play/resume, with links to specific saved nights and individual save exports.
- The existing experiment notebook, card library, comparisons and strict replays.
- Existing frozen studies, their plans, phase sizes, reports and failures.
- Explicit run/resume controls for discovery and confirmation, retaining the
  original study identity and gates. Completed phases return their stored report.
- A downloadable playable-game ZIP generated by the game's existing exporter.

Play keeps the current legal-choice interface, automatic saves, undo, exact-build
restore, saved-choice branches and moment observations. Return links lead back
to Storyweaver and the study list. A deep link selects its specific night or
experiment even if browser recovery storage is unavailable.

Opening a page does not start an experiment, a study or an AI request.
Experiments and study submissions use Storyweaver's existing serial worker.
The native study runner retains its bounded subprocesses and frozen-source
checks. An app restart pauses unfinished experiments and marks unfinished
study submissions interrupted; execution waits for an explicit resume.
Duplicate pending study submissions return the existing action. New questions
still use the established study-plan workflow.

## Runtime and records

Storyweaver loads the current sibling runtime. Its Flask adapter invokes the
native Terrors HTTP routes in-process and adjusts delivered asset URLs, save
tokens and return navigation. Source assets are not rewritten. The game engine,
human-play adapter, catalog and saved manifests keep their original bytes and
checksums. The runtime remains model **1.13.0**.

These original locations remain authoritative:

- `results/workbench.sqlite3`: nights, observations, branches and experiments.
  An additive `storyweaver_study_actions` table records app submissions and
  recovery; it does not replace frozen plans or experiment identities.
- `results/playtests.sqlite3`: studies and consumed/reserved seeds.
- The study folders and frozen runtimes at the paths recorded in that registry.

`web.py` adds a portable exclusive serving lock, taken by both launch paths
before interrupted-job recovery. Stop any older standalone server once before
switching to Storyweaver; an already-running old process cannot acquire a newly
added lock retroactively. A busy or missing runtime shows a recovery message.
Storyweaver's story workflow stays available. The `./play` and `./study`
commands remain usable.

`STORYWEAVER_TERRORS_ROOT` selects another checkout when needed.
`STORYWEAVER_TERRORS_DATABASE` and `STORYWEAVER_TERRORS_REGISTRY` optionally
select absolute data paths. Changing the registry path does not relocate its
frozen study folders. Do not rewrite stored hashes or paths to make an old
night or study appear current.

Storyweaver's `./sw backup` continues to cover its own `projects/` workspace.
Back up this game's `results/` and its referenced study folders too. The
playable-game ZIP includes its runtime, catalog, tools and automated examples;
it is separate from personal night exports and full study backups.

## Focused verification and limits

Seventeen selected Storyweaver cases passed across the initial run and one
resumption-fixture correction/recheck. Six selected Terrors cases passed.
The initial failure was a direct Python tuple versus JSON-array comparison;
normalizing the comparison passed without changing the runtime. Receipts stay
under `results/integrations/storyweaver-2026-10-18/`.

Coverage includes same-choice persistence across a host switch; legal answers,
stale-answer rejection, undo, branches, observations and export/restore;
prefixed native assets and JavaScript syntax; CSRF, host and origin boundaries;
missing/busy runtimes; one shared background worker; study submission
deduplication and explicit interrupted-work recovery; unchanged frozen-source
rejection; existing draft/job/navigation behavior; and standalone lock release.

A temporary two-arm study ran one game per arm per phase (four canonical
attempts, no probes) and returned its same stored reports. This is workflow
evidence, not a balance campaign. No personal save database was tested or
rewritten. Copies of documented automated fixtures were used for export checks.

The known OBJ03 fixture seeds `0`, `10`, `400000` and `400010` are recorded as
consumed compatibility exposures in the original seed registry, under
`compatibility:storyweaver-integration-2026-10-18`. None overlaps a reserved
confirmation block. This metadata prevents treating these checks as fresh
future confirmation or independent balance samples. The receipt is
`compatibility-exposures.json`.

The game ZIP was extracted outside both checkouts, every manifest file hash
was checked, and the extracted runtime restored selected ordinary-opening
Loop primary and Infinity alternative witnesses to their recorded endings.
All sixteen current automated route examples were included. This is selected
runtime/export compatibility, not new independent route-frequency evidence.

After installation, a separate Flask test-client check used only temporary
databases. Seven installed routes returned successfully, the default sibling
runtime resolved correctly, and an exact pending choice survived an app
restart. No listening server or browser was opened.

The prior Terrors source runtime is archived in `runtime-before.zip` in the
receipt folder. The previous versions of the seven changed Storyweaver files
are retained in `storyweaver-files-before.zip`. Unrelated working-tree changes
remain in place. No staging, commit, push, deployment, provider request, full
suite, long campaign or human accessibility/enjoyment acceptance was performed.

## Authorized focused browser check — 2026-10-18

Ryan subsequently authorized one focused browser pass of Terrors inside
Storyweaver, using temporary saves. Chromium opened the installed Storyweaver
app on an isolated loopback port. Storyweaver projects, its database, Terrors
saves and the study registry all used a dedicated temporary folder. AI settings
were absent and no generation, experiment or study job was started.

The pass entered Terrors through Storyweaver's navigation, started one Choir
night, and saved two choices. It paused inside Beloved Friend's effect at
**Choose another Toy to protect**, with Ghost Doll and First Memory as the
available targets. The following passed:

- Reload returned the same prompt, targets, seed, resources, hand, board and
  two-decision save status.
- After closing the tab and stopping/restarting the server, a new isolated
  browser context had no local or session storage. The saved-night link still
  reopened the same state. The original saved payload hash matched exactly.
- Another choice saved after restart, confirming the browser's new request
  token worked. Undo returned the exact prior two-choice state and retained
  the replaced continuation in one undo revision.
- The decision layout stayed inside the page at 1440px and 720px widths. Both
  choice buttons measured 57px high at 720px, and Tab reached the first choice
  with a visible 3px focus outline. This is a limited fixture check, not actual
  voice-control or screen-reader acceptance.

No functional failure was observed. The initial Storyweaver page requested a
missing `/favicon.ico` and received 404; that cosmetic issue was left unchanged.
The resumed browser reported no console warnings or errors, and all of its
game scripts, styles, catalog/save reads, answer and undo requests succeeded.
No application code change was needed.

Receipts, visible-state comparisons, the unchanged screenshot and an explicitly
automated night fixture are under
`results/integrations/storyweaver-2026-10-18/browser/`. Personal gameplay database
files and the protected game source/content matched their pre-check hashes.
The temporary server was stopped, both test tabs were closed and the temporary
saves were removed. The inspected seed `5071867718544690` is recorded as consumed
compatibility evidence under `compatibility:storyweaver-browser-2026-10-18`;
it conflicts with no reserved confirmation block.

This verifies the selected browser recovery path for one scenario and one
unfinished effect. Other scenarios, actual voice/device and fatigue use,
human enjoyment and replay preference retain their separate acceptance gates.
