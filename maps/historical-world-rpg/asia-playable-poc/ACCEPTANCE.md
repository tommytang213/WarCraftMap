# Asia playable POC: acceptance coverage

**Current disposition: Asia-integrated private candidate under final offline acceptance. Native gameplay and save/reload are explicitly not run.**
The supplied private Warcraft III base is not an implementation witness for a
locked campaign mechanic. The new JASS implements the Harbor Ledger, optional localized branching stories, and a
bounded coastal market with mixed cargo, ship commissioning/refits, patrols,
companions, basic equipment sets, civic charters, the original bank and trade works,
6 cache routes, political trade jurisdictions and earned hero growth, not
the full Age of Sail campaign runtime. No native playthrough, save/reload, balance, or
multiplayer result is claimed here.

Authority: [Design Lock](../age-of-sail-world/docs/DESIGN_LOCK.md),
[traceability contract](../age-of-sail-world/docs/REQUIREMENT_TRACEABILITY.md),
and the [requirement inventory](../age-of-sail-world/scenario/traceability/requirements.json).
The POC should demonstrate each gameplay family with Asia content. Global
geographic completeness, world-scale density and full-world performance
remain requirements of the world campaign, not substitutes for Asia acceptance.
Keep the derivative separate from the campaign package and save format.

**Reuse** means use verified repository-owned definitions/fixtures where their
rights, schema and identifiers fit. **Adapt** means port behavior through the
JASS adapter and prove equivalent observable behavior in the actual map.
Wurst/Python conformance tests are specifications and regression evidence for
their own runtime, not proof that a JASS map executes the mechanic.

| Locked area | Current Harbor Trials | Reuse / adapt | Acceptance witness in Asia |
| --- | --- | --- | --- |
| Origin, allegiance, titles; historical characters | 3 selectable backgrounds, 5 allegiance/title paths, and 4 named recruits with port/standing/cost gates, individual authored voyages and earned loyalty | Reuse character profiles and dated origin data; adapt creation and recruitment | Distinct starting roles alter access or resources; allegiance changes title/permissions; companions obey eligibility and persist. |
| Hero allocation, growth, defeat/recovery; recovery and god-mode lifecycle | Level-earned bounded allocation, paid same-handle hero revival, and local pathing recovery for a blocked named companion or a commissioned ship near a recent berth; solo damage recovery resets on engine load; privileged debugging and recovery outside those local bounds remain open | Adapt hero progression and recovery from corresponding design docs/tests | Earn and spend points, reject invalid allocation, defeat and recover, exercise unstuck and access-restricted debugging, reload progression. |
| Equipment, rarity, comparisons, sets, inventory | The world-gear build adds 9 typed equipment slots and 12 physical equipment types. The selected captain keeps 6 original quick slots and can buy up to 6 separate backpacks, each upgradeable to 30 slots. Packed behavior checks exercise the last bag slot and confirm it does not alter equipment. Native inventory UI and persistence remain unverified | Reuse Asia-Pacific item definitions; adapt inventory and equip UI | Collect, equip and compare contextual gear; set threshold changes stats; enforce slot/level constraints, consume or transfer items, persist ownership. |
| Vessel progression/refits; ownership and roster; land/naval combat | 3 baseline vessel classes plus Manila Provision Junk, Ryukyu Signal Cutter and Hangzhou Guardship variants, individual hull/rigging/drill, repairs, and bounded escort patrol combat. Exact-vessel freight and patrol service advance bounded navigation or gunnery bonuses. 9 recruitable companies across melee, ranged and mounted roles have individually tracked rations bought from local markets. Command traditions are separate from personal and vessel progression. Independent native proof pending. | Reuse Asia-Pacific rosters, naval catalogue and effect bindings; adapt orders, experience and upgrade logic | Recruit contrasting units and ships, issue orders, exercise distinguishing combat effects; two same-class ships retain independent refits and progression. |
| Geography, world representation, regional traversal and discovery | 11 named approaches with discoverable chart records and authored itineraries; no native route evidence | Reuse East/Southeast Asia, India and Pacific geographic data as applicable; adapt physical waypoints and map guidance | Travel between named distinct ports over valid routes; discover route/chart/landmark, unlock map knowledge, reject invalid crossings, and preserve player state through any included transition. |
| World hierarchy; settlements, political offices, administration, local defense, capture | 11 steward charters, named resident officials, eligible companion appointment and 3 tiers of works. Capture restores the resident administrator, changes trade jurisdiction, and does not alter inherited city units | Reuse regional settlement/polity IDs; adapt controllership, defense and admin UI | Civilians/authority/defenses respond consistently to governance, conflict and capture; capture changes controller and service permissions; remote orders respect authority. |
| AI territorial warfare; controller traditions; religion and faith | Autonomous wars require funded inland occupation, reached on 3 verified overland routes or after a flotilla lands. Camps use scripted opposition and end on capture, truce, or exhaustion. Up to 2 nearby supplied companies defend when commissioned by the current controller. Capture affects local services. 2 optional networks have mixed local communities and dynamic influence, with narrow, bounded gold relief, grants and recorded conversions. Player land and naval training increase with every qualifying victory. Faction land experience raises future post resistance or supplied assault damage; faction naval experience from war screening improves newly spawned guards and flotillas. Full world army AI and faith policy remain open. | Reuse doctrine/catalogue scenarios; adapt local AI/state effects | AI performs bounded autonomous warfare and persists outcomes; different controllers and faiths produce distinct specified effects, not merely display labels. |
| Economy, playable markets, standing, trade, logistics and production | 11 differentiated limited markets, 6 goods, unit-bound mixed cargo, per-port prices and supply/demand, standing modifiers, same-port banking and private provenance-preserving warehouses, works output and bounded local revenue. 22 ordinary rotating freight dispatches and 4 regional licensed dispatches reserve mixed cargo and settle only with the exact carrier; individual land company rice supply is wired to market stock. Original and commissioned formations share actual reserves, rice supply and campaign outcomes; global army logistics are outside this map. | Reuse regional goods/markets and economic fixtures; adapt transactions/services | Buy/sell across markets with differentiated prices and stock, run mixed cargo and supply, demonstrate standing/service gates and real production effects without balance exploits. |
| Technology, institutions and history | 3 common research tiers gate industry improvements; 10 specialist institutions unlock country recruits, a specialist ship, or licensed freight; 8 reactive local gazettes and 49 dated milestones can modify prices; each milestone records its resolved branch | Reuse chronology, event bindings and costs; adapt unlock/effects | Prerequisite/eligibility/cost gating; research actually changes gameplay and survives reload; trigger distinct history outcomes on documented conditions. |
| Diplomacy, negotiated peace, piracy/privateering/free polities | Truces, tribute, alliances, embargoes, exact hull capture, captives and ransoms, pirate-haven services, named-target expiring letters of marque, and a 2-port commonwealth with shared treasury are implemented. The three-council coastal compact has separate local assents, final ratification, reciprocal non-stacking market credit, and war/seat-change invalidation. Global multilateral diplomacy is outside this Asia derivative. | Adapt WarCraft country-interaction, piracy and settlement-war contracts | Assert positive and negative authority cases for peace, war, privateering and independent state changes; costs and consequences visible and persistent. |
| Treasure, local random side quests, contributions, quest guidance | Five contracts plus 263 optional stories with 526 authored branches, one-time rewards, recorded outcomes and local trust. 6 exact-scout cache routes (3 with an intermediate stop) and chart records. Rotating freight offers and private mapped journey pins; 11 authored rotating notices with a seeded starting phase; live quiet and urgent petitions are available at all 11 harbors. | Reuse regional quest/treasure catalogue and fixture logic; adapt actor and journal integration | Find a clue and resolve treasure condition; intentionally seed repeatable tests for varied settlement offers, deterministic payout and no duplicate claim; update journal/map and grant concrete contribution reward. |
| Saving, controls, nonmodal UI and recovery | Private 5-page in-game logbook and normal game memory; native persistence unverified | Reuse command/help and compatibility expectations; adapt only interfaces suitable for the POC save model | In Warcraft III Reforged, start and resume a nontrivial session and compare hero, gear, fleets, regional knowledge, quests and economy before/after. Normal actions accessible through exact local NPC, building, hero or vessel; no global launcher or typed commands. Management screens are nonmodal and closing must restore ordinary selection. |
| Presentation, density, performance and release workflow | Preserved base terrain, with 115 authored art archive members and 36 skin bindings checked in the private world-gear build; 59 service sites checked against packed map data. Native placement, model rendering, and discoverability remain unverified | Use stock/cleared assets and approved Asia content; adapt physical presentation and fixture harness | Named regions and ports differ in terrain, goods, ships, people, quests and discoveries. Enumerate authored playable entries and play distinct connected routes; measure load, responsiveness and sustained AI activity against recorded targets. |
| Reusable framework, integration and packaging | Separate package, custom source and archive validation; no equivalent system adapter proven | Reuse shared contracts and conformance fixtures; preserve separation | Trace requirements to actual adapters, fixture assertions and exact packaged artifact; validate private source hash, changed members/unchanged baseline, and exact native artifact. |

## Original-map integration

See [the original-map integration gate](BASE_INTEGRATION.md) for authority,
coexistence decisions, and combined playthrough witnesses. Original content
preservation on its own does not pass this gate.

## Evidence required before delivery

For a private handoff, steps 1, 2 and 4, an independent review of the
exact revision, and a deterministic archive rebuild are required. The owner
subsequently waived native Reforged gameplay and native save/reload as
handoff requirements. Use the [native Reforged verification runbook](NATIVE_VERIFICATION.md)
only for future separately authorized verification. The earlier darkened
screen and blocked selection incident prompted the removal of the global
launcher and rerouting through actual local contacts and hull commands;
offline evidence does not prove client rendering or clear the old incident
in Reforged. Record all unrun native checks, including multiplayer, separately
and do not count them as passed. Do not ask the player to perform routine QA.

1. Record the source commit and exact output SHA-256. Inventory what is reachable
   in the map (locations, actors, ships, items, encounter/quest variants) and
   note omissions explicitly. A placeholder, data row or inherited base
   behavior without a verified match is not a pass.
2. Run deterministic positive, negative and persistence tests, including
   contract progress, duplicate claim prevention, transfer and reload. Keep
   separate statuses for implementation, automated conformance, archive build,
   native playthrough and multiplayer. Map install/load is not a playthrough.
3. Run real-client start, ordinary gameplay, exploration, combat, economy,
   character/ship progression, save and resume against the delivered bytes.
   Record what was observed and any blocked step. Check multiplayer separately
   if shipped as supported; do not infer it from solo.
4. Treat any unfinished agreed mechanism as an open item. Provide players a
   ready-to-play map and short starting guide only after validation; do not
   assign the acceptance suite to them.

### Integrated story-to-market playthrough

At Guangzhou, finish the local A choices of its 3 starting stories. This earns
11 trust and should reduce the buy price by 2 gold and increase the bid by 1.
Purchase 2 different goods, then take the actual carrier to Quanzhou. Leave a
second unit parked at the destination before continuing a cross-port story: it
must not clear the story or sell the first unit's cargo. Check partial sale,
stock/demand, and single-payment behavior, then save, reload and repeat the
observable checks before and after completing the route. Compare trust, both
units, market stocks, cargo and journal outcomes. Native evidence: pending.

### Marginal market quotes

Buy from 3 of 4 lots twice at unchanged trust and event state; verify the
second lot costs 1 more as stock crosses half capacity. Fill demand until
it falls below a third and verify the next quote falls. Compare the same
goods in a second port and after a siege pushes political pressure to 5.
Verify a same-port immediate buy/sell loses money even across stock
thresholds and with favorable trust, and a sold-out order changes no gold
or provenance. Restock and price are separate from refresh/UI state. Do
not treat the total profit across multiple lots as a static quoted
price. Native evidence: pending.

### Physical merchant imports

