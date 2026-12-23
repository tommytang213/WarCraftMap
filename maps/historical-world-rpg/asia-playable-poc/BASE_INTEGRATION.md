# Base-map integration gate

Harbor Trials should feel like an extension of Asia 1.16, not two
unrelated games on the same terrain. Preserving the original archive
is necessary but is not integration. Keep that source archive immutable.
Add only small, tested seams to the private derivative. Do not commit
original script extracts, map objects, or private archives.

| Original system | Decision | Integration witness required |
| --- | --- | --- |
| Starting factions, original heroes, difficulty and calendar | Keep the original start and elapsed game as authority; make onboarding non-blocking and label expansion time units separately. | Pick a normal difficulty and starting hero, visit a port and reopen a save without a reset, extra hero, or skipped original event. |
| Naval, infantry, cavalry, and ranged traditions and original military upgrades | Keep the original categories and upgrade mapping. Inspect the actual kill classifier and resolve one controller credit per qualifying fight. Supplemental service may record non-kill contribution and individual ship experience, but must not apply a duplicate controller bonus to the same unit. | Fight using an original and an expansion unit. Account for the kill once, compare both character sheets and affected units after ownership transfer and reload. |
| Markets, goods, shops, and money | Keep original item trades and fiscal rules. Source expansion freight from one explicit stock/commit path for overlapping goods. Use a one-way receipt from a successful original transaction if abstract cargo and physical goods cannot yet share inventory safely. Never credit both. | Buy a recognized good, reserve one exact cargo lot, deliver or sell it once. With cancellation, loss, failed access, and reload, account for actual gold, stock, capacity and custody. |
| Deposits, city taxes and new public treasury | Keep the legacy personal bank. Do not reinterpret legacy deposits as public revenue or create money by migrating both balances. Any transfer between private and public accounts is an explicit bounded debit/credit. | A real capture changes civic revenue authority without moving anyone's personal savings. A failed or repeated transfer cannot double credit. |
| Hero gear, bags, and equipped items | Keep innate and earned original inventory slots, original usable/quest items and shop gear. Define compatibility rules for new gear before equipping; retain a named accessory slot only if its effects are clearly listed and cannot double-apply. | Compare user-visible slots, actual stats, transfer, death, recovery, and native reload with both kinds of gear. |
| Ship equipment, holds, and warehouses | Keep original ship cannon and armor distinct from cargo and ship-specific refits. One authoritative record per cargo lot, not inventory plus ledger duplicates; warehouse and transit transfers use the same identity. | Load a legacy good, attempt to sell and deliver it, then test transfer, warehouse, loss, and reload. Only its current holder can move or settle it. |
| Original city residences and sovereign settlement control | Legacy actual controller changes are the authority for verified matched cities. Resolve the stable settlement and owner from the successful change; do not infer ownership from distance or a similarly named port. Update taxes, offices, restrictions, and reconstruction at that one port. An expansion customs-post victory is not itself sovereign ownership. | Record before and after a real original capture; compare original residence, derived civic controller, actual docks, and local event board. Test wrong, unmapped, duplicate and stale identities. |
| Original diplomacy, siege, privateering, and fleet activity | Preserve original hostility and bilateral consent. Use a stricter shared access check where legacy ownership is known; commercial arrangements cannot silently override an original war. Authorize and settle a prize once under the matching authority. | Test wars, truce, commercial deals and boarding against the same parties; test mismatched factions, disputed control and stale permits. |
| Original port quests, tavern recruitment, temple faith, inventory and revival | Preserve quest triggers, reward outcomes, actual hero identity, and original abilities. Expansion journals can observe verified completions; no additional payout by default. Civic education and faith grants change services, not original ability ownership. | Compare one original quest and an expansion story in the same session. Recruit and recover a hero without cloning or revoking a legitimate ally, then reload. |
| Exploration, boss encounters and original victories | Keep the 3 original goal conditions as non-terminal milestones. Rebind only the goal actions, not original battle, defeat, or other unrelated triggers. | Trigger all original conditions, confirm one journal milestone each, then keep playing and resume the same world from a native save. No goal may award bonus currency or defeat an opponent. |
| Engine save/reload and multiplayer | Use native saves for the standalone map. Never claim portable cross-map persistence or multiplayer from a synthetic test. | Record the client version, artifact hash and actual before/after audit. Confirm legacy and new systems together, including multiplayer privacy if supported. |

