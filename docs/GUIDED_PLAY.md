# Play a night locally

The game now has a guided Play page. You choose the actions and optional effects; the engine handles setup, shuffling, costs, triggers, counters, draws and Nightfall. This is a playable rules prototype, not a claim of finished game balance or human accessibility acceptance.

## Start and return

From the project folder on macOS/Linux:

```sh
./play
```

Open **http://127.0.0.1:8765/play**. The command starts the local server and prints the address; it does not open a browser automatically. Keep that terminal open. Ctrl+C stops it safely between requests. On Windows, or without the short launcher, use:

```sh
python3 main.py play
```

On Windows use `py main.py play`. If 8765 is occupied, `./play --port 8766` uses **http://127.0.0.1:8766/play**. If a workbench process was started before this update, stop it with Ctrl+C and restart once to load the new Play routes. After that, its **Play a night** link works; do not start another server against the same database. The existing `serve` command still opens the experiment workbench.

1. Choose a night and press **Start a new night**. First Night is a short starting point. A new night keeps every old save.
2. Read the two goals and current resources. Only legal actions appear. A play's mana cost and every ability payment are named before you choose.
3. Use the buttons to play a card, activate an ability, choose a target, resolve an optional effect or end the turn. First Memory follows the same physical Toy through zone changes. Each card includes its printed rules and effect details.
4. Wait for **Saved locally** after a choice. Close the tab whenever you need. Returning to `/play` restores the selected night, or the latest night when no browser preference is available. **Saved nights → Return to selected night** also works.
5. At an ending, the page identifies the route, shows both goals and counters, and offers one optional observation. A short dictated note is enough. A safety-limit or engine stop is explicitly distinguished from a Nightfall loss.

The page uses large text, native buttons/selects, visible focus, no animation requirement, and a skip link to the pending choice. These are implementation provisions. Ryan's actual voice, screen-reader, zoom, narrow-display and fatigue workflow still needs acceptance testing.

## Recover a mistake or keep a backup

**Undo last choice** returns one decision, including a choice inside a resolving effect. Removed decisions stay in the export's revision history. Undo is for casual play and recovery: previously revealed information is not forgotten, so this is not an independent balance trial.

**Export this night** or **Export selected save** downloads the versioned catalog, seed, accepted decisions, removed decisions, optional observation and current public view. **Restore an exported night** checks the transcript against the exact engine, human adapter and content, then creates another save. It never overwrites the original. The local upload limit is 5 MB.

An export from an older build is still available even when this build cannot resume it. Keep that export with its original source/runtime; do not edit hashes to make it pass. Changed engine/adapter versions, catalog corruption, illegal responses and stale browser requests are rejected without replacing the last good transcript. There is no automatic migration of old nights.

Play records live in the `play_sessions` table of the existing database, normally `results/workbench.sqlite3`. They are separate from AI experiment rows. Use one server process per database. To back up the complete notebook and plays, stop the server cleanly and copy the database. Exports provide individual-night recovery.

## What the human controls

The human adapter supplies card targets, action/payment choices, optional effects, Creep's discard-or-Spirit decision, both modal spell branches, Browse order, six-card reveal/bottom order, the amount of Memory converted, and the Animator's optional modifier after showing the actual die roll. Echo Bear's and Laughter's printed optional First Memory returns can be declined; the simulated policies previously accepted them automatically. A forced single target or single paid action after an accepted free-play offer needs no extra click.

Deck order is not displayed. Search and reveal effects expose only their authorized candidates/cards. Face-down exile hides names, types, costs and rules until a rule reveals or plays the card. An exported seed/transcript is inspectable data, not an anti-cheating mechanism.

Manual actions use the existing `legal_actions` and `apply` path. The adapter handles human choices inside effects where the base simulation previously chose internally. It replays the transcript from setup and stops at the next unanswered choice, so it can resume inside a compound effect without serializing a half-mutated engine. There is no Python pickle or executable save format.

## Playing the current Loop opening

Loop starts with **Memory Loop in play**. Choose First Memory from the Toys offered in your visible opening hand. If no Toy was dealt, you keep that hand and find the first Toy from the deck. After choosing and refilling, Memory Loop recovers First Memory: setup leaves six hand cards and one Memory. The normal first-turn draw makes seven before your first main action.

You can win by returning the **same physical Toy to play three times after it leaves**, or by recovering **three different Toy designs from discard to hand**. Initial entrance is not a loop. First Memory's setup recovery already supplies the first hand-recovery design. A Toy returning directly to play adds no hand-recovery design.

Each visible Toy shows its own loop counter and whether its design has counted toward hand recovery. Preparing a different Toy in discard before Memory Loop's next offer can support the alternative; replaying one useful Toy can support the primary. Nightfall is **round six**. Creep normally begins at effective round four, and using Memory Loop's sacrifice/return trade advances that pressure. You do not receive guaranteed Cuddles or Dirge. Strong combinations can still win early when assembled.

Both current routes have complete automated examples from ordinary openings, with cold reopen and exact export/restore. One scripted example also recovers after skipping the second main phase. These establish legal routes and recovery behavior, not human enjoyment or forgiveness of every mistake. See [the Loop review](LOOP_OPENING_REVIEW_2026-10-18.md).

## Nightlight and Last Thread now have different jobs

