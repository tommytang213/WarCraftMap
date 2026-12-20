# Age of Sail Asia: Harbor Trials

Standalone Warcraft III map built as a private derivative of the supplied
Asia map. The original map and the Age of Sail: The World campaign are
unchanged. The public branch stores authored source and build instructions,
not the original map, a derived archive, or either game's save files.

**Current status:** executable map script and deterministic archive pass static
and simulated gameplay checks. The latest candidate has not been played or
saved and reloaded in Reforged. This is not a player handoff.

For the planned private handoff, finish the agreed scope, get an independent
source review of the exact candidate revision, resolve verified serious
issues, and rerun the complete offline checks on that revision. See the
[handoff scope and original/new integration matrix](HANDOFF_SCOPE.md). The private
handoff does not require a native Reforged playthrough or native save/reload;
record both as not run. A deterministic build and script tests do not prove
native gameplay, and the player is not required to run a QA checklist.

## Start here

Click **港務選單** (Harbor menu), the visible button in the game. Use **What can I
do here?** to mark Guangzhou's land approach or sea berth if you're starting
out. Then move a unit there and open **Local stories**. All new menu text is
Traditional Chinese.

| To do this | Open from the harbor menu |
| --- | --- |
| Start local quests, book freight, or search for treasure | Voyages and exploration |
| Buy or sell, store goods, read price notes, or manage your bag | Trade and storage |
| Commission ships, send companies, or outfit companions | Fleet, companies and companions |
| Fund research, negotiate treaties, or manage a port | Government and research |
| Read old decisions and dated events | History, accounts and journal |

Normal Warcraft **Save Game** is the intended way to persist a session.
The menu doesn't save or pause the world. This guide describes the current
development revision; it does not retrofit the older private download. See
[click-to-play acceptance](CLICK_TO_PLAY.md) and [the original control audit](ORIGINAL_CONTROL_AUDIT.md)
for inherited paths that are not yet covered.

<details>
<summary>Optional chat shortcuts for existing players</summary>

`-harbor menu` opens the same visible menu. Older aliases such as `-port`,
`-market`, `-dispatch`, `-ship`, `-company`, `-chart`, `-crew` and `-prize`
remain available. They are not the intended controls for normal play.

</details>

## Development checkpoint: Harbor Ledger

The base factions, terrain, assets and game rules remain. Open **What can I do here? → Starter contracts** to preview, accept, track, claim, or cancel one of the 5 Harbor Ledger jobs, or buy the optional starter permit. The aliases below are optional:

| Optional shortcut | Objective | Outcome |
| --- | --- | --- |
| `-hc1` | Chart 2,200 units of travel with a living hero. | 38 gold, 6 lumber. |
| `-hc2` | Defeat three hostile non-structure units. | 46 gold, 10 lumber. |
| `-hc3` | Put 20 lumber into breakwater repairs. | 58 gold; materials are consumed. |
| `-hc4` | Reach 1,400 units out with a hero and return near the start. | 52 gold, 12 lumber. |
| `-hc5` | Add 25 lumber to your reserves after accepting. | 36 gold, 7 lumber; reserve stays with you. |
| `-hc charter` | Put 35 gold and 15 lumber toward a warehouse permit. | +8 lumber on each of up to three subsequent payouts. |

`-hc` shows the board. Use `-hc status`, `-hc claim`, or `-hc cancel`. Only one
contract may be active per player, each can be paid once, and none ends the map.
The route contracts track the lowest-handle living hero owned at acceptance and
discard large instant positional jumps. Losing the tracked hero voids the route.
The charter must be purchased with three eligible contracts still unpaid.
Ledger text is Traditional Chinese; third-party base localization is unchanged.
Content and tuning live in `scenario/contracts.json`; the build compiles them into the map.

The 5 original POC contracts form a separate travel, combat, and resource loop.
The additional systems below are not prerequisites for starting them. The offline suite checks payouts and travel accounting; no native
playthrough is required for the private handoff.
Current state lives in ordinary Warcraft game memory; save/reload, multiplayer
and balance are not verified by the package build.

## Development checkpoint: Port stories