The 8 configured neutral convoys move actual inventory. A successful
departure reserves exactly 1 lot from the source market. Arrival at the
verified water berth adds it only when the same ship survives, both
jurisdictions still match and the destination has room. Wait offshore
if the destination fills; war, blockading pressure, jurisdiction change,
loss or timeout cancel without creating a sale or refund. Verify no
double unload across save/reload and watch the engine navigate at least
one short and one long route. Use routes 7 and 8 (Huế–Nagasaki in both
directions) for the long test: their conservative static water corridors
are 41,152 map units each, versus 3,680 on route 3. Record dispatch and
arrival versus the 5-council-round expiry. The static corridor length
is not an engine path or a measured travel time.

### Private harbor warehouse

With a qualifying merchant or captain who funded Warehouse Accounts,
store two different goods at a harbor. The exact cargo carrier must be
present. Test the 8-lot store cap and 12-lot cargo cap, no access by
another player or from another port, and incompatible contraband or
reserved lots. An active freight bond retains its existing reserved
prefix, while an unreserved lawful lot can be moved. Bulk orders use the
same transaction for each lot and stop at the first ineligible lot, with
the exact moved/requested count reported. In the native
client lose the ship and verify the warehouse persists; return with a
new exact carrier, withdraw and confirm both original cost and origin
are reflected in a later realized sale. The transfer itself yields no
income, standing, market supply or demand. War closes access without
confiscating contents. Compare both players' separate audit receipts
before and after a native save/reload. Native evidence: pending.

### Developer fleet and crew playthrough

Commission 2 Escorts of the same class, pay to refit only 1, select each in turn,
and compare max health, armor, and speed. Damage and repair only the selected
hull. Win a patrol with the other Escort and check only it receives ship
experience; try a kill by the wrong unit and a second payout at the same port.
Confirm escorts can actually engage with the stock unit on the real client.
Recruit 2 different companions. Fit a mixed coat and kit, then a matched pair,
and verify the correct attribute increase, removal of the opposite attributes
and rejection of repeat purchase. Compare ship and quest state after a reload.
Check decline cases for insufficient funds, standing, hero level and wrong yard.
Native evidence: pending.

### Ocean Merchant Junk and explicit cargo carrier

With Coastal Pilotage and 6 local trust, launch the Junk at Quanzhou,
Manila or Haojing. Other or embargoed yards cannot charge. The Junk uses
the stock transport body with 120 extra maximum health and 20% lower base
speed than the Packet. Freight trains the exact hull's navigation, not
Escort gunnery. At the harbor, use the local ship registry and cargo
assignment controls to choose the exact carrier before loading. Verify
that another visitor at the same berth never substitutes for it. Legacy
command aliases are not evidence for the normal click path. Try a full hold of
16 single-good lots, confirm no change to the adjacent commodity ledger,
and compare a standard 12-lot hold. Rebinding cannot move existing cargo.
A dead preferred ship cannot receive cargo. Native launch, combat
comparison, independent movement and save/reload are pending.

### Civic and exploration playthrough

Earn Guangzhou's local trust, deposit gold, verify a second harbor cannot
withdraw it, and fund Warehouse Accounts. Open a Guangzhou charter, then
improve its works and verify public rice capacity and replenishment before and
after. A second player must not spend charter revenue; collection twice without
another production tick must yield nothing the second time. Attempt tier 3
research ahead of prerequisites. Recover a clue with the exact scout and check
that an idle unit at its destination neither completes the clue nor triggers a
payout. For Two Halves of the Seal, reject an early visit to Quanzhou;
register the original scout at Hangzhou first, then pay once at Quanzhou. Compare the charts, works, cash, savings, trust and journal after a
native save/reload. None of these native checks are yet recorded.

### Political and hero progression playthrough

Choose a background, then earn standing at a faction's seat and take a
commission. Confirm a hostile port blocks that captain without deducting gold
or inventory; compare a neutral captain. Leave a weak peripheral port under
pressure and verify jurisdiction switches while protected seats do not. Then
fund a truce and check trade opens, privateer letters clear and pressure
resets. Separately level a recruit, spend 1 point, attempt a second spend with
no points, and revive the fallen recruit at the correct harbor. Compare saved
before/after combat and gear effects. Native evidence: pending.

### Developer freight playthrough

Load a board's required lots, post the bond and verify that reserved cargo
cannot be sold at origin or at a stop on the way. Deliver with the actual
carrier within the window, check the exact cash, trust and cargo debits, and
attempt a second claim. Verify no rewards for a different unit, expiration,
carrier loss, or an embargoed political route. Compare contract state after
save/reload. Native evidence: pending.

### Civic office playthrough

Verify every harbor has one named resident with an appropriate office
title. Appoint a trusted companion at the chartered harbor; reject an
absent, dead, untrusted, already assigned, or unauthorized companion before
charging. Confirm income, output and stock-backed rice differ by role.
Travel with the appointee and confirm that the resident is now acting as
deputy without another copy of the companion. Routine production continues,
but the specialty requires the exact living appointee to be physically present
at that harbor during production. Returning restores the specialty without
a new fee or appointment. A fallen or no-longer-eligible companion provides
no bonus. If the port changes jurisdiction, the resident
automatically resumes duties and the former appointee can take another
post. No repeating appointments for loyalty, no transfer of original city
ownership, and no native evidence yet. Province-wide offices, formal
succession, and rebellion on dismissal remain out of this standalone office
implementation.

### Faith-network playthrough

With a neutral captain, compare full research and revival costs before
affiliating. At a mixed harbor, verify both communities are visible, and
the board distinguishes personal support from current local composition
and regional influence. Join from an open host with 5 local trust and
10 gold, contribute twice, and verify the themed discount changes with
personal support and influence but stays under its data-defined cap.
Working host institutions, pressure and faction grants change influence
without automatically converting inhabitants. Each network affects only
its own gold price. A captain with 12 local trust may fund either or both
networks at an open faction seat at peace. Duplicate grants must not charge.
The same authority may withdraw one grant with `-faith withdraw 1` or
`-faith withdraw 2`; this removes only that faction’s contribution, without
refund or conversion. Test both directions against a closed seat.
Check insufficient funds, embargo, and a switch at a different host after
3 council rounds: 10 gold, 1 trust, previous support cleared, and 1 entry
showing the old/new faith, port, round and costs. Confirm that leaving
restores full prices. Compare recent history and grant/affiliation state
across a native save/reload. Shares in this scenario are illustrative; the
standalone map does not simulate demographic migration, schism or global
reform. Native evidence: pending.

### Ship service playthrough

Run freight with 1 of 2 Coastal Packets, and compare the recorded service
and speed of both. Use an Escort instead and confirm the freight payout
does not add Packet service. Win a patrol and compare damage across 2
Escorts. Try a duplicate payout, ship loss and replacement, and fitting
changes before vs. after earning service. Verify refits and earned
bonuses compose without double credit. Native evidence: pending.

### Land companies playthrough

Muster a Guard and a Bowman at a chartered muster port with the trust and funds
required. Verify the 2 stock types engage as melee and ranged units. For the
same 2-ration reinforcement, the costlier Bowman adds 1.50 resistance damage
instead of the Guard’s 1.25, only while the exact supplied company holds the
active post at review. This is not extra weapon damage or automatic capture. Compare
movement before and after running out of rations, and verify restocking buys
1 actual rice lot at the local price for the correct company and restores speed.
Check that an idle unit at a second port cannot resupply the selected company,
and reject embargoes, empty markets, duplicate purchases above the cap, and
commanding a dead or transferred unit. Confirm inventory after a full client
restart. Native evidence: pending. Army-versus-army campaigns and actual native
territorial capture are not implied by this land roster.

### Limited wars and garrison playthrough

Over several council rounds without intervening, record the chosen peripheral
objective, the attacker's funds, local pressure and resulting trade controller.
On an equivalent initial state, station 2 commissioned, supplied companies at
the likely target; verify the weaker attack or different objective. Withdraw,
starve, load, or transfer one unit and check that its local defense no longer
counts. Check that a successful occupation or exhausted campaign ends conflict;
confirm capital seats cannot be selected and trading permissions reflect the
actual controller. Native evidence: pending. This is competition over trade
administration, not physical movement of faction armies or control of base units.

### Companion loyalty playthrough

Recruit 2 different heroes. Start a home-port request with one, then try to
complete it with the other. Complete the personal voyage with the correct
hero, check that only that hero gains trust and the first affinity bonus,
and confirm the request and payout cannot be repeated. Settle 4 different
local stories with the same hero, return home, and pledge the oath. Test the
attribute bonus against worn gear and allocated hero points before and after
revival. Save and fully reopen the client; compare quest completion, trust,
oath, gear and all 3 attributes. Native evidence: pending.

### Wardrobe playthrough

Acquire a Marine coat once, replace it with a Pilot coat, and re-equip the
owned Marine coat without any payment. Unequip using 0; verify a matched set
bonus is removed and the other piece, loyalty, and allocated stats remain.
Reject a second purchase of the equipped piece. Compare each advertised gear
total to the native attributes and verify all ownership after a full restart.
Native evidence: pending.

### Local land watch playthrough

At a muster port send the specific supplied company on watch. Defeat the
local threat with that company and inside the port radius. Compare
Guangzhou (90 seconds, 50 gold, 2 trust), Quanzhou (75, 65, 2), Ryukyu
(45, 75, 3) and Manila (110, 95, 3), including the advertised time and
the spawn-specific HP/armor. The local bounty pays once and never pays
for a different company, dragged-outside-port kills, expired pursuit, or
a company lost during the encounter. Check the 3-attempt cap and the active
encounter after a client restart. Native evidence: pending.

### Free port playthrough

Earn 12 trust and complete tier 2 works under a neutral harbor steward at a
peripheral port. Compare the old faction controller and the new independent
controller, confirm the 160 gold and 30 lumber debit only once, and exercise
open trade despite a neighboring war. Deny the same compact at a capital
or when the present faction is fighting. Enable the reserve policy and
compare 1 extra specialty lot and 2 fewer credits on a non-full production
tick, then return the port in peacetime and verify the original controller.
Native evidence: pending.

### Conditional gazette playthrough

Compare the quotes for the selected good before, during and after 1 local
event. Rebuild Guangzhou's civic works after the event's earliest time in
one session, and leave them absent in another; only the first session
should trigger the notice. Hold Tainan in wartime, then negotiate a truce
and check the market adjustment ends without repeating. Confirm the price
paid matches the visible quote and the same state survives a native reload.
Native evidence: pending.

### Explicit story traveler and onboarding

With 2 units at the origin, choose the companion who is farther from the
port board and commit a branch. Confirm that the specified unit, not the
closest, is bound. Try a dead, absent, or transferred traveler before
committing (no cost), and try to change the actor after payment (reject).
Use the in-game command guide to discover the routes without developer
instructions. Native evidence: pending.

### Boarding confirmation playthrough

During a native escort sortie, damage the exact raider to 35% or less and
stop shooting. Preview seizure, then change hold occupancy or raider health while still eligible, let another
unit land the last hit, change the governing faction/letter, move out of
boarding range, or let the encounter expire. Each changed condition rejects
without touching cargo or granting the result. Compare a valid prize, a
release, keeping the hull, and a kill: only one can resolve the patrol.
For `-prize hull`, verify the exact live disabled ship changes owner, stays
damaged, appears in a free Escort registry slot, remains usable after the
sortie clears, and survives a native save/reload. The 95 gold/12 lumber
registration is charged once. A full or changed registry, expired authority,
or failed transfer cannot consume the sortie or retain a charge. A separate
boarding choice detains the captain instead of keeping the hull or cargo.
Native evidence: pending.

### Merchant provenance playthrough

Buy 2 lots of the same good at different ports or at different prices.
Sell one at a time and reconcile FIFO margins. Sell a prize lot for cash
but no purchased-profit credit; consume other lots on a freight dispatch
and verify they no longer enter the cost-basis queue. Repeat a high-margin
export and check the standing gain tapers. Compare observed quotes, cargo
basis, and standings after restart. Native evidence: pending.

### Command doctrine playthrough

After 1, then 4 or more paid watches, compare a supplied Guard and Bowman
with their stock statistics. The Guard earns 0.5 armor per service;
Bowmen earn 1.25 damage per service, rounded down only when writing the
engine's integer base-damage stat. Losing supply removes the doctrine
bonus; resupplying restores it without stacking. Repeat with qualifying
patrols: both Escorts gain 1.25 base damage per service (rounded down),
but only the winning hull gains its own veterancy. Coastal Packets do not
gain gunnery. Verify an unsuccessful sortie and a release do not count.