## Implementation sequence

1. Verify inherited tradition, ownership, transaction and diplomacy entry points on
   the supplied base and exact derivative. Record authority boundaries and
   deny unsupported IDs rather than guessing at matches.
2. Expose both readings without changing ownership or bonuses. Then add one
   direction of propagation from the original authoritative event. Integration
   tests must prove one consequence, no duplicate effects, and no change to
   unmatched or unrelated cities or units.
3. Integrate gold/cargo and quest/recruit/revival boundaries using exact accepted
   state changes. Keep previously working port quests reachable.
4. Verify the actual combined playthrough and save/reload. Report open rows as
   open, even if each separate system works under automation.

This is an integration plan, not a completion receipt. The current build's
verified source preservation and automated checks do not close the rows above.
The broader native witnesses remain unrun. The subsequent player-reported
opening freeze and invisible controls supersede the earlier general waiver:
the exact replacement must clear that specific native opening/selection
gate before private handoff, in addition to code-level integration,
independent review and exact artifact verification. Never task the owner
with routine QA.

Developer witness: `-doctrine legacy` reads the original track XP and actual
Warcraft upgrade levels directly, without awarding XP or writing upgrades.
Compare it with `-doctrine` on the same controller before and after a fight.
No adjustment of stacked bonuses has been made yet.

### Balance when the systems meet

Compare original and derivative with the same hero, faction, difficulty and
starting conditions. Observe the first viable quest, local trade, and military
paths before tuning any payouts. Record time and net resources after costs,
number of repeats, risk, and accessible alternatives. Track legacy XP and
tech levels, new service, individual ship skill and actual unit attack/armor
separately so an intentional ship-specific bonus is not mistaken for duplicate
controller credit. Compare an ordinary player and strong AI controller.
Reject free repeatable conversion, double settlement, or a single easy loop
that makes the original economy irrelevant. Distinguish scripted balance
assertions from native playability and observed pacing.

### Original-country rank proof

The build checks all 30 original committed promotion actions and adds a
monotonic rank observation immediately after each original reward and
before that action destroys its trigger. `-country rank` reads this
state. It cannot promote a hero or grant rewards itself, and does not
infer rank from a mutable player name, score, or an inherited title.
Country rewards must be derived from this earned rank and the current
original sponsor relationship, rather than dispense a second copy of
the legacy rank package.

Original tier 2 grants eligibility for one refit writ, redeemable only while the original sponsor
relationship is allied in both directions. The three original sponsors back
different existing fittings: hull, rigging, or drill. The writ discounts one
qualified refit by 15 gold. It is not a second payout, does not change lumber,
and cannot bypass normal yard, ship, mission, or drill-experience checks. A failed
payment preserves it; later promotions do not refill it. Native verification
must exercise defection and save/reload before and after redemption. This is
separate from the original promotion reward.

The first new event within the early original calendar is the 1592 Imjin War
news, grounded in the Jinju National Museum account. The Nagasaki market
outcome is fictional and depends on its actual in-game defenses, not a historical
claim about rice prices. It opens original-calendar-gated relief and dockwork
choices in Nagasaki and Hangzhou, using the same demand, offer, and defense
paths as other port stories. No parallel story clock or legacy event rewrite.

`-relic slots C` reports the engine's actual bag size and occupied slots for
one living owned companion, alongside separately named set gear and accessory
slots. It reads, never creates, moves, consumes, or reserves base items.
The native test should take the same readings before and after bag changes,
an accessory transfer, and save/reload. This is not a replacement for the
original bag UI and does not yet unify original cargo and expansion freight.

Tainan now has an exact original sovereign witness: the very residence checked
by the legacy Taiwan capture/reward trigger, not a nearest building. At an
expansion port, `-port owner` reports that original owner's current value next
to the expansion trade authority; an unverified or lost seat is shown as unknown.
Reading ownership does not transfer title, change access or move taxes. Further
ports and actual policy effects still need exact mapping and native verification.