The prototype adds 243 optional stories with 486 branches at 11 named harbors.
Start at Guangzhou with a private land or water pin (`-route start` or
`-route start sea`); the pin does not reveal chart rewards or move units.
At a harbor use `-port` for its board and `-port <number>` for the briefing.
Choose `-port a` or `-port b` and pay listed costs at origin. At the listed
destination, bring the exact unit named when you accepted. `-port finish`
records the outcome and pays the reward. Another unit cannot complete the
route; losing the traveler closes the story without reward. You can
instead use `-port abandon` to close it without a payout and lose 1 local trust.
`-port journal` reports the number of closed stories and `-port log <number>`
rereads an outcome. Resources, local trust and recorded outcomes change in
game state; descriptive events don't claim to alter inherited scenery.
Some stories appear only when local works, wartime conditions, independence,
or a dated milestone make them relevant. All 11 harbors have authored quiet
and urgent offers selected from actual reconstruction, shipping risk and rice
stock. Some choices change lasting access and convoy service, not market stock. The private candidate checks land
approaches, ship berths and roadsteads separately. Native movement and
save/reload still need independent validation.

These systems are work in progress; this is not a full playtest handoff. See the
[acceptance matrix](ACCEPTANCE.md) for remaining mechanics and evidence.

## Development checkpoint: Coastal markets

`-market` at a harbor lists 6 goods, port-specific buying/selling prices,
and available lots. `-market buy <number>` / `-market sell <number>` trade one
lot. The first purchase binds the 12-lot mixed cargo allotment to the unit
visiting port; take that same unit to a new market. `-market cargo` shows its
current manifest. Losing the carrier loses its cargo. Each port replenishes
one lot per stock or demand slot every 150 game seconds, up to port-specific
caps. Local trust of at least 8 unlocks a better price; poor standing raises
buying prices. Static price validation rules out same-port buyback profit
even at favorable standing. In-game sailing and economic balance are unverified.

## Development checkpoint: Fleet and companions

`-ship` lists shipyard offers and your own registry. Commission a Coastal
Packet transport or Harbor Escort (requires local trust), select a specific
ship number, repair it, and buy non-stacking hull or rigging refits. A victorious
Escort can buy broadside drill. Optional harbor patrols pit the selected Escort
against a bounded raider encounter: only that ship earns progress for a victory,
and each player can claim each yard's patrol once.

`-crew` lists 4 named heroes recruitable at Guangzhou, Quanzhou, Ryukyu, and
Manila. Each can be recruited once per player and commanded alongside the
others. At the companion's home port, buy Marine or Pilot pieces for 2 gear
slots; matching pieces grant a set bonus. Replacing a piece removes the old
effect rather than stacking it. The map uses stock hero and ship visuals.
Stock runtime rawcodes, hero recovery, balance and save/reload still need native
evidence. These interactions are not a claim that all locked campaign mechanics
or all ship categories are covered.

## Development checkpoint: Charters and exploration

At any of the 11 harbors, `-civic` opens the local council. Build trust through
stories and patrols, commission a steward charter, and fund local works to
increase supply of that harbor's specialty good. Collect bounded proceeds at
the site. 3 research tiers taught at different local institutions unlock the
3 works tiers. Local savings can be deposited and withdrawn only at the same
port. The council charter does not transfer the inherited faction's units or
ownership of the base map city.

`-chart` tracks harbor discoveries. Record a landing with `-chart visit <number>`
and check `-chart journal` for discoveries and recovered caches. 3 clue routes
lead to 6 caches, including 3 routes with required intermediate approaches. Take a clue at its origin, then bring the same scout to the
destination to search. Each treasure pays only once per player.

## Development checkpoint: Factions and hero careers

Choose a Merchant, Pilot, or Factor background with `-pact` during the first
3 minutes. 5 local associations hold authority over harbor trade. A commission
awards a faction title; enemy markets bar commissioned rivals but remain
available to neutral captains. Rival authorities independently go to war,
pressure exposed ports and declare truces. Local stewards can fund defenses.
Negotiating a truce reopens both markets. A wartime letter names the opposing
faction, expires after 8 council rounds, and can be spent once on boarding or
an eligible local escort victory. Use `-pact letters` to inspect it. Those are Harbor Trials
trade jurisdictions, not a transfer of the inherited Warcraft factions or
units, and not a claim that these fictional associations were sovereign states.