**Nightlight** draws a card and rewards Toy sacrifices for the rest of that turn. **Last Thread** draws a card and offers to return First Memory from discard to hand. Both cost one mana, and normal scenario draw limits still apply. Last Thread no longer gives the temporary sacrifice reward.

You can decline Last Thread's return if you want First Memory to stay available for reanimation. Returning it to hand is not a reanimation and does not play it for free. If you later play it, pay the normal cost or use your available free Toy play. Loop still applies its normal hand-recovery credit and First Memory reward. The offered choice can be saved, cold-reopened and exported/restored like other decisions. [The role study](LAST_THREAD_ROLE_2026-10-18.md) records automated accept/decline examples; it does not contain actual human preference feedback.

## Infinity's last chance

Choose First Memory from the Toys in the visible group of three. Groups with no Toy are skipped; after choosing, the remaining deck is shuffled. First Memory starts in hand. Memory Loop is also in the starting hand, and the first-turn Dirge search remains available when a deck copy exists.

From effective round six, Creep mills two and asks you to exile a Toy you control. That exile does not itself count toward the sacrifice goal. Printed protection and Creep skips still work.

When the deck first empties, the page shows a fixed deadline: finish by the end of that night round plus three. For example, exhaustion in round nine gives a deadline at the end of twelve. Refilling does not reset it. Earned extra turns still finish before that night round ends.

After unravelling begins, **Last Stitch** can spend **two Memory once per night** to recover a Toy or Ritual from discard to hand. The legal button names the target and cost. This does not play the card, provide a free play or count as reanimation. Choose the missing piece your plan needs; recovering one Toy may have different consequences from recovering a Toy that can bring others back. The page tracks whether the recovery has been used.

Either goal can win before the deadline. Otherwise the ending says the night unravelled. This is a game loss, distinct from a software-limit stop. Both routes and the loss have complete automated normal-opening examples, with cold reopen and recovery inside the new choices. These examples are not actual human feedback. See [the Infinity review](INFINITY_ENDING_2026-10-18.md).

## Current build and old saves — model 1.13.0

The current prototype includes the 1.13 Infinity ending/recovery rules and all earlier retained revisions. The engine, catalog and guided view are versioned together; older nights still require their archived build. Start a new night to use these rules. Export of an older save remains available. Do not change stored versions/hashes to force a night into another build. [The Infinity review](INFINITY_ENDING_2026-10-18.md) preserves current examples and the exact 1.12 control; [the role study](LAST_THREAD_ROLE_2026-10-18.md), [Loop review](LOOP_OPENING_REVIEW_2026-10-18.md) and [conformance round](CONFORMANCE_ROUND_2026-10-18.md) retain their earlier evidence scopes.

## Historical delivery evidence — model 1.9.0, October 18, 2026

**Model 1.9.0's simulation engine and content are unchanged.** Human sessions also record a separate adapter SHA-256, so changes to the new human layer cannot silently substitute a newer decision implementation.

**40 unique focused checks passed:** 38 in the final guided-play/persistence selection, plus two launcher-route cases after adding the short command. Coverage includes all eight setups and completed scripted sessions without AI decision fallback; a primary win; a different scenario's alternative win; a Nightfall loss; an unlimited scenario's correctly labeled safety stop; cold reopen and export/restore inside a reanimation choice; undo; stale/illegal input; exact-version protection; revealed/hidden information; modal and Creep choices; Memory amounts; optional returns; die modifiers; bottom ordering; HTTP origin checks; and preservation of existing experiment routes.

The actual HTTP handler was exercised through in-memory request/response streams. It did not open a listening socket. JavaScript syntax, HTML IDs/labels and script element references were checked. **No browser rendering, actual voice/device interaction, human session or enjoyment observation has been verified.** The optional observation field has not been filled with invented human feedback.

Three persistent automated witnesses record a Loop primary in round three (12 accepted decisions), a Choir alternative at the end of round four (11), and a First Night loss in round four (6). A paused reanimation request matched exactly after cold reopen and JSON restore. These demonstrate routes and recovery, not fun or independent conformance of every card and all sixteen victory paths.

Evidence: `results/studies/2026-10-18-guided-play/`, including `witness-summary.json`, exported nights, the witness database, test receipts and source archive. The portable ZIP is `results/studies/2026-10-18-guided-play-round.zip`. `results/` is Git-ignored; include the ZIP explicitly in a handoff.

The overall goal remains open. Representative examples cover all 31 designs, and all sixteen current routes now have complete ordinary-opening scripted sessions with exact restore. These are selected examples, not human feedback or route-frequency estimates; see [the ordinary-opening study](ORDINARY_OPENINGS_2026-10-18.md). Remaining branches, unresolved interpretations, browser/device checks and actual observations of clarity, tension, rewarding losses and replay preference remain. See [game completion evidence](GAME_COMPLETION.md); earlier rejected prototypes remain historical evidence.


## Branches and observations during play

Expand **Explore another choice**, show the saved decisions, select one and create an exploration branch. It pauses at the same legal request in another saved night; the original stays intact. Return through the branch banner. Branches preserve an accepted prefix and record their origin, rather than copying later answers or claiming independent playtest evidence.

Use **Keep a note about this moment** to dictate an optional observation and choose a tag. The exact moment and accepted transcript are retained even if you later undo. Export/restore carries and checks those anchors. These controls and the frozen-study protocol are described in [the playtest-system guide](PLAYTEST_SYSTEM.md). Actual browser/voice/device acceptance remains open.