A faction earns 1 land service on capturing a post or routing a supplied
attacker in real inland combat. Merely waiting at sea or timing out does
not count. Each service adds 0.25 resistance to newly deployed defending
posts and 0.15 damage per supplied assault round. It does not confer
ownership and does not replace the march, supply or hold gates. Faction
and player tracks remain separate. Compare the version 2 audit snapshots
across save/reload, then replay the stat and occupation checks. Native
evidence: pending.

A qualifying wartime screen awards naval service to the supported faction
as well as to the captain's command. If the exact flotilla guard instead
destroys the assigned Escort near the roadstead during the active campaign,
its faction gains naval service at most once per war. Sinking a different
ship, another killer, a closed war or an expired sortie never counts. A
faction's future guards gain 1 base damage per service and newly dispatched
supply flotillas gain 2.5 move speed per service (subject to the engine's
move cap). These bonuses do not affect neutral pirates or allied player
ships. Native evidence: pending.

### Private objective pins

Set an active story, freight bond, and companion voyage. Verify each pin
lands at the intended approach without moving or rebinding the actor.
Attempt to pin an uncharted harbor by number; it must not reveal a pin.
Verify the hidden cache itself is not marked and a second native player
does not see these private markers. Native evidence: pending.

### Bounded unstuck recovery

Using a developer-only test fixture, place a named companion on a blocked
tile near the known home landing, outside combat. Verify successful
relocation and no change to health, rewards, resources or gear. Reject
walkable tiles, remote coordinates, loaded units, active story or freight
actors, and attack order/recent damage. Verify failure restores the original
position and success enforces cooldown. Offline fixtures execute the actual
companion predicate and relocation attempt, including wrong ownership, loaded
and flying units, recent combat, active objectives, failed placement rollback,
and successful cooldown. Native evidence: pending.

The developer suite also executes the authored `WC3Poc_Trade` and ledger
functions in a narrow JASS fixture with stubbed Warcraft bindings. It checks
FIFO lot costs, realized profit, diminishing standing, lack of credit on
uncosted cargo, and no mutation on embargo or capacity failures. This tests
the logic itself, not native Warcraft execution, UI, or persistence.

The isolated authored-logic suite also covers actual prize preview and
confirmation with a stubbed encounter: duplicate claims, stale war authority,
full holds, out-of-range targets and release outcomes. The gazette test
checks the actual event tick applies a wartime price effect once, reverses
it at peace, and cannot replay. These are not native combat or UI tests.

### Unique accessories playthrough

Claim 1 earned accessory, reject a duplicate, and equip it on a qualified
companion. Attempt to transfer it to a remote, dead or underleveled
recipient; neither wearer nor stats change. Bring both living companions
to the same open port, transfer, and compare the single bonus on the
receiver and exact removal on the donor. Replaced accessories remain
owned. Native persistence and playthrough: pending.

The isolated accessory fixture executes the authored transfer routine:
a remote recipient changes neither hero, and 2 attempts to equip the
same local recipient do not duplicate the transferred bonus.

### Isolated political logic coverage

The test fixture executes the actual council tick, war goal selection and
truce routines. It checks that weak peripheral ports can change trade
controller without changing capital control, that neutral traders are
not embargoed, and that garrison strength can deter a war or prevent
capture until exhaustion. It also checks the truce resets involvement
and opens trade. Garrison strength and Warcraft bindings are stubbed;
physical battles and native persistence are not covered by this fixture.

The private archive check now verifies separate launch berths and patrol
roadsteads: 22 distinct water points with clear 3×3 static floatability.
Commissioned ships use nearby berths, land units keep their original
approaches, and vessel-bound route pins indicate the berth. Runtime
launch and uninterrupted navigation, particularly Nagasaki, still
require native verification.

The static water-route check also verifies all 22 moorings are connected
to each other across water with a minimum 3-cell floatability clearance,
including Nagasaki. It does not model Warcraft's runtime obstruction
or vessel dimensions.

### Active company orders in coastal wars

At the targeted harbor, use a supplied commissioned company to assist either
side. An attacking company spends 2 rations for up to 2 pressure (capped at
8 before council review). A defending company spends 2 rations to remove up
to 3 pressure. Each side gets 1 intervention per local objective per round,
regardless of how many companies or players it has. Neutral and remote units
cannot intervene, and the order never captures a port outright. The isolated
JASS fixture verifies these gates and deductions; this does not implement
roaming faction armies or verify native warfare persistence.

### Campaign rice logistics

Each attacking council round consumes 1 donated rice lot first, or 1 lot
from the faction seat's public rice stock. If neither is available, campaign
pressure falls by 1 while treasury and exhaustion still advance. Donating
requires the exact cargo carrier at the seat and does not spend a freight
reservation or credit merchant progress. Reserve capacity is 3 lots and
unused reserves are dissolved at peace. The isolated fixtures cover the
stock and pressure transitions; native convoy play and save/reload are open.

### Autonomous supply flotilla

When an AI campaign opens, it orders 1 visible supply flotilla to sail from
its seat toward the contested harbor. If the unit reaches the roadstead,
it adds 1 pressure on each supplied council round; an en-route unit or an
unfed army adds no flotilla bonus. At peace the campaign removes its own vessel.
This noncombat projection does not modify base-map alliances or transfer
neutral units. The isolated suite verifies the presence gate and despawn;
actual automated sailing, long voyages and load recovery remain native checks.

Commissioned defenders can use `-ship screen` with the selected Harbor Escort
at the objective after the supply flotilla arrives. The first eligible
defender can engage its separate guard. Winning with the bound Escort in
the harbor during the same war disperses the flotilla, drops pressure by
2 and earns 2 trust. No loot, ordinary patrol payout, or privateering letter
redemption applies. Other units, lost escorts, treaties, and duplicate
resolution cannot collect it. Native combat and load verification remain open.

### Negotiated terms

A trusted representative at their own seat can end an active war with the
ordinary 8-round truce, pay a larger bond for 16 rounds, or offer the cheaper
tribute peace when their defending faction has endured 2 attacking rounds.
Tribute transfers 1 available faction treasury credit per round for 6 rounds
(no payment if the source is empty or the destination is full); it doesn't
pay the player or create credits. The isolated suite verifies the distinct
fees, expiry and repeat prevention. Native save/load remains open.

### Unlicensed courier piracy

Neutral captains at Tainan, Haojing and Pasalun can explicitly raid a bonded
courier. A confirmed seizure takes 1 available sailcloth lot from that
market, puts it in the same Escort without purchase provenance, raises
personal infamy, lowers local trust and bars trade there for 8 rounds.
The public spread widens by 1 in each direction for 4 rounds. The exact
courier and actor are verified again on confirmation. Sinking grants no
reward and increases infamy; voluntary release does not award trust or loot.
`-prize hull` can instead seize and register that exact damaged hull without
cargo. The unlicensed choice incurs 5 infamy and up to 5 local trust lost in
addition to the same timed closure. Legal privateering never converts to
piracy automatically. Broader political sovereignty is still open.
Native checks open.

Marked contraband now stays with its individual Sailcloth lot. Legal sales
and freight cannot consume a marked lot. Wenzhou and Hue fences buy the
oldest marked lot at half their normal quote (minimum 1), consuming real
demand without awarding merchant progress. Selling or losing earlier lawful
cargo preserves the remaining marks. The tests cover mixed lots, an invalid
port and repeat attempts; native persistence is not yet verified.

There is now 1 extra authored rotating notice per port, 11 in total. An
opening phase is drawn once per game; offers rotate every 3 council rounds.
Ordinary stories remain visible until resolved. A currently opened or
committed notice can be continued when it rotates off the board, and
completed or abandoned notices cannot pay again. Native verification open.

The 11 rotating notices now have branch-specific world consequences. The
first completed branch per story can expand supply, demand or defense at
its destination. Later players retain their normal personal quest payouts
but neither branch can double-apply the world effect. Defense caps at 6;
market effects are included in normal replenishment. Native verification open.

The read-only `-logbook` panel and its fleet, territory, and companions pages
provide observable state for cross-session comparison. The command is not a
save or import function. The native developer check captures these reports
before saving and after reopening, then independently uses the normal game
actions to verify identities, reservations and payouts.

Freight reserves its original FIFO prefix, not just a count. When a captain
sells, fences or donates extra lots of the same commodity, the removal starts
after the reserved prefix. The automated test proves the still-bonded lot
keeps its original cost and origin and only the unreserved sale earns margin.

### Nearby ship recovery

Record a qualifying berth at most 45 seconds before issuing
`-ship unstuck N`. The same live ship must have visited the statically
connected berth and now be stopped on blocked water terrain within 96
units. Reject moved-away, fighting, replaced, loaded or cargo/quest
vessels. If placement ends more than 48 units from the berth or on
blocked water, restore the original position. Native movement and
save/reload are pending.

### Solo recovery protection

With one human slot, `-god on` protects the current owner's heroes,
ordinary troops, summoned units, ships and structures from normal damage.
The damage event checks current ownership, so possession and creation
do not need a delayed sweep. `-god off` removes the effect without editing
original invulnerability flags. The engine's load event clears it; this
must be witnessed in Reforged. Scripted instant kills/removals, opposing
units, and multiplayer are deliberately not protected. Test one normal
attack, one triggered damage event and one ownership transfer, then
native load and the first post-load hit. Native evidence: pending.

## Traditional Chinese release gate

The standalone candidate defaults to Traditional Chinese for newly authored
player text. Keep the original base's Traditional Chinese content intact.
The authored source remains reviewable in English; the builder applies the
Hong Kong Traditional Chinese catalogue to authored strings only, and reports
untranslated strings rather than hiding them. Command tokens, stable indices
and native order strings are not localized. Authored localization must pass the strict build check and still be
checked in Reforged before handoff.

### Land conquest: physical objective gate (native verification pending)

All 6 peripheral ports have a harbor landing and an inland post. The exact
candidate verifier checks the baked coordinates and a short, 3-cell-wide dry
walkable route on the base terrain. This is only a static check; it does not
prove movement through doodads, crowds, or blocking units in the game. Faction
seats deliberately have no capture front.

A supplied campaign with a flotilla at the correct roadstead deploys a
landing company and a local garrison. The landing unit must physically
reach the inland post, beat scripted resistance, and hold the post for
another supplied council round. A player's supplied defending company only
fights at the post (within 240 units); it can rout the attackers, who cannot
respawn until a new war. Naval and council pressure alone cannot transfer
control. Only campaign-spawned units are cleared; inherited cities,
alliances, and quests are unchanged. This is a harbor conquest, not a general
land-army AI or combat between every original settlement.

In Reforged, check a failed landing, defense with a supplied company, a
successful occupation, reopened/restricted services under the new controller,
and save/reload before landing, while contested, and after capture. Verify
units can actually reach the post, hear the Traditional Chinese status, and
confirm no inherited city units change ownership.

### Mounted company differentiation

With Coastal Pilotage and 5 trust, recruit Road Lancers at Guangzhou or
Manila using the stock Knight body. A lapsed or unreachable yard must not
charge. Confirm the initial 8 rations, 2 per minute, slowing and removing
doctrine at exhaustion without going below zero, and a 3-ration inland
reinforcement with a 6-ration minimum. They add 2.0 resistance damage
versus the infantry company's 1.25. Compare the role, actual speed and
ration state against infantry before and after engine reload. Native
evidence: pending.

### Attacker reinforcement at the inland post

Bring the commissioned company to the marked post after the faction's
contested phase begins and pledge 2 of its 4+ rations. Verify a second
order or harbor assault in the same council interval cannot charge or
apply again. On the next review, the same live, supplied company within
240 units adds 1.25 resistance damage; moving it away, losing it,
replacing its roster slot or ending the war negates that bonus. The
faction still has to muster, march, stay supplied, defeat the local
resistance and hold the post. Native evidence: pending.

### Garrison reserves and recovery