`-hero status` lists earned points for each companion. Allocate with
`-hero str <id>`, `-hero agi <id>`, or `-hero int <id>`. Points come from normal
hero levels, with a bounded per-stat cap. `-hero revive <id>` is a paid service
at that companion's home port and attempts to revive the original hero handle.
The exact client must still verify that revival preserves gear and stats.

## Development checkpoint: Freight dispatches

`-dispatch` shows the current board. There are 22 authored freight orders at
11 ports, two offers per port that alternate every 3 game minutes. Load the
specified goods, post a 10 gold bond, and deliver with the same carrier.
The board reserves the required lots and won't let you sell them elsewhere.
On-time delivery consumes the cargo, returns the bond, pays the offered gold
and grants destination trust. The destination market receives those goods up
to its stock cap. An embargo can prevent a delivery; a missed window,
abandoned order or lost carrier closes the offer without paying out.

## Build and verify

Requires Python 3 and the original map supplied privately. Its SHA-256 must be
`9b0ef14cf0f10ce23790d7fefb5dffe8c704ba76efaf792dcaf2c42121370904`.
Start from the exact reviewed source commit. A sparse checkout must include
these repository-relative directories, not just the POC folder:

- `maps/historical-world-rpg/asia-playable-poc`
- `maps/historical-world-rpg/_shared` (the archive reader)
- `maps/historical-world-rpg/age-of-sail-world` (regional evidence used by the tests)

Run the commands from the POC directory. Keep both maps outside the checkout.
The tracked `build-manifest.json` describes the older private handoff, not
the in-development world-integrated build. Do not use it as a release receipt
for newer source. This branch is not a player-ready replacement.

```sh
python3 -m unittest discover -s tests -v
python3 build.py /path/to/private-base.w3x /path/to/private-output/AgeOfSailAsia-HarborTrials.w3x --authored-assets /path/to/art-bundle/manifest.json
```

Use the exact hash from the build receipt for the separate source and pathing
checks. Provide trusted local `pjass`, `common.j` and `Blizzard.j` files:

```sh
python3 tests/verify_private_candidate.py PRIVATE_CANDIDATE EXACT_SHA256
python3 tests/verify_jass.py PRIVATE_CANDIDATE EXACT_SHA256 --pjass PJASS --common COMMON_J --blizzard BLIZZARD_J
```

For the world-integrated build, use the separately retained original-art
bundle. Its `manifest.json` must match `art/rebuild-manifest.json` for
this checkpoint, and its `assets/` directory must sit beside that manifest.
A build without the bundle is useful only for code checks: artwork and UI
textures will not be complete.

The builder writes a new archive, never in place. It replaces the script,
map title metadata, and unit data for the exact inherited tooltip correction
and declared model-only skins. It adds namespaced art and updates import
metadata as needed. It reads back every changed member and asset, checks
preserved archive records, and compares the original terrain, abilities,
doodads and pathing. Keep the third-party base and derived map out of public
Git. The receipt's `nativeReforged` remains `not_run` until a separate
client run is observed.

Across 8 routes covering all 11 harbors, neutral merchant ships carry actual surplus lots
to an importing harbor. Loading debits the source, and only the exact
ship reaching the destination with space in its market credits that lot.
Siege, hostile trade or a change of jurisdiction can interrupt delivery.

Prices respond to stock, unmet demand, siege pressure, events and trust.
Each lot uses a fresh quote. Buying the last few lots gets more expensive,
while repeatedly selling into a nearly filled market lowers its offer.

A commissioned envoy at a foreign seat can sign a 12-round trade accord
(`-pact trade`) or a 14-round non-aggression pact (`-pact nonaggression`).
In the final 3 council rounds, renew either agreement at the same foreign
seat with `-pact renewtrade` or `-pact renewnonaggression`. The original
fee applies and any remaining rounds carry over.
Trade reduces buying prices at the partner's open markets. Non-aggression
blocks either faction from starting a war against the other. These are
separate agreements from defensive alliances.

`-harbor next` shows your active work first, including freight deadlines
and the commands to mark routes. With nothing active, it shows open
stories, uncharted harbor status and current trade access. The native
`-harbor menu` has the same panel under “在這裡可以做甚麼？”. It never
accepts a contract, orders a unit or advances time.