For the extended single-save campaign, see [Long-run campaign direction](LONG_CAMPAIGN.md).

Tainan's verified residence now also opens the existing expansion reconstruction
window when the original game actually changes its owner. A duplicate signal,
wrong residence or destroyed seat does nothing. A customs-post takeover and a
real owner change use the same maximum expiry rather than charging or paying
twice. The legacy ownership, allies and awards remain unchanged. This is one
authority-to-gameplay bridge; unsupported cities remain unmapped.

The original Portuguese starter timber turn-in now sends a one-way completion
receipt after its original physical timber debit and ship/item award. It opens a new
Tainan trade story only for that captain. The receipt is not a freestanding
cargo lot, conversion, rebate or repeated payout. The two exact base actions
are build-checked and preserved apart from the appended observer. Native test:
buy and deliver the original item normally, confirm the original reward once,
then open the new branch; other captains must not gain its offer. The local
quay branch leads to a Tainan choice between bracing its slip or helping
Guangzhou's rice crews. The market branch leads to a Quanzhou choice between
dry timber supply and a separate Tainan canvas order. Each unlocks only for
the captain with the corresponding committed timber-story outcome.

Guangzhou is also mapped exactly: its named original siege trigger and
capture announcement reference the same verified residence. Original
ownership changes there open only Guangzhou's own reconstruction window.
They do not change customs ownership or Tainan's window, and the original
siege and post-capture actions still run independently.

Original tier 3 grants a different freight privilege by sponsor: rice,
silk, or cloves. An eligible bonded dispatch is booked for 15 council
rounds instead of 12. Bond, cargo requirements, payout, and embargo still
apply. The board quotes the actual window; accepted deadlines do not
change with later promotions or alliance shifts. New bookings require
the original bilateral alliance. No cash is awarded at promotion.

Original tier 4 gives one works warrant for hardwood, sailcloth, or
porcelain according to the allied sponsor. It takes 20 gold off one
qualified production upgrade, with no change to lumber, local office,
research, level limit, or access checks. Refused transactions leave
the warrant intact, and a later promotion does not refill it.

Original tier 5 opens one exclusive country commission per original sponsor.
Look for it in Guangzhou, Nagasaki, or Haojing. The actual rank and bilateral
alliance are checked when listing or choosing it, not inferred from a title.
The choices affect different local goods, trading partners, or the watch.
Already committed contracts retain their normal settlement terms.

A steward can explicitly use `-civic rebuild wood` after disruption. The
selected unit must be owned, alive, and in the exact port. Multi-selection
is refused; select a single unit before committing. A
single verified original timber item in its actual bag substitutes for
2 of the 8 lumber resources, with the same 35 gold charge. This consumes
the physical item, never creates a virtual freight lot or awards original
quest credit, and leaves the regular rebuild option untouched. Verify
the item is lost only on successful commit and no duplicate reward exists
when these paths are mixed; native save/reload remains required.

Only base production that actually fits into stores now earns civic credits.
Full stores generate no income, and room for one lot earns one base lot's
credit rather than the full tier payout. Office and reserve effects still
apply to real available space, recovery generates no credits, and historical
bank deposits are untouched. This removes an idle-income loop; native
playthrough pacing and payouts still need measurement.

Advance freight boards now mark destinations that are already closed by the
same expansion trade policy used at delivery. Such a booking cannot take a
bond. A closure after booking is shown separately and does not rewrite the
deadline or add a refund.

Manila is the third verified original residence. Its original siege ownership
event, capture condition, and Manila-rect award bind the same seat. A valid
transfer opens Manila's own reconstruction window without moving customs,
repeating the original award, or touching the other ports' timers. The
observer does not assign any actual holder or award. Native evidence pending.

The Manila disruption also opens a new 2-choice recovery story. Repairing
before acceptance removes the open listing; an already committed trip
remains settleable. Auditing the records in Manila or funding timber from
Haojing opens a different follow-up only for the captain who finished that
route. Neither outcome pays the inherited siege bounty again.