When a supplied assault would defeat the inland garrison, the defending
port can commit 1 reserve and 2 market Rice lots to hold for another round.
The campaign can trigger only one wave. The existing neutral guard
represents the new resistance; no troops or items are handed to the player.
Exhausted reserves remain down after war. Once at peace, a faction may
rebuild one point after a four-round pause for 2 Rice lots and 1 treasury
credit, within its fortification-derived cap. The last Rice lot is not
spent on recruiting. Capture empties the local reserve and does not
refund earlier losses. Check costs, the occupation requirement, peace
replenishment, and native save/reload. Scripted resistance is not a full
active-unit garrison simulation. Native evidence: pending.

### Prisoner exchange

`-prize detain` previews the exact disabled captain and a named exchange
broker. Confirming detaches the prisoner record from the enemy vessel and
binds it to the original Escort for 8 council rounds. The exchange must use
that live Escort at the broker. A plain ransom is 45 gold, debiting 2 treasury
credits; a higher demand is 75 gold, debiting 3 credits, and requires 5 local
trust. The originating controller must still control the source port and
have the funds. Parole is free and awards 2 local trust for licensed or local
patrols only. Unlicensed detention adds 4 infamy and up to 4 trust lost at
source. No hull, cargo, sink bounty, or doctrine credit accompanies detention.

Native checks: verify the exact assigned Escort, changed diplomatic access,
the treasury and ownership gates, one-time payout, and save/reload before
and after exchange. Losing the Escort or reaching the deadline voids the
agreement without a payout. No native test has run yet.

### Defensive alliances

An envoy with 8 home trust and 5 trust at another faction's seat can sign
with `-pact ally` for 105 gold/15 lumber. Both factions must be at peace,
not designated rivals, and free of another alliance. The pact is reciprocal
for 16 rounds, not a permission to conduct offensive wars. While an ally is
under positive attack pressure at a current harbor front, its partner can
reduce that round's pressure by 1 by spending 1 treasury credit and 1 real
rice lot from its seat. Each partner can fund at most 4 shipments per pact,
never below 4 treasury credits, and cannot aid while itself at war.
Verify expiry, exhausted reserves, and no double aid after reload. Neither
the aid nor alliance replaces the actual physical occupation requirement.

### Traditional Chinese text gate

The candidate builder requires zero unlocalized authored display strings.
Original map text, identifiers, command words, and native order tokens are
unchanged. This gate checks the authored source and exact built archive;
it does not substitute for checking the in-game font, color codes, length,
or layout on a Traditional Chinese Reforged client.

### Pirate haven service

Wenzhou and Hue offer a single paid haven berth (50 gold) to unaffiliated
captains with 6 infamy. The berth provides a +1 gold margin on an existing
marked-cargo fence sale without removing the original restrictions or
granting merchant credit. The selected live Escort must actually reach the
member berth for a patch: 19 gold, 1 locally available hardwood lot, up to
40% of maximum hull restored, once per 3 council rounds. The cooldown belongs
to the captain; renouncing or moving the berth cannot reset it. Becoming a
commissioned envoy or losing access suspends both benefits. The haven has no
effect on inherited city ownership, commissions, or timed piracy bans.
Native acceptance remains pending.

### Commonwealth government

A neutral steward can found a commonwealth at their own free-port capital
using `-pact found` after reaching tier 3 works and 16 trust and paying
185 gold/40 lumber. Up to 2 gold is redirected out of existing production
income per tick into a separate public treasury capped at 18 gold; it is
not withdrawable as personal income. The capital's `-pact granary` can
release up to 2 rice lots into available capacity for 3 treasury gold each,
once per council round. Returning the capital to its former faction ends
the polity and clears its treasury. No changes to base-map faction or
settlement unit ownership. Native game validation remains pending.

A commonwealth may admit one more peripheral port using `-pact federate`.
The founder must be physically present as steward of that port with tier 2
works and 14 trust. Its existing faction must be at peace; faction seats
cannot join. The agreement costs 140 gold/24 lumber and only transfers the
POC's trade jurisdiction. Both ports contribute to the same capped public
treasury and share the granary cooldown. Local `-pact secede` hands the
member back when its former faction is at peace, without disturbing the
capital's treasury. The capital cannot be returned while a member remains.

### Trade accords and non-aggression

At a foreign faction seat, sign the two clauses separately as a commissioned
envoy with 8 trust at home, 6 trust at the foreign seat, peace and access.
A 12-round trade accord (70 gold, 10 lumber) lowers member buy quotes at the
other faction's open markets by 1 gold. A 14-round non-aggression pact
(85 gold, 12 lumber) prevents either faction from initiating a bilateral
war. The signed state is one reciprocal pair; duplicates cannot charge.
Verify that other factions can still start unrelated conflicts, that
a trade accord alone does not prevent war, and that war clears the trade
accord without overriding any existing embargo or pirate ban. Independent
expiry and exact dates are included in audit receipts. Native evidence:
pending.

### Dated chronicle
The derivative uses the original campaign's date for future chronicle
events; it never sets or speeds up the clock. References before the 1591
start are explicitly older history revisited in the current campaign.
Council rounds still bound preparation timing and temporary market effects.
The stored resolution date and branch must survive native reload.


The 7 sourced East/Southeast Asian milestones use event IDs and years from
the main campaign catalog without changing it. Market prices in the POC
are alternate gameplay outcomes, not historical claims. The chronicle
commits one outcome on each scheduled council round using current harbor
works, peace, or defense. `-chronicle` retains that outcome once the market
modifier expires. Verify both prepared and disrupted conditions, independent
expiration alongside ordinary gazettes, and save/reload without replaying
the same event.

### Native logbook menu

`-harbor menu` opens a per-player Warcraft dialog with overview, fleet,
territory, companion, next-action, local-story and freight pages, plus an
explicit close action. Freight preview never drops cargo or changes the
preferred carrier when looking at an invalid unit. The same pages
remain available by command. A click never commits game actions, accesses
another player's data, calls Save Game or pauses the match. In the native
client, open and close the picker with mouse and hotkeys, verify it is
private in multiplayer, and verify that it still works after a save/reload.

### Overland faction columns

3 authored campaigns can now muster a supplied column at the faction seat
and march to the target: Quanzhou to Wenzhou or Hangzhou, and Manila to
Pasalun. Other campaigns still need their flotilla to land the company.
For equally vulnerable objectives, planners prefer a verified land route.
An overland campaign does not simultaneously launch or receive a pressure
bonus from a supply flotilla; a more vulnerable coastal objective can
still be chosen and must land its fleet.
Overland columns progress through ordered waypoints; simply being near the
post before the itinerary completes is insufficient. The candidate verifies
each leg has a continuous dry 3-cell-wide static path. Native Reforged
must still verify long-distance movement around placed obstacles and users,
a saved mid-march waypoint, occupation, and clearing campaign units on peace.

### Coupled siege regression

The integration harness runs actual council and ground-front functions
together, simulating only Warcraft unit operations and the fleet's arrival.
It verifies sustained pressure alone cannot transfer the port, a supplied
force must reach and hold the post, protected seats stay unchanged, and
defenders can rout attackers without leaving any campaign units behind.
This checks logic, not the engine's pathfinding or native persistence.

### Stories unlocked by the world

11 more branching stories, one per harbor, require actual construction,
wartime conditions, a free-port government, or a resolved dated milestone.
The board opens them only while their gate applies. If a war ends or a
charter changes after preview but before choosing, nothing is charged.
Once a branch is committed, its existing actor, destination, and payout
contract remain valid even if the original context later changes.
6 additional notices connect the reserve, appointee, working faith host
and live trade accord mechanics to local decisions with one-time market
or defense consequences. Check at least one condition that ceases to
apply before commitment and one after commitment. Native evidence: pending.

### Equipment progression beyond the first voyage

8 additional accessories bring the collection to 14. Their unlocks tie to
specific story branches, lawful patrol, real merchant standing, a
commonwealth port, and a defensive alliance. Two masterwork pieces require a
level 5 hero; all still use one accessory slot. Claim authorization is
per player and per item. Changing a faction or losing a treaty after a
lawful claim does not revoke the owned item. No accessory is awarded for
abandoned stories.

The market stress fixture combines every active and inactive quote modifier
at the highest normal trader discount. A shared event cannot make the same
port buy at or above its own sale price. This caught and removed a zero-spread
overlap between the Ryukyu surplus and dated event.

### Native save-comparison evidence

The developer command `-logbook audit` prints private numbered rows for the
current player and public campaign state. It makes no changes and emits no
unit handles, player names, or chat history. Actor fields use stable map
registry slots; -1 means a live named registry slot could not be established.
Record snapshots immediately before saving and after loading the same native
game without advancing its council tick. Save the 2 transcriptions privately
and compare with `python3 tests/compare_native_logbook.py before.txt after.txt`.
Record the native client version, exact map SHA-256, and actual actions
and results alongside the comparison. The footer counts every emitted pre-footer row, so matching transcripts can
no longer silently omit the same optional row. The expanded snapshot covers
player money, private balances, naval escort continuity, reconstruction,
and each vessel’s bracing, rigging and drill flags. Audit schema 15 includes the haven’s repair cooldown, civic grant flag,
and both active faith relief percentages. The receipt checker rejects
shortened flag rows even when their row count still matches. For current
schema 26 receipts it also requires all 5 faction faith-grant rows and
the correct conversion-history sequence, even if matching transcripts
were both truncated and their row counts edited.
A matching transcript is useful but does not prove which client or artifact produced it, and synthetic
fixtures are never native evidence.

### Wartime letters of marque

Issuing a new letter requires the captain’s own faction seat to be open
under both legacy and Harbor Trials authority. Refusal must leave the fee,
one-per-war entitlement, and letter serial unchanged.

At your own faction seat during mutual war, `-pact letter` purchases one
letter per war. It binds the issuer, the named enemy and the expiration
round; `-pact letters` reads this without changing the war. At expiry or
peace, it cannot authorize a prize or earn the extra wartime bounty. A
boarding preview created under one letter never authorizes resolution under
a replacement letter. Check issue, wrong jurisdiction, expiry, truce,
reissued-letter preview rejection, and a later native save/reload. A normal
anti-raider patrol is not a historical simulation of prize court law.
Native evidence: pending.

### Cumulative shipping risk

A first pirate incident creates 4 rounds of regional risk; repeated incidents
extend it up to 10. Routes delay new departures at 6 or more rounds of risk
at either end, without reserving stock early or cancelling a cargo already
sailing just because of piracy. A qualified local patrol win shortens the
risk by 3 rounds without modifying any offender's trade ban. Check
two separate captains increasing risk, a route waiting while local stock is
unchanged, and departures resuming after decay or lawful suppression.
4 branching notices at Wenzhou, Manila, Haojing and Nagasaki appear against
local shipping risk and affect supply or defenses once. Decay can close a
preview but cannot revoke an already committed route.
Native evidence: pending.

### Accessory refinement and storage

With tier 2 research, visit an open tier 2 workshop at the item's original
claim harbor. Pay 65 gold and 10 lumber to add 1 to the existing attribute
once; no level, rarity, or slot bypass. A worn piece requires its registered
living wearer to be present. Store it only at an open harbor, then refit it
or transfer it and confirm the old wearer keeps no bonus. Compare the
private refinement row before/after native save/reload. Native evidence:
pending.

### Commercial recognition of a commonwealth

A founder with a governed capital and 8 trust at an open, peaceful foreign
seat can buy recognition there. For 12 council rounds, the founder and
commissioned members of the recognizing faction get the same 1-gold-per-lot
tariff benefit at each other's eligible ports, including a valid commonwealth
member port. It does not stack with other accords or open closed markets.
War suspends the benefit without extending the clock, unrelated factions
get no discount, and dissolution cancels every recognition. Native evidence:
pending.

### Lost or stalled land column

A column loses strength during unsupplied rounds even while marching. After
an initial progress sample, 3 council reviews without meaningful forward
movement withdraw a stuck force, and losing its exact unit immediately ends
that front on the next review. Cleanup removes only units still owned by
the campaign and never transfers port control or grants a defense victory
for a stalled route. A routed or withdrawn column loses pressure immediately,
and the council closes the remaining campaign at its next review without
charging another round of rice, treasury credits or allied relief.
The 3 verified overland routes remain; other targets
still require a flotilla. Native evidence: pending.

### Post-capture reconstruction

