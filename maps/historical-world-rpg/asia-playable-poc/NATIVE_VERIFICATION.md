# Developer runbook: native Reforged acceptance

**Status: not run.** This is for whoever validates the build, not a playtest
assignment for the player. Use a licensed, authorized Reforged client and
one exact private candidate. Never put a map, save, replay, screenshot
with account details, or original script on the public branch.

Record the Reforged build, game mode, locale, candidate SHA-256 and source
revision, base SHA-256, start settings, elapsed active play, and a private
evidence reference for each run. Hash the file actually installed in the
client before testing. If the client cannot open the exact candidate as a
normal custom game, stop there and capture that failure; static compilation
cannot replace this check.

## Run 1: original opening, visible controls and meaningful resume

The previous handoff darkened the map and blocked selection without a
visible interactive view. Reproducing and clearing that specific failure in
Reforged would establish client behavior; an offline test cannot do so.
The owner subsequently waived native execution as a handoff requirement,
including save/reload. This runbook is retained for future authorized
verification, not a prerequisite for the offline handoff. Keep the isolated
settlement command-card fixture separate from the normal-candidate test.

Timebox the first observation to 90 minutes of ordinary play, not the
whole acceptance suite. Use no cheats, debug grants or accelerated clock.
Record first times and outcomes, not just whether a control exists.

1. Start with an original captain at a normal difficulty. Verify the
   original setup remains reachable. Select and command the starting
   captain and original ship before, during and after the first marker.
   Selecting an ordinary ship or hero and simply walking into a port must
   never mask the world, pause the game, move the unit or open a service
   panel. Selecting an actual registered building or quest NPC with a
   nearby eligible visitor may open only that contact’s nonmodal local
   view: no automatic transaction or selection lock. Selecting it again
   with a distant or different visitor must not confirm a stale action.
2. At a real wharf, access local freight with the tested in-world control.
   Verify the expected view is visible, selecting Back returns to live
   play, and you can immediately select and issue orders to another unit.
   Repeat at the actual receiving clerk; also check pressing Escape and
   trying again. If the background darkens without visible actionable
   controls or selection stays blocked, fail the run and record the first
   exact action that produces it. No player-facing step may require typing
   a chat command or navigating a catch-all menu.
3. Complete one original transaction or quest and note its actual reward.
   Then complete one of the two starting freight routes aboard the original
   ship. Compare gold after costs, stock, trust and travel time. Attempt
   settlement with the wrong ship first. After successful delivery, check
   that the wharf closes to the map and marks the real receiving clerk.
   Visit the clerk with your captain, confirm the new localized story is
   easy to find, choose a branch and verify its stated market consequence.
4. Save with a meaningful obligation in progress: use a real bound
   carrier, nonzero cargo, money and some recorded trust. For developer
   diagnostics only, capture the full `-logbook audit` just before saving.
   Exit the client fully, reopen it and load the native save. Capture the
   second audit before making gameplay changes. Then finish the
   obligation once and reject a repeat payout. A new custom game does
   not count. This diagnostic is not required to play.
5. Log sustained lulls, untranslated or clipped Traditional Chinese,
   travel and actual choices. Do not equate elapsed in-game years, idle
   waits or debug-advanced dates with authored playtime.

## Follow-up runs: use checkpoints, not repetitive fresh openings