At the 3 exactly matched original residences, a deliberate declaration in
the inherited diplomacy dialogs now also blocks expansion services that use
the common trade gate. Native enemy defaults alone do not count as declaring
war. One-sided alliance does not reopen an enemy-held port; bilateral peace
removes the inherited restriction, but an independent embargo or pirate
ban may still block service. Neutral or unmapped ports keep their existing
rules. Original diplomacy is not rewritten; the build verifies and observes
both dialog handlers only after the original native calls. Native evidence
pending.

Coastal Pilotage now recognizes the original captain's verified naval
technology at tier 2 or higher for a 12-gold tuition credit. The school
quotes the exact amount it charges, using the better of this credit and
faith relief, never both. Location, local trust, prerequisite research
and lumber still apply. The credit changes no original research level or
combat bonus, and the same course cannot pay or charge repeatedly.

Original floating vessels now use water-side berth checks when visiting the
expansion ports. The build derives this from the verified base unit
definitions and stock naval ancestry, not from unit names or where a unit
happens to stand. Land and amphibious overrides do not inherit that berth
classification. This changes docking recognition only: it does not replace
the original ships, add equipment, or copy their inventory into the cargo
ledger. Native evidence still needs an original hull approaching a berth.

Select one eligible original or commissioned hull at an open berth and
type `-market select` to choose it for the next purchase. It does not move
existing ledger cargo or the original physical inventory; an active
freight bond or loaded hold rejects the selection. Ambiguous selection,
foreign units and closed berths also reject. Native selection event sync
and physical boarding/unloading still need a client witness.

A steward who has pre-positioned ordinary lawful hardwood in the local
private warehouse can repair disrupted works using `-civic rebuild store`.
This consumes 1 warehouse lot instead of the physical item, with the
same 35 gold and 6 lumber cost as the original item option. The common
steward, disruption, service, and blockade checks still apply. All
variants settle the same repair timer once; they do not consume freight
reservations, original quest items, or another warehouse's stock. Native
audit must see the exact paid lot removed and production resume.

`-logbook finance` reads the authoritative signed original bank balance,
private civic deposits by harbor, available cash, and the separate public
treasury. They are not a combined spendable wallet. The build pins the
native deposit, withdrawal and multiboard reporting functions that use
the original ledger; it does not replace or execute them for this view.
Only the 6 verified original captain slots read that system, and negative
balances remain negative. Audit schema 22 distinguishes native debt from
an unsupported player slot; deposits are already represented separately.

Use `-relic bag` after selecting a single living owned unit to read its
actual native inventory, including the original captain and legacy quest
items. The command uses the same synchronized selection witness as the
timber reconstruction path, but does not touch items, virtual cargo, gear,
or quest receipts. Reselect one unit after a mixed selection. It refuses
hidden, transported, illusory, dead, and foreign units. Companion set and
accessory summaries remain under `-relic slots C` only.

Rank 5 sponsor commissions now open 6 branch-specific civilian follow-ups:
Guangzhou's public granary or the Quanzhou paid order, Nagasaki's pilot
appeals or the Ryukyu canvas commission, and the Haojing porcelain stall
or Manila's independently bonded cargo. The completed rank 5 sponsor
commission is still necessary to start the chain, but its civilian
aftermath remains accessible to the captain who actually completed that
branch, even if their commission later changes. The follow-ups neither
award rank nor alter original sponsorship. Each changes a specific
market or defense outcome rather than substituting a second payout.

The Manila rank 5 commendation offers either a one-time full freight-bond
guarantee or an 8-gold discount on one Manila Provision Junk deep hold
(`-country commendation yard`). Both civilian commission branches qualify,
but the yard service is provided only at the open Manila berth after the
Cargo Survey Office is active. It still costs 97 gold and 17 lumber and
applies the ordinary +3 lots / −24 speed merchant fitting. A failed claim,
existing fitting, or active bonded order does not spend the commendation.

A verified native sovereign change now releases the appointed companion
from that harbor's administrative office once and brings back its resident
administrator while repair begins. The steward's charter, the original and
new private balances, and separate customs controller do not get assigned
to the conquering player. Wrong, destroyed, or repeated residence events
do not vacate a second office. The former officer can be appointed again
through normal rules if the steward still holds access. Native verification
must exercise both an original sovereign transfer and an independent
expansion customs takeover without conflating their authorities.