Only a settled capture starts 4 rounds of local disruption. An existing
workshop produces one fewer lot per cycle and accrues no new proceeds, but
keeps its tier, past proceeds, market stock and private deposits. A local
steward can wait or pay 35 gold and 8 lumber once for early reopening, only
after pressure drops and civic services are open. Check capture, loss of
companion office, unchanged balances, and restored output. Native evidence:
pending.

### Dockside transfer between ships

Berth both living ships at the same open harbor. Select the receiving hull
and open its contextual ship controls, then click **將所有貨物轉移至此船**.
The entire lawful hold moves only if it fits;
freight bonds, active patrols, contraband and foreign hulls reject the move.
No lot is recreated, repriced or credited. Verify that selling at a later
port uses original provenance, and that loss of the old empty ship no longer
drops cargo on the new hull. Native evidence: pending.

### Patrol authority from launch through settlement

Normal anti-raider patrols start at open yards. A captain at war with the
yard's controller needs a valid letter against that faction, without a
personal trade ban. The original authorization, captain's commission,
port controller and, when applicable, letter serial must still match on
boarding or sinking. The assigned escort must win locally. Peace, expiry,
reissue, a changed controller or a different hull cannot pay either bounty
or grant victory credit. The explicitly unlicensed pirate raid and optional
supply-flotilla screening paths remain separate. Native evidence: pending.

### Player escort for a scheduled merchant sailing

Select a living commissioned Escort close to a departing convoy at its open
harbor. In the ship's contextual controls, open **海上任務與船隊護航** and choose
the destination from the available convoy escort offers. A
captain and a convoy can each hold only one assignment. With the exact
hull present through the route and near final unloading, an intact delivery
adds 1 lot to the intended market, and pays the escort 36 gold and 2 trust.
It never creates player cargo or combat experience. A replacement hull,
a late arrival without a genuine escort, 3 consecutive out-of-range
reviews, a closed route, or a full hold that never unloads cannot pay.
Validate actual follow-navigation and mid-route native save/reload.
Native evidence: pending.

At elevated shipping risk, a volunteered escort may meet 1 raider launched
at the approach's water roadstead. The encounter targets only its assigned
escort; an unescorted merchant never starts it. If the raider can actually
spawn and take its order, no escort reward is paid while it survives.
The merchant still unloads at most once. Leaving ends the encounter and
does not permit another boss spawn on the same sailing. Verify that neutral
diplomacy and the stock attack command work natively; mock orders are not
combat evidence.

### Three economic charters

At a qualified free-port capital, `-pact found N` selects 1 permanent
economic charter. The default Harbor Council preserves the prior terms.
Merchant League takes only 1 gold per production cycle with a smaller
treasury and cheaper rice; Public Granary Compact diverts 3 gold to a
larger treasury and can release 3 lots instead of 2. No charter changes
private savings, eligibility, recognition rules or control of base-map
units. Founding again cannot switch forms or reset the public balance.
Compare equal works in each form and its exact cap after reload; the
audit exposes the form separately from sovereign recognition. Native
evidence: pending.

### Pirate-sponsored founding

A qualified outlaw can select any of the same economic charters in a
durable free-port capital using `-pact piratefound N`, rather than taking
a different city ownership path. This requires an open haven berth and
open capital, 6 infamy, 2 actual prize dispositions, at least 45 gold in
realized fence/ransom proceeds, tier 3 works and 14 local trust. Sinking
without a prize is not a disposition. It costs the same actual charter
fee and requires higher trust abroad (12, not 8) for recognition.
It never removes outstanding trade restrictions. Verify poor or unpaid
cases cannot found, and save/reload at a recognized member port.
Native evidence: pending.

### Haven shipwrights

At a live member berth in Wenzhou or Hue, `-prize rig` can fit the
selected local Escort even without a standard Escort yard. The independent
captain pays 85 gold and consumes 2 hardwood lots from that actual market.
It lights the same permanent vessel flag as ordinary rigging and cannot
be stacked with it. Distant, loaded, foreign, already upgraded, blocked,
and assigned patrol/convoy hulls cannot receive the refit. Automated
checks cover eligibility and transaction behavior; native speed and
reload remain unverified.

At the active member berth, `-prize report` compares the 2 havens'
current fence demand and indicative payout, hardwood availability, and
local shipping risk. Unavailable markets disclose no figures. The quote
uses the same function as actual settlement, including the home haven
premium. It is read-only and grants no reservation, gold, or supply.

### Envoy's war petition

A commissioned envoy with 12 trust at their open home seat can use
`-pact petition` to bring forward a campaign against the designated rival
for 55 gold and 10 lumber. Starting before the council is ready, an active
war, a truce, a non-aggression pact, missing funds or no viable target all
reject without charge. A successful petition starts the same AI campaign
as an autonomous declaration: it does not move any unit to the objective,
award a capture, or alter the original map's faction control. Native
evidence: pending.

### Flotilla order recovery

An idle, still-live supply flotilla that has not reached its actual
roadstead may receive its movement order again while its exact campaign
is active. It cannot teleport, regenerate a lost ship, or count as landed
early. Active, already-arrived, foreign-owned, and stale-campaign units
get no order. Withdrawal clears tracked flotillas but does not delete a
unit that no longer belongs to the campaign. Native pathfinding and the
reissued order after native reload are unverified.

### Commonwealth faith grants

At a stable, open capital, a founder may use `-faith civic` to fund both
local networks for 9 public credits, separate from personal money and
affiliation. Each network's added influence reflects its own local share
and is capped at 24; unrest or losing the capital suspends the contribution.
The grant never changes any captain's faith, local population shares,
or access to markets. Withdrawal does not refund it; dissolution clears
the grant. Verify the status, public balance and derived effects on native
reload. Cross-map faith transitions and suppression policies remain open.

The funded, stable charter also opens a different optional 2-choice
story at a commonwealth capital in Hangzhou or Wenzhou. Funding alone
does not unlock the other harbor's story. The unrest, returned-port and
revoked-grant cases hide unaccepted offers; committed bargains keep
their existing traveler and settlement terms.

Tainan and Haojing have separate 2-choice reconstruction stories. Their
boards open only while the disruption is active; a repaired port does not
offer an obsolete bargain, while an accepted delivery remains valid.

### Open-ended original victory milestones

Defeating the original sea dragon, holding six original palace cores with
allied recognition, and reaching the original 5,000 gold threshold now
record non-terminal milestones. Read them with `-milestones`. The original
script's gold display uses the engine's lumber resource for this particular
threshold; the separate expansion gold purse is not substituted.
Reaching a goal does not pause the game, eject any participant, pay bonus
resources, or reset the world. The 3 original victory action callbacks are
replaced at derivative startup; original event conditions, unrelated defeat
and access rules, and the private source file are not changed.
Native witness required for all 3 goals, ongoing gameplay and save/reload.

### Long-campaign story journal

`-port journal` lists up to 6 of the requesting captain's closed stories by
story number and shows the next page command if available. Use
`-port journal 2` for the next page and the displayed `-port log N` command
to reread an individual decision. Other captains' outcomes and unfinished
stories are not shown. The list is read-only; check both settled and
abandoned entries after native save/reload.

Market list and transaction refusal now explain the controlling restriction:
personal piracy ban with remaining council rounds, explicit original war, or
expansion faction war. Clearing one reason does not clear the others. Closed
ports still disclose no prices or stock through the market command.

Audit schema 16 adds rows `26:1`, `26:5`, and `26:8` for the 3 matched
ports. Each records the live original owner (or -1), expansion customs
authority, original war restriction, and controlling trade closure reason.
Both native receipts must contain all 3 rows, even if their states are
open or the residence was destroyed. This is a witness recipe, not an
observed native save/reload result.

Tainan rice, Wenzhou sailcloth, and Hue hardwood notices may return for a
distinct expansion faction war, with the same bounded duration each time.
Both sides of a war carry the same episode ID. A port changing hands
mid-war does not restart its notice. Expiry or peace removes only that
notice's temporary price change; a later war can open a new one. Historical
milestones and peacetime notices remain one-time. Native evidence pending.

New alliances and accords need both seats open to the signing captain.
A pirate ban or explicit original war cannot be bypassed by negotiating
instead of trading. Also verified unique treaty slots for all 105 possible
pairs of the 15 supported factions: signing, ending, and checking a pact
for one pair cannot change another pair's rights or quest gates.

All 4 named companions have branching home-port commissions after swearing their
personal oaths. The exact living, owned companion must accept and complete
the trip, even if another traveler was selected. Defeated, foreign, or
ordinary crew cannot substitute, no fee is taken on refusal, and no extra
affinity award is granted. Native evidence pending.

Campaign rice donations honor the same trade closure as the market. The
exact lot after any bonded prefix must be lawful; a marked lot cannot be
laundered as military supply. Neither a closed seat nor refused cargo
changes the hold or reserve. Free-port compacts and reserve policy
also require open access; voluntarily returning an existing compact
remains available as a de-escalation.

All 22 authored freight contracts now have a catalog-backed scripted voyage:
buy the actual local stock lot by lot, post the bond, reject arrival at the
wrong port, settle at the destination, and reject a second payment. In this
fresh-market fixture all 22 clear their cargo cost before counting travel
or risk, and a closed route takes no bond. This does not certify travel
times, actual pathing, ordinary route profitability at wartime quotes, or
save/resume in the client.

Rank 5 audiences for all 3 original patrons now have 2 mutually exclusive
aftermaths each. The next board appears only for the captain who settled
the exact preceding choice, at the port where that choice ended. The
aftermath honors the captain's completed work, not their current rank.
Examples are flood relief for rice suppliers, fog signaling and sail cloth
orders for pilots, and recovering a storm-damaged spice consignment.
Native evidence pending.

Audit schema 17 includes each captain's 11 exact directed merchant route
rows (destination-major, 6 goods each, including explicit zero cells)
and total trading profit. For the persistence witness, trade 2 different
goods on one route and 1 of those goods on another route; save and reload
without transacting between audits. Confirm the route rows survive, then
resume each route and verify that only the repeated route's standing gain
tapers. Matching receipt fixtures are not evidence of a native run.

Defensive alliances have a non-hostile exit. A qualifying envoy can
withdraw with `-pact endalliance` at their open home seat only while both
sides are at peace. This removes mutual relief without canceling a trade
accord or truce; it is not available during a siege to deny promised aid.
For the native witness, compare both faction boards before and after the
withdrawal, then through save/reload. Native evidence pending.

The freight board quotes the cost of buying a complete order from the
current market, including the stepped price of later lots, and shows the
net payout before travel. The bond is displayed separately because it is
refundable only on delivery. Neither quote nor insufficient stock changes
the market. Closed destinations get no purchase prompt. A valid quote is
not a reservation, proof of hold capacity, or a guarantee against later
market changes. Native board text and timings still need verification.

The convoy board now shows the enrolled captain why a reward is not yet
ready: missing hull, blocked port, pursuing raider, insufficient distance
or not enough checks together. It distinguishes following range from the
closer unloading range. Refreshing the board neither moves the ship nor
adds samples or pays rewards. A ready report is only a current snapshot.

The expanding local story board shows 5 current offers at a time. Use
`-port board 2` for the next page when shown. Each page filters by your
location, resolved stories, rotation and unlock state. Stable story
commands still recheck eligibility; a page is neither a reservation nor
an advance in the story. Existing modal and chat entry points open page 1.

The rice-producing Guangzhou works can commission a durable granary
after Warehouse Accounts and the first works tier. Its steward must
spend 50 gold and 2 actual lawful hardwood lots from the local private
warehouse. Other goods, original inventory items, and any bonded cargo
are untouched. After 2 rounds the local reserve fits 1 additional unit;
the existing recruit/resupply rules still consume rice and treasury funds.
On the next stable production round it also adds 20% rounded down to
public rice storage (at least 1 lot, at most 3), but does not fill it.
The one-time capacity addition belongs to the port and is not paid again
after a capture. This bounded Asia adaptation is not the full world campaign's agricultural
research, crop output, spoilage, or tax model. Native evidence pending.

