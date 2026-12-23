# Harbor Trials: deepen the one-map campaign

The Asia map, not the global campaign, is the scope. The private
e589fb3 build is the baseline, not the full deliverable. All additions must
be playable on this same map in Traditional Chinese and interact with the
original mechanics where an authority is verified. No map handoff follows
from demonstrating a single example of a family.

| Work item | Existing design / source | Change and acceptance on the Asia map |
| --- | --- | --- |
| Player land roster and military progression | [Roster](../age-of-sail-world/docs/ORDINARY_UNIT_ROSTER.md), `scenario/rosters/phase8-land-rosters.json`; current `src/company.j` and `src/doctrine.j` | Adapt role-based regional and country rosters; keep accessible starting troops. Give later recruits actual tradeoffs in upkeep, mobility, combat and siege support. Earn availability from the real country relationship, dated conditions and learned institutions, not merely an extra title. Test at least distinct early/mid/late builds, gate denial without payment, ration effects, and an earned upgrade that preserves unit identity. |
| Fleet diversity and refits | Roster vessel/veterancy contract; `src/naval.j`, `src/ship_assignment.j` | Add real merchant, escort, logistics and later warship choices with different berth, cost, cargo, service and upkeep implications. Avoid a single universally better ship. Refits and owner changes maintain the exact hull and fitting/service record. Test two identical-class ships before and after upgrades and verify an unaffordable replacement leaves boats, freight and holdings untouched. |
| Research and institutions | [Historical costs](../age-of-sail-world/docs/HISTORICAL_RESEARCH_COSTS.md), [entitlements](../age-of-sail-world/docs/RESEARCH_ENTITLEMENTS.md); `src/civic.j` | Preserve the 3 common civic tiers and original tech consumers; add distinct trade, military and civic branches with dates, costly ahead-of-time study, cross-prerequisites and regional institutions. Bind every shipped unlock to actual actions/stats. Compare different investment paths; verify amount quoted equals debit, one-time unlock, closure, and old-tech bridge with no double bonus. |
| Deeper trade loops | [Market/cargo commands](../age-of-sail-world/docs/LIVE_TRADE_COMMANDS.md); `src/market.j`, `src/imports.j`, `src/dispatch.j`, `src/warehouse.j` | Add destinations and demand/production uses wherever the geography supports them, not reskinned orders with the same best route. Connect research, country privileges, supply, cargo and port projects to inventory. Compare net voyage costs and margins in multiple years; no alternate selling of reserved lots, teleport delivery, self-trading or passive infinite profits. |
| Country progression and genuine rewards | Original rank observer in `build.py`; `src/country.j`, `src/country_identity.j`, `src/deeds.j` | Keep original promotions and add meaningful, differentiated access at successive ranks: be able to point to a distinct unit, service, paid privilege or lasting role. Distinguish native countries from new coastal commissions. Test sponsor change and defection without losing earned history or paying the original package twice. |
| Conquest and government | [Settlement combat](../age-of-sail-world/docs/SETTLEMENT_COMBAT_EVENTS.md); `src/front.j`, `src/politics.j`, `src/sovereignty.j`, `src/commonwealth.j` | Add meaningful campaign objectives, local consequences, negotiated terms and aftermath. Use exact verified residences where available; otherwise name customs control honestly. Don't infer a new sovereign from proximity. Test independent title, occupation, private charter/savings, public revenue, scarcity, office reassignment and reconstruction paths. |
| Campaign pacing and progression | `LONG_CAMPAIGN.md`, `scenario/chronicle.json`, `HANDOFF_SCOPE.md` | Test recurring and authored routes across early, middle and late dates with resource and eligibility constraints. Preserve branch consequences, milestones without termination, original level-linked bag progress and personal goals. Track real choices and economic viability between dated openings; clock-jump fixtures don't establish measured playtime. |
| Player-facing integration | `BASE_INTEGRATION.md`, `src/world_services.j`, `src/panel.j` and `src/routes.j` | Locate services in cities and on exact selected units, without typed commands or a global task menu. No duplicate balance, inventory, XP or calendar. Run full offline deterministic validation and fresh independent review on the exact final source. The previous Reforged input freeze motivated removal of the global launcher. The owner later waived native execution as a handoff requirement; preserve `NATIVE_VERIFICATION.md` for future authorized checks. Skipped native checks are not passes. |

### Current integration evidence (offline only)