The original timber chain's Tainan slip-bracing outcome also unlocks
the Tainan Slipwright's Gauge for that captain. Claim at an open Tainan
harbor after settling the specific follow-up, not merely after claiming the
original reward. It affects only the separate accessory slot: +5 STR at
hero level 4, no original item duplication or bag change.

Original rank 1 opens a modest commission at the current original
sponsor's harbor (Guangzhou, Nagasaki, or Haojing). Rank alone changes
no resources. Each captain must take an ordinary local board order,
pay the usual cost, and bring the exact unit to the chosen harbor.
Completing it once changes local silk, landings, or ceramics. The
bilateral alliance and live trade access gate new orders; a completed
or higher rank does not mint a second starter commission.

The Guangzhou fixture now drives the original seat-transfer handler through
the civic production and payment paths. Capture vacates the engineering
appointment, reduces the next work cycle from 2 lots to 1 and pays no civic
revenue. Closed trade or blockade prevents early repair without charging.
When open, 35 gold and 8 lumber restore ordinary production once. A duplicate
owner notice does not undo the repair. Customs ownership, charter and savings
stay intact. The fixture simulates the owner-change native; live Reforged
verification is still required.

The same selected-unit bag view shows separate trade-hold capacity only
if the selection is the exact loaded carrier. A vessel with no physical
inventory can still have trade lots. The summary points to the detailed
market manifest, without treating physical items as cargo, inspecting a
different selected unit's hold, discarding lots or altering freight.

A steward may not buy a new works tier while capture recovery is still active
or the port is blockaded. This prevents a tier purchase from adding stock
and capacity before the damaged works reopen. Denial preserves both funds
and the original rank-based sponsor warrant. Reconstruction, ordinary
research and bank access keep their separate rules.

An exact registered Escort that changes native owner keeps its individual
fitting and service record but loses the old captain's command damage bonus.
A unit transferred back to its registered captain while the registry slot is
still intact regains that captain's current bonus once. A temporary owner
cannot borrow either captain's command bonus or change the registry with the
owner event. Unregistered original ships are outside this handler. The
offline fixture verifies calculated base damage and unchanged hull service;
native delivery of Warcraft ownership events is not exercised.

Expansion tavern recruitment and the companion wardrobe use the same port
access decision as accessories and shipyards. An original bilateral war,
expansion customs war, or local piracy ban can block them before spending,
spawning, or changing attributes. Reequipping an owned piece after reopening
does not buy it again or remove unrelated hero bonuses. The existing
same-handle fallen-companion recovery is kept as a separate service, not a
new recruitment or purchase.

New paid faction commissions, truces, armistices and tribute must be arranged
at a seat that is open to the captain under both original and expansion
diplomacy. Refusal does not debit a fee or change allegiance, war, or tribute.
Autonomous peace remains separate. Already accepted country story orders may
finish with their committed traveler and terms, even if access changes after
acceptance; the closure still prevents new orders.

A commonwealth cannot draw its levy from a closed harbor. New production
credits remain in its bounded local works ledger, inaccessible to a barred
steward until access returns. An original sovereign transfer does not pay the
new owner from the expansion ledger. After reconstruction, a charter holder
who still has open access may collect the local works dividend. This is not a
transfer of original city taxes, charter rights, already funded public reserves,
or any private bank balance.

Original infantry, ranged, and cavalry traditions now give a 10-gold
outfit credit at native technology tier 2 for the matching exact company
role, in the 6 verified original captain slots. Harbor Guard checks
infantry, Bowmen check ranged, and Lancers check cavalry. The build pins
all 4 original naval/land raw-code bindings. The quote is 55 or 65 gold
with the same 12 lumber; the owned open charter, actual field service,
rations and Coastal Pilotage gates remain. It does not raise original
technology, grant experience, change unit stats a second time, or fund
a replacement unit automatically. The quote and actual charge are
checked on the same shared path.

### Native research and field reconstruction