A 2-port commonwealth can request inter-port rice relief with
`-pact granary transfer` at the receiving harbor. It moves actual stock
from the other port, holds back 2 lots for its residents, charges
1 treasury gold per lot, honors both ports' access and siege restrictions,
and shares the existing relief cooldown. It does not move player cargo
or duplicate rice. Ordinary paid local relief remains a distinct option.

The Guangzhou granary's public-relief story appears only when the
structure is complete and the port actually has at least 3 reserve units.
Keeping relief under the local watch or contracting boats in Quanzhou
unlocks a different follow-up for the exact captain who settled the
choice. No clock advance or free rice is granted when the offer appears.

Audit schema 18 includes each port's granary construction deadline,
reserve capacity and actual rice stock, alongside the requesting
commonwealth's shared relief deadline. Witness a pending build across
save/reload, a completed granary replenished with paid rice, and a
2-port transfer followed by a same-round refusal of a second delivery.
Those steps and the exact native archive identity still require in-game
evidence.

A carrier can resupply a company from its own lawful cargo at the same
open harbor. This consumes the exact first unreserved rice lot, preserves
the bonded prefix, and restores 5 rations without changing local stock
or awarding trade credit. A full company or closed harbor refuses it.
Native cross-berth transfer and save/reload still need a witness.

Audit schema 19 adds an explicit per-captain row for the three original
victory goals converted to milestones. Each has a distinct completion
flag and its original achieved round. Earning one in round 0 is not the
same as losing its saved state. Continuing, saving and reloading after
each goal remains a native acceptance step.

Paid freight now supplies the receiving market with the exact delivered
good up to its existing offer cap. The named carrier surrenders the whole
bonded order to the consignee; goods that cannot fit stay with that
consignee and never reappear on the ship. Payment and the refunded bond
are unchanged. No ordinary sale, route standing, or new local demand is
recorded. Verify wrong-port and embargoed deliveries do not add stock;
then deliver successfully, purchase from the replenished market, and
check the inventory and contract across a native save/reload.

A land company can draw 1 real rice lot from its captain's private warehouse
at the company’s current open harbor with `-company store N`, without a cargo
ship present. The same warehouse-service gate applies and the oldest rice
lot is consumed, not another captain's stock or a market lot. Loaded, hidden,
missing or transferred units and companies with more than 5 rations
cannot consume inventory. The native witness uses a company after its
supply ship has departed and verifies storage and movement through reload.

On a completed truce, unused rice donated to an active campaign returns
to the faction's own still-controlled seat, up to the rice offer cap.
Used rice never returns, an occupied seat gets nothing, and any surplus
cannot be withdrawn or sold by the player as a second payout. Neither
the treasury nor private inventory changes. Other trade restrictions
remain in force. Verify the demobilization and resumed market in a
native save, including a later campaign without inheriting the old reserve.

If a destination closes after booking, the captain can wait for access to
resume or return the exact loaded carrier to the still-open booking port
before the original deadline. `-dispatch return` releases intact lawful
cargo and refunds 6 of the 10 gold bond. No delivery reward, local credit,
market stock, or extra offer is created; opening the destination again
before return, missing the deadline, or moving/marking the cargo prevents
the refund. Native witness: hit a real access closure after one booking,
exercise the return, then reload and confirm it cannot pay again.

Harbor Escorts now earn formation speed from completed real convoy voyages
on the exact enrolled hull: 2% of launch speed per convoy, capped at 8%.
This is separate from patrol gunnery and from personal or faction service.
The per-hull voyage counter in audit row 5 means freight aboard merchant
hulls or completed escorts aboard escort hulls; the layout is unchanged.
A lost, substituted, out-of-position or otherwise unpaid hull earns
nothing. A native witness should escort with one of two otherwise identical
ships and compare movement, damage, progress and save/reload.

`-relic` starts at page 1. `-relic list N` shows at most 6 accessories
per page, retaining the same numbers for claim and equip on every page.

`-relic compare N C` previews all 3 signed changes from the accessory
slot alone, including refinement and the loss of the previous accessory.
It reads the actual companion level and the current wearer, but makes no
equipment, original-bag, cargo, or attribute change. This also corrects
the cache reward lookup to the exact explorer’s 16-slot receipt row so
another captain cannot claim a recovered treasure accessory. Native
evidence needs 2 captains completing different caches and a real swap.

Audit schema 20 includes exact per-captain chart, treasure cache, land watch,
patrol, and freight closure flags, plus active clue stage and known actor
slot. Missing or truncated lists cannot falsely prove a good reload.
An uncatalogued native scout still reports -1 rather than a fabricated
registry ID. This is a verification aid, not native save evidence.

A commonwealth can revise its government form at the qualified capital for
70 personal gold and 12 lumber. It keeps the same treasury, membership,
recognition, pirate-charter status, and relief timer. A smaller treasury
cap cannot silently delete or pay out gold: fund ordinary relief first.
On the next production pass the installed constitution sets the levy;
this never grants an extra batch of revenue. Native witness: change forms
with a member port, an active relief cooldown and a live recognition deal.

The commonwealth can also use `-civic rebuild public` at a disrupted open
capital or member port. It pays 8 from the shared treasury and removes 1
actual hardwood lot on sale at the destination. It uses the same once-only
repair timer as private routes. No revenue or stock is invented, no
private assets are touched, and it competes with relief for scarce public
funds. Native witness should compare both harbors' markets and treasury
before and after restoring the member port.

Freight does not run out once all first commissions are cleared. A verified
first delivery can become a repeatable standing order after 6 rounds, with
Warehouse Accounts, 8 trust at origin, a current board listing and real
room for the full lot at the destination. Accepting sets a separate 18-round
route cooldown even on loss or abandonment. Each trip still requires the
same new lawful goods, live carrier, open endpoints at booking and a 10
gold bond. Standing orders pay 8 less than the first delivery and grant no
trust; market stock and individual ship experience still use the real
delivery. Quote changes after accepting are not retroactive amendments.
Native save/reload of route cooldown and qualifying first delivery remains
to be verified.

Audit schema 21 additionally requires each captain's standing-order mode,
22 first-delivery flags, and 22 exact route cooldowns. A first commission
closed without delivery has no renewal receipt, including when forfeited
or returned for a partial refund. The fixture detects a lost cooldown
without requiring a second actual payout.

A steward can use `-company harbor N` to assign a real supplied company
to an open, unblocked harbor's ongoing shipping risk. It spends 2 rations
up front and reserves the harbor for 3 rounds. The same company, still
supplied and present, must appear at the next qualifying review while the
charter and access still hold. The watch shortens existing risk by up to 3
rounds, which can unblock new convoy departures, but cannot pay a bounty,
add defense points or erase a pirate ban. Native evidence pending.

The native Harbor menu offers a separate Personal Records screen for the
finance statement, dated chronicle and the captain's completed stories.
It rejects clicks originating from another player’s dialog or a button
from the wrong page. Opening/back/close has no clock, ownership, save,
story-selection or transaction effects. Verify readable button layout and
private menus inside Reforged before user handoff.

Native audit schema 23 adds the captain's pending harbor-watch order,
including its company slot, original-handle match, liveness and review
round. It also records the exact watch cooldown and shipping-risk deadlines
at all 11 ports. Compare both sides of a reload before the review, then
observe a valid watch clear its assignment and reduce risk without paying
gold. The parser rejects missing port rows even with a corrected footer
count; automated fixtures are not native save evidence.

A captain can use `-company share A B` away from port to move at most 3
existing rations between their own living, unloaded companies within 300
range. The donor keeps at least its next minute's food and the recipient
cannot exceed 10 rations. A starving recipient recovers marching speed
and both companies refresh their doctrine condition. Field sharing pays
nothing, has no effect on trade stock and cannot substitute for hiring a
local watch or meeting its existing requirements. Verify engine range and
transport behavior in Reforged before handoff.

The private `-route company N` pin finds an owned unloaded company at its
current location, even inland. `-route watch` marks the assigned harbor's
land approach and names the original assigned company. A replacement or
foreign company's position is not revealed. The pins do not move units,
spend rations, or resolve the watch.

`-pact renewalliance` extends the existing reciprocal alliance by 12
rounds for 65 gold and 10 lumber. It requires its final 4 live rounds,
both sides at peace, both original seats still held by their factions
and open to the captain, and 8 home / 5 partner-seat trust. It does
not reset either side's spent relief allowance or alter unrelated
treaties. Expired alliances must be negotiated normally.

Native audit schema 24 additionally records all 5 factions' stored ally,
deadline and spent relief, plus the effective partner. This can detect
a one-sided deadline or a replenished aid allowance across save/reload.
Its offline fixture is not evidence that a native save was taken.

`-market notes N` at 6 merchant standing compares the captain's own
recorded bids for one good at previously observed open markets. It shows
age in council rounds so a stale bid is not mistaken for a live remote
quote or a guarantee of demand. Viewing notes does not refresh the
quotes, record a visit, affect stock, or grant trade access.

Native audit schema 25 adds all 4 companion progression records, including
empty slots. Each record captures the native level, bound allocations,
mastery and actual base attributes without item bonuses. The exact
before/after readback detects either a ledger rollback or a lost native
attribute after reload. Verify a fallen companion's same-handle recovery
and an accessory transfer in the native witness; fixtures do not
substitute for an actual save.

The linked 1613–1616 fixture executes the compiled story catalog and
actual choice, travel settlement and dated milestone functions. It
compares both receipt choices, verifies the market does not change
before the authored date, checks that 1616 applies once, and watches
only that temporary adjustment expire. This checks the authored
cause-and-effect in the script, not native pacing.

A steward can explicitly donate 1 lawful rice lot from their local
private warehouse to an open, unblocked harbor's public market shelf.
The donation consumes the actual lot or changes nothing when the shelf
is full. It cannot take bonded freight, add free military reserve
points, or award profit, money or trust.

A captain can preview the timer, bounty and remaining attempts of a
local muster-board encounter with `-watch preview N` without spawning an
opponent. They can also abandon their own active watch, removing only
its scripted threat. Abandonment does not refund the attempt or pay
the bounty. Other captains' watches and the separate steward shipping
watch remain unchanged.

Schema 26 separately witnesses the bounty encounter and its 11-port
attempt record. It compares timer, exact registered company slot,
scripted threat liveness and used attempts without exposing handles.
This distinguishes a real encounter from a steward's shipping watch
and identifies a reset that would otherwise let a captain replay it.

Occupation explicitly requires consecutive supplied, unopposed council
rounds at the actual post. A supplied defender arriving mid-hold resets
the hold phase rather than letting the attackers capture immediately
after the defender leaves. Even when scripted resistance reaches zero,
the first unopposed hold cannot be credited while defenders are present.

Founding, federating and releasing public rice must honor the same open-port
authority as trade, including original-map war restrictions. Founding and
federating also reject a blocked harbor at 5 pressure. Verify denied actions
leave ownership, treasury, rice stocks, charges and cooldown unchanged.

The ordinary starter-story route network connects all 11 harbors without
waiting for rotating notices or unlocking a history gate. Ryukyu now gives
a direct return lead to Tainan, and Pasalun gives a lead into Hue. This is
story-availability and directed-route coverage, not a terrain or elapsed
gameplay claim. Verify both routes with normal travel in Reforged.

When a local story board is empty, the read-only next-action panel can
point the captain toward up to 3 already charted harbors with current offers.
It never reveals an uncharted destination or another player's options, opens
a story, takes payment, or grants chart credit. Verify the panel and the
suggested route pin in Reforged.

Audit schema 27 adds an explicit stored, refined and equipped state for all
21 accessories in receipt version 29, including empty slots. It checks that no companion has two
accessories assigned and that the full slot state matches the earlier
collection summary. Verify before and after a same-harbor transfer and native
save/reload. Synthetic fixtures do not establish the native result.

At the exact carrier's current harbor, `-market margin N` previews the next
lawful unreserved lot's live bid, original acquisition cost and resulting
margin, including losses. Unknown cost is labeled. Refusal on closed ports,
zero demand, reserved-only holds or a contraband next lot spends nothing.
Verify a normal sale immediately after the preview and compare its actual
net proceeds; the preview neither sells nor locks the price.

If a booked destination closes while the deadline remains live, the private
`-route return` pin points the original carrier back to the open booking
harbor, only with the required lawful bonded lots. A pin neither changes
orders nor refunds the bond. Verify that the real `-dispatch return` still
requires that same carrier and cargo to arrive before expiry.

