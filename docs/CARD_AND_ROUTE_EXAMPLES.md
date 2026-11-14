# Card and victory examples — current routes in model 1.13.0

These expectations are tied to the printed designs and the explicit rules ledger. The cases declare positions and literal expected results, then use real legal plays/payments. They are independent examples rather than values calculated from the effect handler. They are not exhaustive branch coverage, human approval, or proof of naturally dealt strategy viability.

All 31 designs have representative behavior and literal paid-cost cases. Thirty card definitions retain their 1.10 content; Last Thread's 1.12 recovery case replaces its former duplicate sacrifice reward. Scenario discounts and additional costs still apply in their own examples. Shared protection, Flashback, optional-choice and timing cases live alongside these examples. Both current Loop routes use normal openings; the two old Loop fixtures remain explicit legacy cases with fully frozen catalogs.

## The 31 designs

| Design | Declared situation and action | Expected result |
|---|---|---|
| TCTOY001 — Toy Cow With Bell That Never Rings | Cow starts in hand. Play it, let it leave, then reanimate it with Plushcaller. | Spirits 1 → 2 → 4; the reanimated non-FM Cow is exile-marked. |
| TCTOY002 — Ghost Doll With Hollow Eyes | Ghost leaves play; then the remembered physical Ghost would move discard → exile. | Its departure creates a Spirit. The remembered copy returns to hand instead of exile; an ordinary copy still exiles. |
| TCTOY003 — Plushcaller of Lost Things | Plushcaller recovers a declared Toy, with and without that Toy being First Memory. | Ordinary target is exile-marked; First Memory is not. Delayed Memory arrives only at end step with continuous presence. |
| TCTOY004 — Feeding Chair With Too Many Teeth | Pay tap + another Toy, then repeat on later turns until three feeding counters. | FM payment creates 1 Memory; a tapped Chair cannot activate again. At three counters the Chair leaves and creates 3 Spirits. |
| TCTOY005 — Dirge Bear Who Hums At Midnight | Another remembered Toy leaves and returns from discard; finally Dirge itself leaves. | The FM departure adds 2 mana and its return draws 2. Dirge does not pay mana for its own departure. |
| TCTOY006 — Echo Bear Who Remembers Your Name | Echo Bear enters with First Memory discarded; it is then asked to leave twice. | Accept the optional return to hand. First leave prevention creates Memory and keeps Bear; the next departure that turn succeeds. Human decline cases are separately covered. |
| TCTOY007 — Quilt-Scrap Tower That Sways When You Sleep | Tap Tower at zero ordinary mana, then offer a 1-cost Spell and a 1-cost Toy. | Gain 1 restricted mana. It cannot pay the Spell; it pays the Toy and clears. No current FM Toy has a mana-cost ability, so that clause lacks a real-card example. |
| TCTOY008 — Brush Scout From Under The Bed | Obtain First Memory from discard or through the permitted deck search. | Accept the offered free play. The Toy reaches play through hand/deck and adds no discard-to-play reanimation credit. |
| TCTOY009 — Stitched Keeper of Discarded Dreams | In Loop, Keeper remembers itself, pays its tap/sacrifice, then returns; another Toy is Flashback-played. | Keeper returns to hand and creates 2 Memory including Loop remembrance. Its later presence rewards a discard play with 1 Spirit. |
| TCTOY010 — Beloved Friend Who Died For You | Beloved enters protecting a remembered Cow; Cow is asked to leave by effect. | Friend is sacrificed instead; Cow stays, with 2 Spirits and 2 Memory created. Cost payments cannot be waived by protection. |
| TCTOY011 — The Whispering Doll | Script each die result, and separately make FM Doll roll 6 then 2. | The six printed branches resolve. FM accepts only the second result: 2 Spirits, no extra turn from the rejected 6. |
| TCTOY012 — The Midnight Animator | Script 2, 4 and 6; separately inspect the human modifier prompt. | Animate Toys for tap-to-Spirit; return FM from exile; or sacrifice a random Toy and gain 2 Memory. Human sees the die before accepting +1. |
| TCTOY013 — Shadow Puppet From The Night Lamp | Play Puppet, tap its replacement, then sacrifice it to cancel a Creep. | Queue one skip, turn 3 prospective Spirits into 3 Memory, queue another skip, and consume one on an active Creep. |
| TCRIT001 — Recurring Cuddles That Leave Bruises | Pay a Toy to Cuddles and reanimate the remembered target; recast the bounced Ritual. | Ritual returns to hand, FM returns to play, +1 Memory. Recasting does not refresh the same physical ability that turn. |
| TCRIT002 — Survival of the Cuddliest (Softest Die) | Pay a held Toy with ten cards left in deck; search for a specified permitted Toy. | Discard payment actually leaves hand, selected Toy is obtained, deck has nine, +1 Memory. |
| TCRIT003 — Midnight Offering of Thread and Buttons | In active Creep round four, sacrifice FM controlled for three turns. | Generate 6 effect mana, gain 1 age-based Memory, and resolve an additional Creep. |
| TCRIT004 — Memory Loop of Scratched Records | Play Memory Loop, then pay its every-other-turn offer with a different return target. | Initial FM comes to hand. No offer on turn two; turn three sacrifices one Toy, returns a different Toy and advances effective Creep by one. |
| TCRIT005 — Cradle Song That Never Resolves | Pay exactly 1 mana and tap an untapped First Memory. | Spend the mana, tap FM, create 2 Spirits, inspect the top card without removing it. |
| TCRIT006 — Dreamcatcher With Nightmares Trapped Inside | Exile known deck top at end step, then use Dreamcatcher next turn. | Its exile is face-down and source-bound. Activation reveals/plays its card free, then sacrifices a Toy; the ability is used for that turn. |
| TCRIT007 — Theater of Forgotten Birthday Parties | Sacrifice a Toy with exactly 1 mana and Theater present; later begin with FM in play. | Pay to put the sacrificed Toy on deck top. Beginning trigger creates 1 Memory. Human/policy may decline this payment. |
| TCSPL001 — Echoes of Bedtime Stories Never Finished | Pay Echoes with FM in play and a sufficient deck. | Draw 3, then Browse 2; Browse does not remove another card. |
| TCSPL002 — Stuffing Burst From Ripped Seams | Pay 3 mana and a remembered Toy as the additional cost. | Toy really leaves; draw 3, create 2 Spirits, delay effective Creep by one. |
| TCSPL003 — Fluffstorm of Forgotten Names | With two old Spirits and FM present, cast Fluffstorm, both with and without a tapped Puppet. | Normally create/empower one new Spirit. Under replacement create Memory and empower no old Spirit. Preserve earlier valid empowerment; do not carry creation credit across casts. |
| TCSPL004 — Whisper of the Wisp That Used To Be You | Return discarded FM with Wisp before and after Creep has begun. | Return through hand and create 1 Memory; after Creep, accepting the free play puts FM in play with zero reanimation credit. |
| TCSPL005 — Memory's Last Echo | Reveal six including a specified Toy and accept its free play. | Chosen Toy reaches play; the other five go to the bottom. Human decline and bottom-order branches have separate guided-play cases. |
| TCSPL006 — Nightlight Glimmer In Empty Rooms | Cast Nightlight, sacrifice an ordinary Toy then FM, and test another sacrifice after end step. | Draw 1; ordinary sacrifice creates a Spirit, FM sacrifice creates Memory instead; the temporary reward expires. |
| TCSPL007 — Last Thread Clinging To Your Finger | Pay one mana with FM discarded; separately decline the return and compare a sacrifice-ready position against Nightlight. | Draw one; optionally recover only the remembered physical Toy to hand, with no free play or reanimation credit. No temporary sacrifice reward. Decline preserves the discard target; human can save/resume at that choice. |
| TCSPL008 — Arms That No Longer Hold | Choose the draw mode with FM controlled for three turns. | Sacrifice FM and draw 4 (age three plus FM bonus). Guided-play cases additionally exercise mode selection; all age/exile boundary combinations remain open. |
| TCSPL009 — Laughter Preserved In Amber | Convert 2 Memory with FM discarded. | Spend 2, create 2 Spirits, draw 2 and accept FM to hand. Human 0/2/all amounts and optional FM return have separate cases. |
| TCSPL010 — Last Goodbye Squeezing Tight | Transform FM before an active phased Creep. | FM returns through hand; create 3 Spirits and 2 Memory. The next Creep cannot take Spirits and consumes that protection. |
| TCSPL011 — The Moment Before Falling Asleep | Choose the FM-to-top mode with FM discarded. | The remembered physical Toy is first in the deck. Guided-play cases also exercise face-down exile and next-Creep replacement. |