The original Asia map keeps its 10 paid upgrade tracks and 4 military
traditions. Their native data, costs, unit requirements, and research triggers
are not replaced. The derivative localizes the 14 tracks’ displayed names and
tooltips in Hong Kong Traditional Chinese, leaving their other fields unchanged.

Original Building Craft (建築工藝) gives a supplied engineer 1 extra round of
reconstruction progress if at least 3 rounds remain. It uses the acting
captain’s current original research, not a separate upgrade purchase or another
player’s research. The existing hardwood and ration costs, custody checks,
cooldown, and charter choice still apply; the action leaves at least 1 recovery
round. This is verified offline, not in Reforged.

### Original market sales and merchant standing

Successful original physical-goods sales at a registered inherited market
now contribute to the same merchant standing used by Harbor Trials. The sale
must pay a positive original market premium and match the original traded
goods table. The first qualifying sale at each of up to 3 different markets
adds 1 standing; repeating a sale there, selling other items, or receiving
no premium adds none. This is a limited recognition of original play, not a
cargo conversion. Stock, prices, gold, sold items, freight and warehouse lots
continue to settle through their existing owners. Offline confirmation does
not establish the native pawn event or how the message looks in Reforged.

A normal right-click at the original market now shows the current estimated
native sale premium for the exact visitor's physical trade items and their
shared merchant standing. It explains that freight contracts use the wharf.
The notice is read-only, keeps the game's right-click order, and refuses a
quote when two original markets could receive the sale. It does not quote
contract prices, list another carrier's inventory, or guarantee a price after
the underlying market changes.

Huế, Haojing, and Pasalun are now linked to their exact native residences too.
The build verifies the original named city region, a unique matching residence
within that region, its exact placement, and its original initializer before it
captures the unit reference. A real transfer drives the existing port
reconstruction and civic vacancy rules. A native declaration of war affects
access based on the residence's current owner, not on an inferred nearby
faction. This does not move the residence or change the original capture,
award, or customs title. Other cities without a verified identity stay unmapped.

The original quest that opens Hangzhou commerce now lets its completing
captain use a 2-round extension on new Hangzhou departures while both
sides are nonhostile. The native quest's letter, gold, experience and Ming
court progress are unchanged. This extension is the same class of local
surety as the new Hangzhou weaver’s promise and does not stack with it.
Existing freight contracts, bonds, cargo requirements and embargoes are
unaffected. Other captains do not inherit this personal authorization.

The 12 verified original stock heroes now receive the same equipment-sheet
action after a normal native hire. The action is attached to the purchased
hero only when both the hero and buyer belong to the same player and the shop
is the exact original seller for that hero. It opens the existing selected
hero's sheet; it does not create or pay for a bag, change unit statistics or
learned skills, or replace the original shop transaction. The ordinary
outfitter's purchase rules still apply. Native sale-event delivery, command-card
rendering, and post-revival behavior have not been verified in Reforged.

Assembly now checks every inherited regular and learned ability’s explicit
active and inactive command position for those 12 shop heroes, rejecting the
new action if an original ability claims its cell. This is a static table
check, not a Reforged rendering test. The original script's explicit scripted
revival is for a different actor; the normal tavern/altar recovery flow is not
replaced or simulated by this addition.

The original F9 victory entry now explains the 3 milestones and that play
continues. Each completion opens a local follow-up with two outcomes:
Ryukyu’s rescue signal after the dragon, a Guangzhou rice release or
Hangzhou garrison after the palace goal, and a Haojing or Tainan public
order after the treasury goal. Each gate reads the existing milestone
record for that player. The original completion triggers are unchanged;
follow-ups settle through the regular story transaction and journal.

On an original vessel, physical goods recognized by the original trade
stalls each reserve 1 of the standard 12 freight spaces. Other inventory
items do not. Dock and hull readouts use the same live occupancy; market
purchases, warehouse withdrawals and transfers share the capacity check.
The original shop and physical slots are untouched. Loading an original
good onto an already full ship does not erase existing freight or void
a bond; it only blocks additional freight until there is room. Registered
commissioned hulls keep their own class and refit capacity.