Use `-warehouse` to keep up to 8 lots per harbor once you have 6 merchant
standing, or Warehouse Accounts and 4 local trust. `-warehouse store N`
and `take N` move 1 lawful lot without selling it. Add a quantity of 1–8
(e.g. `-warehouse store 1 8`) to move as many eligible lots as fit;
the receipt shows exactly how much moved. The original purchase
basis and origin are preserved, active freight reservations remain
aboard, and stored goods survive losing the ship. Retrieval is local
and still requires open trade and room on the visiting carrier.

All 11 harbors have a named resident official. Your steward charter stays
yours if you appoint one of your own companions from the harbor with
`-civic appoint <1–4>` (20 gold, 3 companion trust). Their specialty improves
workshop output, income, or rice supplies. They serve only one harbor and
can still travel without spawning a duplicate. `-civic release` returns the
office to the resident. A change of political authority clears the
appointment, not the charter. Named residents are fictional.

The optional `-faith` board shows both regional communities, host harbors,
influence and your current discount. Schools offer research relief and
shrine networks offer companion recovery relief. Join at a host for 10
gold and 5 local trust, or switch there for the same cost and 1 trust.
`-faith support` funds up to 2 optional tiers; `-faith leave` ends benefits
without a refund. From your faction seat at peace with 12 local trust,
`-faith sponsor 1` or `-faith sponsor 2` pays 45 gold for that faction's
grant to one network. Grants do not change individual affiliation. See
changes with `-faith history`. Regional shares are scenario values, not
claims about historical demography.

Quanzhou, Manila and Haojing can commission a slower, sturdier Ocean
Merchant Junk with a 16-lot hold once you fund Coastal Pilotage and earn
6 local trust. Other carriers hold 12. Select the ship and use
`-ship bind` while cargo is empty to choose the next carrier explicitly.
`-ship unbind` restores automatic selection without moving existing cargo.

Commissioned Coastal Packets earn navigation bonuses by completing freight
with that exact ship; Harbor Escorts earn gunnery bonuses through their own
patrol victories. Service bonuses start at 3% and taper to a cap of 18%.
The `-ship` registry shows the service record and bonus for each vessel.

At Guangzhou, Quanzhou, Ryukyu, and Manila, use `-company` to muster
Guards or Bowmen, up to 4 living companies. Each consumes its own rations.
Bring it to an open harbor and use `-company supply N` to buy 5 rations
with 1 lot of the harbor's rice. Use `-company cargo N` with a carrier
nearby or `-company store N` from your own warehouse in that harbor.
A company out of rice marches 20% slower.

Factions now pick one viable peripheral trade objective instead of attacking
every rival port. War funds and exhaustion limit campaigns. A commissioned
captain can move up to 2 supplied companies into a friendly controller's port
radius to add local defense. The local `-pact` board shows the extra defense.

Each named companion now has a personal voyage: `-crew request N` at home,
then `-crew finish N` at the destination. The companion who actually finishes
an ordinary local story earns trust too. Return home with 8 trust and a
resolved personal request to become Oathbound with `-crew oath N`.

`-crew gear N` compares current and proposed gear bonuses and shows which
pieces that companion owns. Buying is once per piece; re-equipping and
removing owned pieces at the companion's home port do not discard them.

`-watch N` opens a timed land encounter at a muster port for the supplied
company numbered N. Defeat the threat locally with that company to earn a
single bounty, with at most 3 attempts per harbor. Guangzhou has a
90-second starter watch, Quanzhou a tougher foe in 75 seconds, Ryukyu a
45-second interception, and Manila an armored enforcer with 110 seconds
to win. The contract announces its exact payout and time limit.

A neutral steward with tier 2 works and 12 local trust can negotiate
1 peripheral free-port compact with `-pact free`, for 160 gold and
30 lumber while the parent faction is at peace. Free ports trade
independently. `-pact reserve` converts 2 production credits into 1
extra specialty lot when there is room; `-pact open` ends the reserve,
and `-pact return` renounces the compact in peacetime.

The `-gazette` board explains local market events. Events require actual
conditions such as wartime disruption, a new free port, or better works,
and their price effects end when the window closes or the condition ends.

Type `-harbor` for a quick in-game command guide. Before committing to a
local story, use `-port hero N` or `-port ship N` to choose that exact
traveler, or `-port nearest` for the default. A named traveler who isn't
at the origin blocks the choice rather than silently binding another unit.