Exact case names are in `results/studies/2026-10-18-card-conformance/card-example-matrix.json` and [the card fixtures](../tests_workbench/test_card_examples.py). The literal base-cost vector is in the same test file. Shared guided-play branch examples remain in [the human tests](../tests_workbench/test_play.py).

## The sixteen victory checks

All sixteen current routes now have complete ordinary-opening guided-choice transcripts. The examples use the printed setup, normal resources and actual legal decisions, with no supplied zones, goal counters, chosen die results or future-randomness inspection. They are automated recipes, not human play observations or estimates of how often a route is available. Several routes share a seed; they are not sixteen independent observations.

| Route | Seed | Night round | Accepted choices |
|---|---:|---:|---:|
| OBJ01-alternative | 135004 | 2 | 7 |
| OBJ01-primary | 135000 | 3 | 9 |
| OBJ02-alternative | 135000 | 6 | 31 |
| OBJ02-primary | 135008 | 5 | 42 |
| OBJ03-alternative | 135006 | 4 | 26 |
| OBJ03-primary | 135000 | 4 | 25 |
| OBJ04-alternative | 98005 | 5 | 25 |
| OBJ04-primary | 98003 | 5 | 28 |
| OBJ05-alternative | 135000 | 3 | 36 |
| OBJ05-primary | 135000 | 6 | 55 |
| OBJ06-alternative | 135000 | 2 | 23 |
| OBJ06-primary | 135002 | 2 | 46 |
| OBJ07-alternative | 133003 | 15 | 41 |
| OBJ07-primary | 133000 | 12 | 52 |
| OBJ08-alternative | 135000 | 6 | 79 |
| OBJ08-primary | 135001 | 4 | 34 |