* The original captain and starter hull lead to physical contacts. A tested
  Guangzhou loop uses the exact captain for quest return and a different
  exact hull for wharf purchases. Carrying cargo does not make a different
  visitor its owner. Selecting an unrelated unit dismisses the old contact
  view without touching another player's controls.
* The actual Guangzhou schools take tuition before field supplies are
  available; the front issues rations only from surplus replenished by
  warehouse rice. The same tests reject a wrong visitor, an unavailable
  school, and duplicate spending.
* A supplied occupation changes the local trade controller, but does not
  cancel a separate declaration by an original city owner. Warehouse
  access follows these rules. A closed wharf leaves bonded return and port
  information available without offering a normal market transaction.

These witnesses do not establish native startup rendering, a recovered
selection loop in Reforged, save/load, or measured pacing. The next military
integration witness should combine original and expansion units in the same
command and supply sequence without borrowing native credit or perks.

Implement the first roster/research slice against the actual hires and shipyard
entry points; design catalog and engine-side purchase checks together so no
catalog-only roster or inert research becomes a deliverable. These are work
items, not claims that they already exist in the map.

**Implemented first land-roster slice:** `-company roster` lists requirements and
stat differences. Original sponsor branches unlock a Pearl River shield company
(slows down for armor), Ryukyu watch archers (more damage, less armor), or Manila
dispatch cavalry (faster and carries more starting rations, less armor). These are
new scenario units, not assertions about the original map's historical forces.
Each still uses the original company slots and real upkeep. An unavailable sponsor,
closed port, premature year, missing school tier, or insufficient rank/trust
causes no purchase. Each variant's baseline is captured before command training
so resupply doesn't stack the variant's stats. This is one work slice, not a
claim that military or civic progression is finished.

**Implemented first branch-research slice:** `-civic research` shows 3 specialist
institutions at distinct ports. Port school tiers and trust remain prerequisites;
the riding academy also requires the signal school. Up to 10 years early,
tuition rises for each year before the preferred date. The exact quote is the
debit at an open school, and each one-time completion opens only its named
sponsor company's enlistment while other enlistment gates still apply. The
original tuition, civic tiers, navy research, and ordinary roster still work
without these institutions. Other research paths and consumers are still open.

**First fleet specialization slice:** The Manila Provision Junk costs more and
sails 15% slower than the ordinary Merchant Junk in return for 22 lots instead
of 16. It still needs Coastal Pilotage. The Ryukyu Signal Cutter requires the
Coastal Signal Schools, is 13% faster than the Harbor Escort, and loses 15% of
its hull health. Both require 7 local trust, an open home yard, a free registry
slot and a navigable launch berth. Both retain veteran progression and refit
rules for their parent classes. An ordinary ship commissioned into a reused
slot does not inherit a specialist hold. These tradeoffs complement, not
replace, the 3 baseline hulls.

**First commercial-institution slice:** The Hangzhou Silk Inspection Guild
and Manila Cargo Survey Office each open a distinct 5-lot licensed route for
that captain. Buying cargo still costs market prices; the order uses the same
bond, exact owned ship, lawful lots, embargo checks and one-time trust as
ordinary freight. Renewals still require established trust and a cooldown and
only post once the recipient's public stock for the good is empty. The
warehouse cap governs how much of the delivery reaches the public market.
The 22 ordinary rotating offers remain independent of either institute.

**Second country-roster slice:** Pearl River Field Engineers arrive through
the works school around 1638, Ryukyu Relay Scouts through the relay office
around 1655, and Manila Frontier Lancers through the field stables around
1675. They add distinct mid/late choices, not higher stats across the board:
slower engineers put 2.25 strength into an inland assault for 3 rations;
lighter scouts put in 1.25 for only 1 ration; heavier lancers provide 2.5 for
4 rations. The support order uses the existing exact-unit, active-front,
location, allegiance, and per-round limits. An order cannot spend more than
half the company's available rations; the usual minute-by-minute upkeep
continues. The roster shows each profile's real support and ration cost.

**Merchant refit specialization:** An owned junk at a permitted yard can
take one permanent merchant fitting, in addition to existing basic refits.
Manila offers a surveyed deep hold for 3 more lots and 24 less speed; packet
rigging offers 28 more speed with no added cargo capacity and requires
signal-school research plus service on the exact ship. The package cannot be
bought again or switched; a reserved dispatch blocks refitting its carrier.
The registry shows the fitting and actual capacity; market purchases,
warehouses and transfers use that same hold. A reused registry slot starts
without either fitting.

