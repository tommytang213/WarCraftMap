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

## Run 1: normal opening and meaningful resume

Timebox the first observation to 90 minutes of ordinary play, not the
whole acceptance suite. Use no cheats, debug grants, or accelerated
clock. Record first times and outcomes, not just whether menus exist.

1. Start with an original captain at a normal difficulty. Verify the
   original setup remains reachable, then open `-harbor menu`. Look for
   clipped or untranslated Traditional Chinese, an involuntary pause, or
   an unusable command. Make one original transaction or quest and note
   its actual reward.
2. Play a Guangzhou opening, then take the exact courier on a port story
   or freight voyage. Visit another harbor under normal orders. Compare
   buy/sell prices, gold after costs, stock, source of reward, and travel
   time. Try finishing with the wrong unit first. Neither this nor
   reopening a different menu may settle the voyage.
3. Save with a meaningful obligation in progress: use a real bound
   carrier, nonzero cargo, money and some recorded trust. Capture a full
   `-logbook audit` immediately before saving. Exit the client fully,
   reopen it, and load the native save. Capture the second audit before
   making any gameplay changes. Then finish the same obligation once
   and reject a repeat payout. Reopening the map as a new custom game
   does not count.
4. Report any sustained lull: what the player could do, how long it took,
   and whether useful choices were visible. Do not count elapsed in-game
   years, idle waits, or debug-advanced dates as authored playtime.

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
blocking conditions plainly. Do not hand off for routine QA; deliver only
after the agreed offline verification and independent exact-source review pass.
The owner waived native testing for this handoff; label it not run.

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