A present engineering appointee cannot cancel post-capture production loss.
Before the reconstruction deadline, baseline works lose 1 lot and produce no
ordinary revenue; the specialty resumes when normal production returns.

`-route story` uses the exact original traveler and marks the destination
berth for a ship. If that traveler dies or changes hands (including a
captured hull), the pin refuses rather than directing the player to a
route they cannot settle. Checking the pin never abandons the story or
changes its receipt. Exact Reforged display remains to be exercised.

Peacetime reserve recruitment also waits for the harbor's reconstruction
period to end and pressure to fall below 5. This applies to the shared
disruption clock from either native sovereign transfer or customs conquest.
A denied muster consumes neither market rice nor treasury gold. At the
deadline a safe harbor can recruit normally; an active front's existing
reserve-wave rules are unchanged.

At the exact friendly faction seat, a captain can use `-company convoy store`
to move 1 existing private warehouse rice lot into the active offensive
campaign's shared reserve. The current seat must remain controlled and open;
warehouse access, physical presence and the reserve cap are checked before
spending. This is an alternative to hauling unreserved rice in a vessel,
not a way to move or sell a bonded shipment. No proceeds or trust are paid.

When both factions have different objectives, `-route front` still marks
the preferred campaign target; `-route defense` marks the inland post under
threat at your own port. The war brief lists a second front rather than
hiding it behind your own offensive objective. It cannot mark a routed,
ended or already-lost defense and never moves units or issues a war order.

Hue can now export surplus hardwood to Nagasaki, while Nagasaki supplies
sailcloth to Hue at longer, staggered intervals. That connects both
previously unserved harbors to the autonomous import and escort network.
The existing source stock debit, actual berth arrival, shortage/capacity,
blockade, raid and exact-escort checks apply. A connected static water
corridor does not establish that either route completes within the live
voyage window; exercise both round trips in Reforged.

Port-yard refits and repairs, haven maintenance, and local ship recovery
use the same exact-hull assignment check. An Escort attached to an active
merchant convoy or patrol cannot use these services to change its stats,
repair or jump position. Another unassigned hull is not blocked merely
because its captain has a mission active. Refusal spends no treasury,
stock, cooldown, fitting or recovery allowance.

The five optional `-hc` starter contracts now have direct JASS regression
coverage for payment-once, target ownership, enemy filtering and lumber
accounting. In the beacon round trip, a sampled discontinuity over 650 map
units resets both unfinished travel legs. Distance gathered before the jump
cannot qualify a stationary captain as having reached a beacon or returned.
The original start position remains the anchor; a clean round trip can still
be completed. This is simulated travel coverage, not a native timing claim.

Muster is transactional even when a free roster slot still points to a living
transferred company. An engine spawn failure refunds the gold and lumber and
preserves the previous company's movement, doctrine state, and tracked
rations. Only a real replacement clears the former slot and installs the
new unit's base stats and initial rations. A direct JASS fixture covers failure
then retry; native ownership transfer is not exercised.

### Paid coastal survey circuits

Select the commissioned Ryukyu Signal Cutter at the Ryukyu berth and
open its coastal survey controls. Chart both harbors and fund the relevant
institution before buying the outfit: course 1 uses the Coastal Signal
Schools and Tayouan (30 gold, 4 lumber); course 2 uses the Relay Office
and Manila (50 gold, 6 lumber). Both start and end at Ryukyu. Completing
both opens the Nagasaki–Quanzhou circuit (75 gold, 10 lumber before
discounts), subject to charts, open ports, and the required institution.

Use the cutter's controls to mark the next berth and record arrival, then
repeat at each stop, including the return to Ryukyu. No chat command is
needed. Only the original living, owned, unassigned cutter at the exact
open berth can record a stop. Each of the first 2 circuits records 1 bounded
navigation service; the third records 2. No freight, cash, or trust reward
is granted. Abandoning clears the order without refund or service. The
Ryukyu shipyard can close a lost cutter's order. The offline regression
covers the third circuit from the ship action handler, rejecting skipped,
closed, or stale stops and ownership transfer without awarding twice.
No abstract provision model, direct portal travel, or native verification
is claimed.

### Shared settlement attribution

A captain may complete their personal local commission after another
captain has already settled the town's shared outcome. This still records
the chosen personal branch, trust and payment once, but never prints the
unearned shared-world narrative in its completion or journal entry. The
first shared resolution records the actual captain and branch. A stale
reconstruction episode cannot gain attribution retrospectively when another
captain completes it. Private-only branches retain their full outcome text.
Source and packed handler checks cover opposing and matching branches.

### Original infantry and the shared offensive front

Two eligible original infantry from an active faction can now support its
contested inland assault. Their captain must place actual living, visible,
unsummoned troops at the post. The attacking column must already have its
ordinary rice supply, be physically present and still need help overcoming
resistance. If no commissioned company or sortie is contributing, the
posted infantry can consume 1 additional existing campaign-reserve lot and
add 1 resistance damage. The war brief explains the cost. The reserve may
be filled via the existing exact rice donation, not a duplicated stock.
No personal reward or new experience credit, extra unit, civilian rice debit,
native attack-stat change, or automatic capture occurs. In each of four
modeled runs the actual council, warehouse donation, original troop
classification and shared company support act on one live front. The
company has priority; transferred infantry or only enough rice for ordinary
supply gives no additional support. Native combat and display remain untested.

### Inherited item and neutral action text

The private base also stores inherited item names, tips, extended tips and
descriptions in a separate item profile, not only the map script or native
ability profile. The rebuilt world-gear candidate now corrects 1,226 of
those visible fields to Traditional Chinese and both Simplified Chinese
neutral customer-selection fields. Item text retains numerical modifiers,
the original two-digit trade-name prefix consumed by the legacy market,
format tokens, section identifiers, artwork, hotkeys and button positions.
Proper-name spelling and intentional forms such as 干戚, 于慎行, 沉 and
占卦 are not indiscriminately converted. The exact private archive
verifier checks the two localized profile members against the pinned
original; the mechanical map script and object data remain unchanged.
This is a scoped text correction, not a claim of native display or that
the entire original game client is localized.

### Native silk and porcelain sales affect the same local demand

The 8 inherited market stalls mapped inside verified named coastal city
regions now share a bounded demand effect with the modernized wharf. A
genuine sale of original silk or porcelain, settled with a positive native
premium, satisfies 1 lot of the matching harbor demand when any remains,
at most once per commodity and council round across all captains. Current
merchant standing is still awarded by its existing rules, including the
3-market cap. The existing native cash, item, charges and market prices
are not rewritten, and the receipt cannot mint cargo, restock goods, reserve
freight or pay again. Unmapped stalls, nonmatching goods and fake items
have no demand effect. The compiler verifies the exact initializers,
named city region and goods table, rather than assigning a nearby city.
The new demand affects normal marginal wharf bids through existing rules.
This is a one-way bridge, not conversion of the original physical item.

### Outfitter purchases are tied to the active selection

The backpack and supply outfitter binds its quote to an exact living
captain at the actual shop. Changing to an unrelated unit, selecting
multiple units, or binding a different company or vessel immediately
invalidates payment, even if the earlier captain remains standing at
the shop. The list and confirmation close and discard their exact
button and price handles at the next context refresh (or when the
player closes the page). Selection of the shop or its visiting
captain remains valid. A stale click cannot buy or upgrade a bag,
consume a supply or charge the earlier character. Actual source and
packed modeled vendor click tests cover purchase, upgrade, cancellation,
selection change, automatic dismissal and repeated stale clicks.

### Full hero roster equipment capacity

The old expansion ledger allowed only 12 characters per player, even
though 12 distinct original stock hires and 4 expansion companions plus
the starting captain may need separate records. Paid-world storage now
allows 24 exact hero records per player. The first 12 retain their
existing index and every old bag and worn-item key. Additional heroes have
disjoint record, bag and worn-equipment keys; high keys use the paid sparse
table rather than exceeding native array bounds. Gear effects, periodic
rest, and abandoned-hero item recovery traverse the same expanded roster.
A bounded allocation cannot take the 25th hero's money; existing heroes
retain their own record. Tests check all 288 records across 12 players,
all 51,840 logical paid storage positions, 1,728 physical worn-item keys,
and an extra hero wearing and recovering its exact item without cloning.
This preserves old key assignments but does not establish cross-version
save compatibility or native performance.

### Shared current-visitor authority

Expanded local service pages use the common local-port check. A bound
wharf, school, warehouse or council visit no longer retains authority
after selecting an unrelated unit or multiple units, even if its
original visitor is still nearby. Exact ship and company pages likewise
require the actor that opened them. A contact or its actual visitor
remains a legitimate single selection; the original unbound path still
works where appropriate. Quest accept/return checks also reject an old
contact session when selection changes. A wharf chart inquiry may prefer
a different scout only when the player selects the wharf or that scout,
not silently rebind a selected carrier. The coupled Guangzhou witness now
uses the real local-port and quest-session handlers, verifies no stale
trade debit or quest payout while another unit is selected, and proves
normal exact-visitor continuation. Both local authority and exact vessel
guards run against the packed script. Native event ordering is not claimed.

**Additional inherited ability vocabulary, 22 Dec:** The second scoped pass
corrects 298 more visible lines in the exact prior HumanAbilityFunc profile,
including combat and equipment words such as 眩暈, 劍, 槍, and 鏈. No neutral
ability line changes from the prior build. The prior and final packed JASS,
lobby, object data, upgrade and item profiles are byte-identical. Both
item and ability paths preserve rawcodes, non-display fields, numeric
tokens and formatting. 620 source tests and 51 modeled packed checks passed;
native localization and opening remain unverified.

**Original research discoverability:** Eight inherited research descriptions
now explain actual verified native effects and the connected expansion
mechanics on the existing research buttons. Building Craft describes the
engineer recovery benefit; the four tradition tracks distinguish original
unit life/attack from commissioned-unit attack, and naval tradition names
the pilotage credit. The build verifies the exact 14 native UpgradeData
effect families before replacing text. Existing names, upgrades, cost, level
and object data remain unchanged. 622 source and 51 modeled packed checks
passed; native opening remains unverified.

**Original local quest reputation:** Five genuine native quest completions
(two local trade deliveries and three combat quest turn-ins) now contribute
to the same expansion port trust ledger at Guangzhou, Quanzhou and
Nagasaki. The base functions and exact original receiver locations are
verified against named city regions; only post-settlement observers are
inserted. Each original player gains the local recognition once per quest,
not another gold, item, XP, or religious affiliation award. Two distinct
Quanzhou completions with Warehouse Accounts research now meet its
existing warehouse trust requirement, while closure, a different player,
or missing research still prevent access. 625 source and 52 modeled
packed checks passed, with native re-entry/save unrun.

**Equipment comparison in the selected captain's sheet:** Selecting an
eligible bag item for equipping now shows its actual conditional effect
and the currently worn piece's conditional effect in the existing detail
line, alongside the existing item/slot confirmation. Selecting a worn
piece for stowing shows its effect. The display covers all 12 authored
gear types; no generic rarity score or extra stat is awarded. It reads
the exact same item handles as the transaction, clears a stale staged
comparison, and does not move or spend anything. 627 source and 53
modeled packed checks passed. Native text fit and selection are unverified.

**Packed script declaration order:** The original Asia script has no direct
forward function references. The earlier integrated candidate introduced
2 references from the existing local-origin diplomacy handler to a later
world-service helper. The builder now relocates exactly 3 unchanged
helper definitions and preserves every earlier function body and call
site. The new archive verifier rejects duplicates, direct forward
references, and unresolved authored function symbols, ignoring quoted
strings, rawcodes, comments and external native calls. It checked 2,859
map function declarations and 7,557 direct map-script references in
the exact candidate. 631 source and 53 modeled packed checks passed;
this is structural verification, not pjass compilation, and does not
establish the cause or resolution of the actual Reforged startup incident.

The unchanged exact archive also passed argument-count checks for 6,212
resolved direct map calls and 1,345 map callback references. The checker
counts nested argument lists without treating commas in quoted strings
as delimiters. No mismatch was found in the private original or candidate.
632 source checks pass; the prior packed gameplay checks remain applicable
to the same unchanged archive bytes. Native API types and runtime remain
outside this check.