**Post-conquest governance:** After a supplied army actually takes and holds
the inland post, the aligned local steward may choose one recovery policy
before reconstruction ends. Civil relief moves a real private warehouse rice
lot to the local market and advances reconstruction by up to 2 rounds.
Reserve recruitment spends local rice and personal gold, preserves at least
1 civilian rice lot, and adds one real local reserve without shortening
repair. Neither affects old charters, saved gold, or original sovereign
units. The decision is recorded in the council view, cannot be stacked, and
becomes available again only on another actual customs conquest.

**Recovery changes dated outcomes:** The existing 1699 Johor succession
news, 1704 Genroku relief orders, and 1708 survey openings now have a fourth
possible fictional local consequence. They compare the prior relief/reserve
charter to the current customs controller, then freeze the result when the
dated event resolves. Existing exact quest-choice branches win if their
requirements also hold. It changes actual market prices for its own bounded
window; expiry subtracts only that event's contribution.

**Cargo and economy stress:** Expanding holds exposed a 16-lot
per-commodity ledger stride. Loading the 17th lot of one commodity would
overlap the next commodity's records. Each good now has 32 independent
slots and each captain has a separate region. Individually verified a full
25-lot load and FIFO sale without touching another good or captain. Real
market code also exercised purchase, valuation, provenance, sale and
restocking across all 11 ports and 6 goods under early, middle, and late
quotation conditions (trust, blockade, piracy and overlapping price effects).
These are offline behavioral checks, not native playtime or balance claims.

**Country commendations:** Completing the original sponsor's rank-5
commission now earns a one-time choice-dependent claim at the actual
delivery harbor, while that alliance remains bilateral. Guangzhou's
sponsor supplies 2 rice lots to the public market where there is room;
the Ryukyu branch can receive a standard rig on the exact present,
unassigned Escort; the Manila branch earns a full-bond guarantee for one
eligible embargo return or a one-time discount on the real Manila deep-hold
service. The service requires the specific owned Provision Junk at the
open yard, with no bonded dispatch. Ordinary requirements still apply; this does not
raise rank, pay for a missing ship, or stack a second refund.

**Quest equipment:** 6 additional named accessories reward exact choices
in the Manila, Nagasaki, Hue, Quanzhou and Ryukyu lines, including 3
level-6 masterworks. Different quest branches can earn different collectibles
without injecting synthetic items into original inventory. Ownership,
refinement and fitting remain personal; companion slots and the native bag
remain separate. Receipt schema 29 covers all 21 accessory slots and still
reads older 15-slot receipts according to their old schema.

**Standing member-port relief:** From an open commonwealth capital, opt in to
delegate public rice transfers to an open member port. On council review,
a member below 2 lots can receive actual capital surplus; the capital
keeps 2 rice and the public treasury keeps 3 gold. Each lot costs the usual
1 public gold, shares the manual relief window, and cannot cross a
blockade or override original trade access. Cancellation works away from
port. Dissolution, release, or invalid stewardship removes the standing
order. This is autonomous administration of one real member service,
not a claim that off-map colonies or general-purpose governors exist.

**Late fleet choice:** Hangzhou's heavy guardship becomes available from
1665 after Dockyard Logistics, Ryukyu Relay Office, 10 local trust and 2
earned naval service marks. For 540 gold and 72 lumber it trades 22%
of standard Escort launch speed for 30% more hull and 8 additional base
damage. Its personal patrol and convoy history still applies and it
has no additional cargo, so it does not displace the fast Ryukyu cutter
or the Manila trade hull. The yard checks, combat registry and repair or
refit system are shared with actual existing escorts.

**Public convoy and sortie exclusivity:** A captain actively escorting a
neutral convoy cannot start a harbor patrol, fleet screen or independent
raid, even after changing selected hulls. Leaving the assignment explicitly
or completing it restores eligibility. The reverse check happens before
any convoy selection is committed. On an engine-rejected attack order a
new patrol removes its abandoned target without starting a sortie.