| Run | Compound witness | What must not happen |
| --- | --- | --- |
| Matched baseline | Same original hero, sponsor and difficulty in unmodified and derivative maps. Compare original promotion, research/upgrade, inventory and one battle credited to a tradition. In the derivative, earn rank 1, open the matching commission, reject the wrong captain and verify one settlement. Redeem one higher-rank privilege and compare original rewards separately. | Duplicate promotion payout or tradition XP, hidden inventory loss, or unrelated original quest change. |
| Military and political world | A funded AI company moves to an inland post, an actual defending company interrupts occupation, and an unopposed follow-up completes. Compare commercial control with the original residence and personal savings. Donate or load rice, check the campaign reserve, treasury and rival in audit rows 43, then resume a mid-campaign save and observe the same reserve used exactly once. Exercise truce/rebuild. | Remote capture, uninterrupted credit through defense, double levy, continued hostilities after a settled truce, or mistaken sovereign ownership. |
| Divergent history | Branch 2 copies of the same setup before the triggering choice. Observe one early relief thread and a later linked dated milestone, including the inactive branch. Use private accelerated fixtures only for reachability; record normal pacing separately. | Pre-date effects, duplicate settlement, only numeric reward changing, or fictional port consequences described as fact. |
| Deep progression | Exercise original bag use, new gear/transfer, same-handle recovery, mastery, named rank rewards and career choices. At each of the original milestones, continue gameplay and successfully save after it. | Extra hero, bonus duplicated after load, or milestone ending the game. |
| Multiple players | If supported for shipping, test distinct owners, a second viewer's privacy, and repeated simultaneous attempts to claim one reward in an actual shared session. Report supported save behavior separately. | Cross-player cargo/quests/coordinates disclosed or paid twice; solo-only recovery enabled in a shared game. |

These runs prioritize the most coupled risks. They do not replace individual
checks in [acceptance](ACCEPTANCE.md) or the [original integration
gate](BASE_INTEGRATION.md). Mark each untested family explicitly; don’t
convert an offline pass into a native pass. Do not treat a debug-fixture
save as evidence for ordinary play.

## Persistence and recording

Keep each audit transcript private. Run
`python3 tests/compare_native_logbook.py before.txt after.txt`.
Match or explain every difference. If a scheduled council tick advanced,
the comparison is not controlled: repeat the capture across the same
phase rather than ignoring rows. Log semantic state not encoded in the
audit separately (for example original inventory/tech, visible orders,
current dialog and account-free screenshots). A matching pair alone does
not prove either the executable or the save is genuine, nor that a
resumed action still works.

Record result as **passed**, **failed**, or **not run** for each witness,
with reproduction and expected vs observed results for failures. Record
blocking conditions plainly. Do not hand off for routine QA. The owner
subsequently waived native execution for handoff; the earlier input incident
remains unverified in the client. Deliver only after exact-source offline
checks and independent review. Untested native startup, control rendering,
save/reload and multiplayer cases must still be labeled not run.

Receipt v32 checks all 26 dispatch slots, all 45 dated outcomes, exact
specialist institutions, autonomous member orders, and variants/fittings
of each live registered ship, and each living company's specialization,
field service, retained kit, actual armor, and actual base attack damage. The parser still accepts older receipt
schemas, including earlier v29 freight lengths, but never invents absent
fields. This new recorder and comparator are tested as code, not as actual
native save/load evidence.

Receipt version 34 adds the survey's course, leg, exact owned cutter slot
(or stale-hull marker), and both completed-circuit flags per captain.
It also reports the one-time added granary storage at every port.
The comparison tool detects incorrect ship variants and capacity
without a recorded granary. Parser fixtures and deterministic rebuilds
are not evidence that a Reforged save reloaded these states.

Receipt version 37 includes both opening freight contracts in the 28-slot
closed and fulfilled ledgers. The comparator distinguishes 28-slot v37
from 26-slot v34–v36 and rejects a fulfilled voyage whose booking is open.
Version 38 explicitly checks all 49 dated events. The v37 recorder was used with both 48 and 49, so the comparator accepts either known count only for v37. Version 38 verifies that saved story outcomes
match their own branch IDs, including the continuation to story 263. Old v37 receipts remain readable with their original bounds.

## Isolated settlement command-card check

Use the distinct developer fixture, not a replacement for an existing game
or save. Start at Guangzhou, select the actual quest contact after bringing
the captain within interaction range, and check that the native command
card shows **交談**. Walking past and selecting the contact without pressing
that button must not open a panel. Press it with an empty bag, then repeat
with all quick slots full. Check that the same local story appears, no
money or item changes hands, and the button becomes usable again.