During a patrol, use `-prize take` for a cargo-seizure preview or
`-prize release` for a release preview, then `-prize confirm` to commit.
The exact raider must survive at 35% health or less and be close to the
assigned Escort that last hit it. Stale previews and oversize holds reject
without a disposition. This does not enable crime or unrestricted piracy.

`-market standing` shows separate merchant standing and realized profit
for purchased cargo. Profitable sales away from the original port earn
standing; repeat exports taper. Seized cargo can be sold, but never
counts as purchased profit or standing. Established merchants see a
market's previous observed bid where it has changed.

`-doctrine` shows your command's land and naval service and each faction's
land and naval service. Paid watches and patrol wins keep improving their separate
tracks. Land bonuses apply while supplied. Escort doctrine is shared across
your Escorts, unlike individual veterancy. Faction capture and defense
experience changes future inland battles without bypassing occupation.
Wartime screens can train either faction's future flotillas and guards.
With Coastal Pilotage and 5 trust at Guangzhou or Manila, muster Road
Lancers for 105 gold and 18 lumber. They move faster than foot companies,
consume twice the rations, and offer stronger inland reinforcement for
3 rations instead of 2. No extra campaign unit is created on reinforcement.

A port under siege can spend a finite local reserve and 2 Rice lots to hold
for another round. Peace replenishes reserves slowly from real supplies
and treasury credits, rather than resetting them when a war ends.

Use `-route` for active objectives and `-route story`, `freight`,
`clue`, or `crew N` for a private minimap pin. `-route N` pins a
harbor previously recorded through `-chart visit N`. Pins do not move
units, uncover fog, or change the assigned traveler.

In solo play, `-god on` or `-god off` toggles recovery protection against
normal damage for your units and buildings. It does not block scripted
removals or transfer protection to another player, and turns off on load.

Use `-ship unstuck N` only for a stopped, out-of-combat ship near a
verified berth it recently visited. No teleport across water, no
movement with cargo or active assignments, and a 120-second cooldown.

`-hero unstuck N` can recover a named companion from a blocked tile
within 96 units of their home landing. Stop the hero and wait for combat
to clear first. It cannot move active objective actors or heal anyone.

The `-relic` collection contains 25 named reward accessories, shown 6 at
a time. Use `-relic list N` to browse the other pages. Earn them from
clues, watches, companion voyages, specific story branches, legal patrols,
trade standing, and running or allying with a polity. Each companion may wear 1. Claim and inspect
them there; swaps and transfers work at an open harbor when both
companions are present, without duplicating ownership or bonuses.

During a coastal war, bring a company with at least 3 rations to the actual
campaign objective. Use `-company assault N` for your faction's attack or
`-company relief N` to support the defending faction. Each costs 2 rations,
and each side can affect the objective once per council round.
`-pact` lists the active objective, siege pressure and remaining resources;
`-route war` pins it for either commissioned side. Neutral captains get no war pin.
For an offensive front already contesting the inland post, use
`-company reinforce N` instead of the harbor assault. Bring the named
company to the post with 4 rations; this spends 2 and strengthens the
attack at the next review only if that same supplied company is still
there. It cannot start a front or capture a harbor on its own.

### Land conquest, piracy, and independent government

The war objective is trade jurisdiction at a peripheral port, not ownership
of original-map city units. Supply and treasury pressure alone are not
enough: a company must reach and hold the inland post. 3 campaigns can
march overland; the others land from a flotilla. A supplied defending
company or an ally's rice shipments can prevent takeover. Use `-route front`
to mark the post rather than the harbor.

`-prize` previews cargo seizure, release, retaining the exact damaged hull,
or taking a captain aboard the original Escort. Ransom is paid by the source
authority at a named broker; you can request more if trusted there or release
the prisoner without payment. A successful raid has distinct infamy and
trade consequences. Wenzhou and Hue offer eligible captains haven berths,
partial market-backed repairs, and a fencing premium.

A steward can form a commonwealth from a free port, admit one member harbor,
pool public income, and spend it on rice relief. Independently, commissioned
captains may broker a mutual defensive alliance at a friendly faction seat.
The 5 dated `-chronicle` milestones use historical years from the main campaign;
their particular market outcomes vary in this standalone map.