**Standing member-port reconstruction:** The capital can authorize a
second independent public order. The works review repairs only the
currently governed member, with at least 2 rounds of disruption remaining,
open authority at both ports, 8 spendable public gold and real locally sold
hardwood. Its budget always leaves 5 public gold and 1 local hardwood lot.
Shares the manual repair transaction, uses neither reserves from private
bags nor cash, and cannot charge twice. Cancellation is allowed from sea;
secession and loss of stewardship remove the order.

**Research path previews:** The board now identifies the first actual blocker
(date, civic study, prerequisite institution, local trust, or closed
services) using the same gate as the tuition action. From shore or sea,
`-civic inspect N` previews the named company or licensed freight and
any linked hull or fitting. It changes no eligibility, supplies or gold.

**Late coastal licenses:** Two regional offices issue separate 5-lot
commissions in the same established freight system. The 1682 Hue Witness
Office builds on the Hangzhou cargo-checking practice and offers a
witnessed rice cargo to Ryukyu. The 1715 Nagasaki Sail Survey Desk follows
Ryukyu Relay Office studies and opens matched sail panels for Tainan.
The two routes send real staple or repair stock to ports with demand;
all bond, exact-hull, purchase, deadline, renewal, cargo, and local storage
limits are inherited. Neither office grants free goods or a trade permit
during a closure, and ordinary early freight remains available.

**Trade stabilization after the first bounty:** If high piracy risk is
delaying departures, an open harbor's steward can repeat a local encounter
as an unpaid civic watch. The exact assigned Escort must defeat the raider
locally, still under the same customs authority while the high-risk
condition remains. The win cuts 3 council rounds from actual shipping risk
without repeating a bounty, progression, trust, seized cargo or a boarding
prize. Below the delaying threshold it is no longer available. The fast
cutter remains a convoy choice; the heavy guardship now has repeat station
work when actual demand for protection returns.

A successful customs conquest now raises real local shipping risk for up
to 7 rounds, not just a cosmetic report. It never shortens a longer
existing risk period, and losing an encounter without occupation does
not trigger it. Authorized civic watches can bring departures forward
after the loss of the former trade controller.

**Individual company outfits:** An exact unit earns eligibility only after
successful war relief, a harbor-road assault, or a shipping watch that
actually lowers risk. At the captain's own open charter, Coastal Pilotage
and 3 available rations let that veteran pay 65 gold and 12 lumber for
one irreversible choice: protection adds 2 armor and sacrifices up to 3
base damage; skirmish gear adds 5 base damage and loses 1 armor. Both are
supply-dependent, rebuilt from the original launch stats without stacking,
and lost when that registry slot receives a replacement. Regular
national doctrine is unchanged for companies without an outfit.

**Combined military investment check (offline):** For all 6 sponsor
companies, the same simulated captain funds the actual school chain,
then musters, reaches the inland post in the fixture, and supplies a council
assault. At the normal dates, total tuition plus the first hire ranges
from 153 gold and 25 timber for the 1591 shield company to 589 and 84
for the 1675 frontier lancers. That late force spends 4 rations for 2.5
support, whereas the 1655 scout spends 1 for 1.25. So a captain can buy
absolute strength or a cheaper force that stretches supplies. Joining
without tuition, arriving out of range, duplicating an order, substituting
another unit or another review round, and coming up 1 timber short were
checked on the shared path. This does not measure campaign income, elapsed
native travel or actual engine combat balance.

**Front service earns an outfit:** A company that stays near the inland
post with supplies can now earn veteran eligibility when its support
actually chips away at resistance in the council round. Assigning it,
spending rations, or holding an already cleared post does not grant
credit. A destroyed, loaded, moved-away, or replaced unit cannot earn
credit on that old order; no extra payment or repeated award occurs.
This gives supply-efficient scouts a progression route through the same
front they support, without requiring a separate coastal assault.

**A closure cannot waste the first licensed commission permanently:** A
captain who returns the exact original hull and lawful shipment to the
booking port before the deadline may rebook the licensed commission after
trade reopens. A new bond is required. An ordinary offer, a completed
first delivery, or a deliberately abandoned or expired commission is
unchanged. No return grants freight credit, trust, or a new country
guarantee. The combined offline path exercises Manila's first licensed
delivery through a full country refund, a subsequent standard partial
refund, then one actual first delivery after reopening.