Bring a second eligible hero and verify that Talk binds the engine's actual
customer; changing that customer cannot turn in the first hero's quest.
Repeat outside the allowed range and with the original customer no longer
eligible. Verify that a regular original market purchase, a bank operation,
and a shipyard investment still do what they did before. Take a screenshot
of the real button and record the exact Reforged version and map checksum.
Do not turn this into a player QA request or infer a pass from the test map's
successful compilation.

At Guangzhou wharf, dock the original ship and select the actual wharf.
Press **貨單**. It should open the current local freight offers directly,
not a town-services menu. Repeat with a second ship and an existing
reserved freight lot: only the exact carrier can use the freight button
in that case. Also test a full native hull inventory and a ship outside
the berth. Opening the offer list must not move existing freight,
reserve a bond, charge anything, accept a contract, or remove
the original ship's commands.

## Repeatable preflight against the exact archive

Before the client runs, execute
`PYTHONPATH=tests:. python3 tests/check_packed_controls.py MAP.w3x EXPECTED_SHA256`
using the expected digest from the build receipt. This reads the packed
JASS rather than regenerating it: exact visitor selection, empty panel
protection, Escape, stale buttons, per-player drawing, paid bag custody,
contract confirmation, the first ashore hint, land and sea logistics, and
the 3 late careers, and delayed historical consequences. Game natives are mocked. This is additional
offline evidence, not a pass for the native launch or reload gates.

### Generalized native contact command-card fixture (not normal release)

The opt-in `.native-talk-fixture.w3x` now installs role-specific, zero-cost
non-pawnable input tokens on registered **new** neutral `nvil` contacts.
Quest contact and outfitter each have 1 native action. Wharf has 6 (buy,
sell, freight, warehouse, charts, this ship’s yard service); new yard has 2 (commission and hull
services); council has 5 (council, diplomacy, faction relations, military,
faith); school 1 (research); muster 2 (companions and recruitment).
These open the existing local handlers with the actual native seller and
buying unit. They do not mint items, spend money, alter eligibility or
create a second service authority. The fixture attempts stock setup only
on eligible new contacts without the two shop abilities. If registration
fails, added abilities are rolled back and contextual controls remain.

Do not instrument unknown or original `h00Y` shipyard command cards; the
fixture excludes them. Test each role and the native customer's empty/full
inventory, 2 nearby eligible customers, wrong owner/role, cancellation and
repeat purchase. Ensure no token survives and original service purchases
are unaffected. Selection does not auto-open the contextual panel on a
fixture site where stock setup was attempted; explicit fallback remains.
A stock registration success is not evidence the native button is visible.
The actual native customer selection and event ordering remain unverified.

### Acquired original hull native-service proof

The standard paid-bag world build and the generalized private fixture now
reuse the existing starter hull action on 6 reviewed acquired original hull types. Their exact packed abilities are
identical to or a strict subset of the starter hull's existing set; none
introduces another Channel order. A verified selected owned hull gets the
same ability once, with its exact handle recorded. When cast, the actual
selected hull uses the shared original dock service at a valid berth or the
same read-only hull/cargo report at sea. No new ship object, fitting,
movement or cargo transfer is created. If an acquired hull changes to one
with a known conflicting ability, its acquired-hull addition is removed;
existing ship abilities are not changed. Failed registration rolls the
new ability back. Native visibility is still not proven by this approach.

The original h00Y shipyards keep their original 7 abilities, 3 initial
unit-stock choices and industry investment. The exact original script adds
stock at industry levels 3 and 6, on certain other level-10 yards, and the
extra port-2 native customer. Explicit card positions already include the
industrial value, investment and certain unit stocks; other positions
are inherited/default, so a free slot cannot be demonstrated for a new
native token. Do not overwrite a native command or rent a duplicate yard.
The selected vessel's actual service route instead uses the existing
registered original yard and requires the same valid berth/owner/access.
Other original hulls with a known or unknown command-card conflict retain
the exact selected-hull contextual control; native command-card acceptance
is still an open requirement. These are offline proof boundaries.