**Actual inherited timber item and starter sequence:** The pinned original's
trade table and item profiles identify I014 as red wine and I00H as timber.
The Portuguese captain first delivers wine and receives a gold reward and
a request for timber; a subsequent timber delivery grants a new ship and
an item. The original conditions, debits, dialogue and rewards were correct
and are retained. The expansion had attached its timber-related follow-up
receipt to the wine quest and used the wine rawcode for physical civic
reconstruction. The receipt is now attached only after the actual timber
delivery awards the ship and item, and reconstruction uses real timber.
Red wine, unrelated quest items and a charged stack cannot fund physical
reconstruction. The archive verifier compares all 8 native quest function
bodies with the exact original plus only the appropriate receipt. The
original archive remains untouched. Native play and item collection unrun.

**Physical reconstruction through the actual council:** The physical timber
action now uses the council's exact bound visitor when the player selects
the council building. Previously the selected neutral building could not
own the player's timber, so the option was hidden. The same shared
current-local-port check revalidates the visitor and the selected council
or that visitor, distance, ownership, and the exact item before payment.
An unrelated or multiple selection, changed visitor, or departure cannot
consume an earlier quoted item. The prior direct actor path remains valid
when no local service is bound. Modeled source and packed controls cover
a council selection, stale selection, out-of-range visitor and actual
successful reconstruction without consuming wine or duplicating charges.
633 source and 54 packed checks passed; native UI remains unverified.

**Original and acquired vessels at sea:** The existing contextual ship
control now offers a read-only hull and cargo report for any singly
selected owned living naval unit, not only the original starting hull.
At a valid berth the existing ship-service route keeps priority; when
that route is unavailable, inspection uses the selected hull's real
inventory and exact freight manifest without spending, moving, or binding
cargo. The native starter command delegates to the same report after
its own exact starter-handle check. Later original reward and purchased
ships need no new command-card ability that could conceal their existing
skills. A changed selection, foreign or dead ship cannot dispatch the
report through a stale prompt. 633 source and 54 modeled packed checks
passed; actual native prompt rendering remains unverified.

**World guidance rather than typed commands:** 41 authored Traditional
Chinese notices now point directly to the relevant wharf, ship, hero,
local contact, shipyard, school, or existing journal. This includes
ordinary market quote/manifest notices, chapter/quest tracking, ship
commissioning, charting and story traveler guidance. The command aliases
remain valid for compatibility, but these messages no longer ask the
player to type them. No handler, command token, reward or map data
changed. Other optional legacy help text still needs review. 634 source
and 54 modeled packed checks passed; native controls still unverified.

**Remaining ordinary command guidance:** The follow-up pass replaces the
remaining 57 ordinary typed-command guidance messages (including the
dynamic war briefing's assault/relief fragments) with natural instructions
and status text for existing council, company, warehouse, ship, inventory,
and journal functions. All four catalogs used by the paid world build are
now free of ordinary chat-command references in visible translations; only
the explicitly labeled optional solo damage-protection diagnostic retains
its command. Input aliases remain unchanged. The translated war briefing
continues to distinguish attack from relief. 635 source and 54 modeled
packed checks passed; native presentation and full click play remain unrun.

**Inherited diplomacy and camera after removal of the launcher:** The old
command adapter was present, but its original diplomacy opener had no
reachable world click. The original camera adjustment was also stranded in
an old records page. The actual wharf now offers the original camera
adjustment, and the actual council offers the original faction relations.
The latter uses the same nonmodal contextual panel, with named target
buttons after choosing alliance or war. Exact original action bodies are
witnessed after the existing war-receipt bridge, extracted into one shared
commit function, and called by both inherited command dialogs and new local
buttons. The same unilateral alliance and bilateral war behavior is retained;
the original player slots, self exclusion, and target availability still apply.
The new council path verifies the same visitor/site on each step and consumes
all sibling buttons before dispatch. The original native dialog remains
available through its compatibility command, never through an expansion
control. Twelve inherited display notices now point to the actual wharf,
council or nearby original clue reply, rather than requiring chat input.
635 source and 54 packed modeled checks passed; native presentation unrun.

**Optional journal on an actual hero:** The launcher removal left the
read-only captain's records reachable only through a compatibility command.
The existing single contextual control now offers 船長日誌 only for the
exact selected owned living, visible, non-illusion hero, when no equipment
sheet is open. Selection alone opens nothing. The same optional records
page now links directly to the dated chronicle and the owner's closed
stories. All actual transactions still start at their own locations or
units. The synchronized prompt snapshots both actor and action family;
a stale reply, ship or journal label cannot dispatch a different family
for the same actor after its circumstances change. The packed control
checks exercise the same actor's journal-to-clue and clue-to-journal
transitions, closing a sheet, and rejecting a fallen hero. No native
rendering evidence is claimed.

**Residual original native labels:** Reviewed the actual packed spell and
item names after the previous Traditional Chinese pass. A further 162
visible HumanAbilityFunc lines (including original inventory slot names,
ship crew cabins, captain abilities and combat text) and 2 original item
balance labels now use Traditional Chinese. The new vocabulary is scoped to
visible fields and witnessed terms. Ambiguous characters in proper names,
quoted classical wording, original trade prefixes, order strings, rawcodes,
button positions, art paths and numeric effects are unchanged. The exact map
script and AbilityData table are byte-identical with the previous candidate;
no new gameplay or native rendering claim.

**Original yard access without stock displacement:** The real wharf now
provides a local `本船船塢服務` action for any eligible moored original or
commissioned hull. This uses the exact existing hull and an actual
registered, currently accessible shipyard at that same port; closed ports,
missing/foreign yards and distant or wrong visitors do not expose it.
No original shop button is displaced and no duplicate yard is created.
The existing shipyard dock handler owns every binding, repair and fitting.
The wharf-origin repair/refit confirmation remembers the originating
wharf, exact hull and actual yard site: a changed selection, closed port or
replaced yard invalidates the quote before payment. The separate native
command-card development fixture also exposes this same action from the
wharf via a sixth zero-cost input token. It is a local route for original
hulls whose native card has no safely witnessed free command slot. Native
button visibility and live control behavior are not verified.

**Mixed-fleet merchant escort:** Original armed hulls (the same 6 verified
native warship types used for port screening) may register at their actual
berth and select a live merchant convoy through their local ship service.
Civilian originals do not acquire patrol, privateering or escort powers.
The existing convoy route, cargo and destination settlement remain shared:
the exact enrolled hull earns the normal delivery gold and trust once,
but old ships do not acquire commissioned-ship XP. Capture or death
cancels that exact enrollment immediately even between periodic checks.
An active original-hull slot cannot be rebound to another ship.
661 source and 82 modeled packed checks passed; native Reforged not run.
The original escort's exact active enrollment also opens its voyage page
while at sea, without pretending another ship's berth exists or re-registering
its hull. A lost, foreign or replaced enrollment is rejected again at use.
This control is covered by both source and packed models.
A selected ship's local voyage page can operate only its own matching escort
enrollment. The panel hides another hull's order and rechecks the exact
registry key, captain, hull and valid assignment at commit; the explicit
captain-wide registry remains available. Cross-hull original/commissioned
withdrawal attempts fail in the source and packed fixtures.
The same local authority applies to patrol/prize pages: a different ship
cannot preview, cancel or commit another ship's boarding decision. The
exact current patrol key, live owned hull, and existing prize preview
checks still govern the real transaction; captain-wide registry remains
available. Both source and packed controls cover the wrong-hull case.

**Physical research visits:** Both civic and specialist tuition now use
the exact bound registered school, same local living visitor and open
harbor at commit. Being at the same city, a different service, an absent
school, changed selection, or a far-away visitor is insufficient even
through legacy chat aliases. Other faith policy remains at the council.
Specialist detail can mark the actual registered school's position;
missing/hidden/wrong-port sites produce no fake marker. This shares
existing tuition and unlock logic without changing prices or progression.
662 source and 83 modeled packed checks passed; native gameplay not run.
After successful specialist tuition the funded detail stays open and can
mark its actual unlocked wharf or muster. Only a matching reciprocal
institution/dispatch/company catalog relationship and live registered
service are eligible. Marker does not book freight, hire troops, spend
resources, or waive sponsor/rank/other transaction conditions; verified in
the same tuition model and packed replay. All 662 source / 83 packed
checks passed; native client not run.

**Personal story continuation:** The actual destination clerk prioritizes
eligible personal branch-linked sequels before unrelated notices and puts
remaining offers on the same pages without duplicating entries. A successful
click-to-settle completion announces the exact available follow-up title at
that clerk. Wrong parent result, another player, closed harbor, missing or
departed clerk session and already-completed sequel cannot produce a cue.
No automatic acceptance, reward or travel. The 4 opening parent choices
and both sequel outcomes were modeled in the source and exact packed
story tests; 662 source / 83 packed checks passed. Native Reforged not run.

**Informed story commissions:** Before accepting each branch, the real
clerk displays destination, actual upfront cost, completion payout, net
gold/lumber and trust at the origin harbor. Public effects are described
only while unclaimed; a later captain sees the actual shared outcome
already chosen, with personal payout and trust still available. Personal
warehouse/freight privileges retain their own description. This is
read-only quotation of existing settlement data, not a changed reward or
cost. Actual 4 sequel catalogs (8 branches), prior third-party settlement,
and personal benefit are covered in source and packed replay; 663 source /
84 packed checks passed. Native gameplay not run.

**Committed traveler ownership:** The exact outgoing traveler now ends
its former captain's paid local commission using the existing
abandonment cost/trust rule when ownership is lost. Recapture cannot
revive it; a different captain can pay for their own commission without
inheriting the old one. Death clears every exact stale binding
defensively and never closes another traveler's commission. Unchanged
ownership does not cancel. The commitment notice explains the rule in
Traditional Chinese. 664 source / 85 modeled packed checks passed;
native gameplay not run.

**Native command on acquired hulls:** The normal paid-bag world build
now reuses the existing starter command on the 6 exact compatible
acquired original classes, not only the isolated shop proof map.
Preserves the original starter route, selection/ownership checks,
existing hull abilities and exact selected-hull contextual fallback.
Incompatible hulls retain the old service path. Failed registry insertion
rolls back the acquired ability, and an observed conflicting command
removes only the registered addition. No extra shop item or settlement
stock is installed by this change. 665 source / 89 exact modeled packed
checks passed, including actual native cast dispatcher with stubbed
game natives. The separate shop-token proof map remains unverified in
Reforged; no native visual or gameplay success is claimed.

## Final Asia offline scope witness

The intended normal paid-bag world candidate has 11 port approaches,
59 registered service anchors, 263 optional stories (526 written branches),
49 dated openings, 9 recruitable company profiles, 6 commissioned vessel
classes, 10 specialist institutions, 26 freight dispatch definitions,
12 physical equipment types, and 115 authored art members with 36 checked
skin bindings. The original calendar runs beyond the last authored date.
These are source/archive counts, not a measured native playthrough.

The latest focused packed replay additionally exercises the real three
independent coastal council assents (invalidated by changed war or seat
authority, one ratification payment, reciprocal credit), public faith
grants and personal conversion gates, and 2 divergent early-to-late
campaign paths with the same wallet and journal. It reads the actual
segmented packed story/history catalogs after modeled boot. Results:
665 source checks, 94 exact packed-script checks. Combined campaign
fixtures use explicit seed conditions and clock advances, not a native
pacing or save/reload claim.

No global launcher is installed. Main local services use the exact
selected contact and eligible visitor with a nonmodal contextual view.
Native starter and 6 compatible acquired hull commands are installed;
the separate experimental shop-token proof is not in the normal build
because attempted native stock registration cannot establish visibility
or preserve direct selection in all cases. Original h00Y yard stock is
unchanged. Original level 100 remains, with late mastery rather than an
unsafe cap increase. Global geography, general-purpose world-only
mechanics and privileged developer-only controls are outside this
Asia derivative. The owner's native-test waiver does not imply native
rendering, gameplay, reload, or multiplayer has passed.