**Charter changes commercial planning:** The Merchant League signs
18-round commercial recognition instead of 12, giving more time to earn
back the 28-gold fee over multiple voyages, but keeps the smallest public
levy and treasury. Other forms retain the 12-round term. The term is fixed
at signing; alternating charters cannot extend a live agreement. Wartime
suspension, genuine access, the price floor, and a non-stacking tariff all
remain in effect. The offline check compares actual market quotes before,
during, and after the extra term and tests war and amendment.

**Foreign purchases can fund public upkeep:** At an unblocked Merchant
League harbor, 1 gold of an eligible foreign buyer's already-paid market
price goes to the public treasury. This works only while the buyer's
faction recognizes the league and the port remains under its governance.
There is no surcharge or payment to a private bank. Quotes, failed
purchases, sales, embargoes, and other charter forms never credit it.
The existing treasury cap applies, and only existing lawful public works
or relief can spend the proceeds. The test buys and sells actual lots
while checking public and private balances separately.

**Harbor Council rebuilds port works for less:** The Council pays 6 public
gold instead of 8 for early reconstruction, with the same real hardwood
requirement. Both the local order and delegated member repairs use the
charter's current quote. Delegated repairs still preserve 5 gold and 1
hardwood lot. This favors recovery after a campaign, while the Merchant
League specializes in foreign receipts and the Granary Compact in relief.

**Two financed career paths (offline):** Starting from the same modeled
85 gold and 30 lumber, one captain runs ordinary freight, then funds
Manila's Cargo Survey Office and crosses to Tayouan with its licensed
timber. Another runs a different set of ordinary freight, pays for the
Hangzhou and Hue schools in order, and sails the licensed rice route.
Their starting funds, civic tier, trust and time are explicit fixture
assumptions, not claims about original starting resources or hours to
earn them. Each has one continuous wallet, cargo ledger, exact carrier,
and market stock. Actual earlier voyage proceeds cover the cash tuition.
A depleted port refills on the real market tick rather than a fixture
reset. The late branch checks a closed destination, posts its own bond,
spends actual cargo and settles once.

**Guangzhou commendation can supply a front:** At the completed original
rank-5 commission's delivery port, choose the existing 2 lots for its
public market or send both to an active Pearl and Canal Guilds offensive
via Guangzhou. The latter requires the original bilateral sponsor, the
captain's current Guilds commission, an open and unblocked Guangzhou,
a live rival objective, and room for both lots. Both choices share the
same one-use receipt. No gold, player cargo, naval service or quest
reward is issued. The actual campaign consumes the reserve normally.

**Ryukyu rewards a fleet decision:** After the rank-5 commission, take one
free standard fitting at its actual delivery berth: faster rigging or
hull bracing for +150 maximum health and +1.5 armor without a free repair.
Both use the ordinary paid fitting's implementation and the same one-use
commendation, so the choice neither adds a permanent unique stat bonus
nor spends a separate sponsor writ. A blocked port, lapsed alliance,
assigned ship, or already-installed fitting does not consume the award.
The original rank and commission rewards are unchanged.

**Late-campaign accessory choices:** The 1720 book-trade chain now offers
4 distinct accessories across its 2 follow-up stories. Each unlocks only
after its exact decision, at that branch's actual delivery port, with
hero levels 7–8 and normal refinement/access checks. Different decisions
favor agility, strength, or intellect; no extra accessory slot or new
base inventory rules. The audit witness now tracks all 25 accessories
without changing older receipt formats.

**Specialist field orders:** Pearl River Field Engineers can use local stored
hardwood and their own rations to repair one round of occupation disruption
without consuming or granting the occupation-policy choice. Ryukyu Relay
Scouts can survey a genuinely occupied offensive front for current resistance
and defender reserves, spending rations and marking that post. Manila
Dispatch Cavalry can put part of their own rations into the existing faction
campaign reserve from the active front instead of forcing a port round trip.
Each specialty has a separate cooldown at its appropriate scope. These
orders are available through the company panel and make the profiles differ
in what they can do, not just their speed, damage, or siege modifier.

**Specialist fleet duties and surveys:** The Manila Provision Junk can move
2 real unreserved rice lots into a genuine public shortage without payment
or trust gain. The Hangzhou Guardship can hold station at its captain's open
charter and spend stored hardwood to shorten the existing piracy-risk clock
without entering a combat sortie. Both require the exact idle ship, use a
shared port service cooldown, and cannot duplicate market cargo or awards.
The Signal Cutter's two licensed out-and-back survey routes now support
booking, marking, arrival and explicit abandonment through clicks.