The twelve new examples pass exact ending restore and cold reopening at a real pending choice, followed by the original accepted continuation. Both Loop and both Infinity transcripts also restore under the unchanged current runtime and retain their earlier recovery checks. The recipe source, attempts, original requests, complete sessions and traces are preserved in [the ordinary-opening study](ORDINARY_OPENINGS_2026-10-18.md).

Literal checks verify each route's relevant counters. They distinguish created Spirits from Spirits controlled, three physical First Memory reanimations from returning it through hand, lifetime spell designs from same-turn designs, and spent Memory from remaining Memory. Both Wild Night routes actually establish First Memory through ordinary play. The Storm primary has five earlier non-Toy casts before Fluffstorm; no extra mana or hand is supplied.

The fourteen current controlled-position examples remain as supplementary mechanics checks, with keys ending in `-controlled`. Two historical Loop examples retain explicit legacy keys and frozen catalogs. They are separate from the sixteen current ordinary routes. Executable cases are in [the route fixtures](../tests_workbench/test_route_examples.py); the new matrix and all 32 witnesses are in `results/studies/2026-10-18-ordinary-openings/current-route-witnesses/` and `current-route-matrix.json`. Earlier matrices remain frozen with their original scopes.

## What remains unresolved

- Both current Loop routes have ordinary-opening examples. Strong assembled Keeper/Dirge loops still win early, and Cuddles remains prominent in simulated primary wins. Whether the new opening offers rewarding variety needs actual play; the old six-design fixture remains historical mechanics evidence.
- Nightlight now supplies sacrifice resources while Last Thread optionally recovers First Memory. The explicit positions demonstrate different useful roles, but actual clarity and preference need human play. The card change has recorded scenario/policy tradeoffs; it is not a universal win-rate improvement.
- Memory Anchor still has an unsupported note in Threadbare and no complete generic cost/timing specification. No Anchor action is available. It needs an explicit design resolution.
- Infinity now has ordinary-opening wins, a printed loss, and interrupted Last Stitch/Creep examples. The sampled automatic recipes are no longer guaranteed, but other repetitive strategies and actual fairness still need review. A fixed continuation's counterfactual loss is not proof of an unavoidable loss.
- Not every optional, empty-target, replacement-order or age-boundary combination is independently covered. The registered handlers and these representative examples are not exhaustive conformance.
- All sixteen routes are reachable in selected ordinary-opening examples; route frequency, human discoverability and resistance to repetitive strategies remain open. One basic Choir recipe reaches an action budget by repeatedly farming Keeper; that diagnostic remains visible.
- Browser/device acceptance and actual observations of clarity, tension, rewarding losses and replay preference remain open.

For the correction, regression checks, runtime identities and recovery, see [this conformance round](CONFORMANCE_ROUND_2026-10-18.md) and [game completion evidence](GAME_COMPLETION.md).
