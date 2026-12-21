# Harbor Trials: click-to-play acceptance

The older private download is an archived checkpoint, not the current
candidate. In the rebuilt Asia map, use local people, ships, companies and
buildings for normal play. The optional journal is for records and directions,
not a substitute for those interactions. Chat aliases may remain
as shortcuts. Native rendering and save/reload are not verified.

| Surface | Required player journey | Offline implementation |
| --- | --- | --- |
| Entry and progress | Open from normal play; navigate, return, close, and see possible activities | Select a nearby verified world service or the exact controlled unit; follow its contextual button. The optional journal offers records, maps, and local directions. Starter contracts and their permit are local wharf actions. Expansion interactions use nonmodal frames; original dialogs are not replaced. |
| Inventory, gear, and warehouses | Browse selected unit's physical bag and separate equipment; compare, claim, refine, equip, unequip and transfer; inspect carrier, purchase basis, and local warehouse; store, retrieve, buy, sell | The selected hero has 6 original quick slots and 24 physical expansion storage positions, plus 9 typed equipment authorities. Earned gear uses the hero’s bag and can be equipped and unequipped; original quest items and their abilities remain in the native quick slots. Cargo and warehouse records are separate from items. Single-lot warehouse deposits, withdrawals and confirmed public rice donations are clickable; bulk moves let you choose the exact quantity with existing freight reservations, legal cargo and provenance enforced. The accessory collection has pages, claim-source help, stat comparisons, transfer and storage confirmations, and paid workshop refinement. You can compare and change both companion set slots at their home port, with price confirmation and no charge for wardrobe pieces already owned |
| Exploration, quests, and history | Select traveler, inspect and choose branches, track or cancel; chart, choose clue, claim and plan survey voyages; check journal and dated decisions | Charting and local story browsing, traveler selection, paid branches, route pin, settlement, and confirmed abandonment use real actions; all 6 cache clues now have a local board, bound-scout pin and search, safe release, and chart records; the records picker pages through dated events and personal outcomes and pins starter or charted port routes; all 4 companion requests, route pins, completions and oaths have a click path; the exact Signal Cutter books and records funded surveys from its own controls at the berth; the Ryukyu shipyard can close an unfinished order without refund, even if the cutter is lost |
| Commerce and shipyards | Buy/sell each good and quantity safely, choose carrier, book/fulfill/return freight, commission yards, refit/repair hulls, escort or abandon | Local one-lot buy/sell clicks use fresh quotes; freight browsing, booking, renewal, delivery, return, routing, and confirmed abandonment use shared game actions. Ship registry, empty-hold assignment and lawful whole-load transfer are clickable; commissions, refits and paid repairs also use the existing shipyard checks. Convoy escort, patrol, screening, raid, and previewed prize actions now also have clicks. Quanzhou exchange commissioning and fee-quoted warehouse deals are clickable, as are recorded bids, exact next-lot margin and native-hull selection. Markets show the actual total for chosen 1–8 lot orders and recheck current marginal prices, eligible lawful lots and carrier before transacting. Captive broker routes and confirmed ransom, demand and parole; haven joining, patching, rigging and surrender; market reports and quoted contraband sales are clickable |
| Roster, administration, and diplomacy | Choose origin, take commissions, hire and supply an army/fleet, assign/withdraw operations, negotiate, govern, fund civic/faith/research actions, board/ransom/release | Companion recruitment, permanent growth point allocation, paid revival and local unstuck now have clicks; ship recovery checks the same recorded berth and safety rules. Company recruitment, rations, sharing, outfitting, war orders, harbor watch and campaign supply are clickable. Civic tiers and specialist research now have preview and funding clicks. Exact-amount local banking, charters, revenue, ordinary and public recovery, and granary orders are clickable. Office appointments and confirmed native timber rebuilding are clickable. Origins, commissions, war and main treaty controls are wired; free-port compacts, commonwealth forms, federal members, recognition, and rice orders now have real clicks as well. Faith affiliation, support tiers, grants and optional withdrawal are clickable |
| Original-map play | Keep native commands optional when a built-in control exists; only add adapters where chat is still required for normal play | Inventory and authority must be rechecked on each real click; never copy custody or mutate synchronized state through an unvalidated local UI event. See [original control audit](ORIGINAL_CONTROL_AUDIT.md) for the inherited chat-only paths and outstanding work |

Lists and service screens should select current object handles and recompute
eligibility/cost at the moment of action. Confirm meaningful expenditures and
irreversible actions; a stale menu, wrong unit or another player's selection
must not spend or award anything. Test actual callbacks, confirm/cancel and
negative cases, not only text or the presence of buttons. Native Reforged
use and save/reload remain unrun unless separately authorized and observed.

### Native service controls: replacement acceptance gate

The current candidate has an in-world contextual click and a right-click
shortcut. Neither counts as the accepted primary control. A player should
bring a valid hero to a contact or a ship to its berth, select the actual
person or building, and find its actions on that object's Warcraft III
command card. Proximity can reveal an interaction but must not pop open a
window while a unit is passing by. Use a small local view only when the
player explicitly requests details or must choose or confirm something
that does not fit on a command card.

- Quest contact: select it and choose Talk. Only the booked traveler can
  turn in an existing quest.
- Wharf: select it for Trade, Freight, Warehouse and Charts. An existing
  load still belongs to its exact ship.
- Existing shipyard: preserve all original purchases and upgrades. Add the
  service action on that same structure; if its command card has no free
  slot, redesign placement before adding anything. Do not add a duplicate
  yard or cover an existing button.
- Council, school, muster point and outfitter: expose only relevant local
  actions. A distant, hostile, removed, or foreign visitor cannot act.
- Selecting a site, browsing, or triggering a failed action must not move
  a unit, spend resources, grant an item, or close the normal game controls.

The original map already uses neutral building stock and synchronized sale
events. Audit occupied buttons and original sale listeners before reusing
that path. Runtime must validate the actual seller and exact buying
unit, not merely the player or the closest unit. New button tokens must
never survive as inventory, stock assets, or trainable units. Compare
against the original shipyard after its final upgrade as well as at the
start, and test a full bag, 2 eligible visitors, and a ship at the exact
berth. Do not call native visibility or input behavior verified based on
offline source checks.

### Strategic records

From the journal, read the
local gazette, command service, the original combat technology levels,
country rank and privileges, and original milestones. Two distinct buttons
mark the currently live offensive and defensive inland objectives. Clicking
does not move a unit, place an order, grant rank, or alter any research.
At each sponsor’s physical office or designated shipyard, eligible players may preview and confirm the 1-time
commendation for all 3 sponsor families: Guangzhou rice to the local market
or campaign reserve; Ryukyu speed rig or bracing; and Manila bond protection
or a discounted Provision Junk deep hold. The confirm step binds the chosen
hull; switching it or replacing it invalidates the offer. Existing rank,
access, stock, assignment and price checks still enforce the actual action.

The land roster can mark the selected exact company and the pending harbor
patrol. A timed land encounter is a separate action: see each eligible
board's duration, bounty, local trust and remaining tries, then explicitly
start. The active encounter displays its timer. Withdrawal requires a
confirmation bound to that exact threat, never refunds an attempt and never
pays a bounty. Assigned merchant convoys already have a live marker in Naval
orders and convoy escorts.

The diplomacy menu distinguishes original residence sovereignty from the
current trade authority. Origins, commissions, accord signing or renewal,
alliance changes, war, peace, marque and fortification require a second click
after displaying the chosen terms. A changed port, counterpart, rival,
alliance or war episode invalidates the confirmation; the underlying
eligibility and funds are checked again before committing.

Local ship commissions, paid fittings and repairs now show the selected
order before purchase. Confirmation requires the same yard and, for a
refit, the same registered hull. Damage worse than the quoted repair prevents
an unexpected charge. Final funding, ship class, research and assignment
checks run through the original shipyard functions.

At operating steward-run rice works, **Harbor council → Local works → Granary
construction** previews building a new 2-round granary project. This is
separate from the public granary policy and uses the same 50-gold and 2
lawful stored hardwood costs as the original project handler.

### Release scenario: first visit to Guangzhou, no journal opened

Use a fresh player and the original starting captain. The optional journal
must not be needed or opened anywhere in this scenario:

1. Select the captain; open the hero's own bag and equipment. Inspect and
   use an actual item, then close the view and return to direct unit control.
2. Walk to the local contact, open an offered task, choose a response and
   verify the resulting objective belongs to that captain.
3. Take the intended ship to its berth; use the wharf for one valid cargo
   interaction and return to direct ship control without changing the hull.
4. At the appropriate contact, finish the task with the original traveler.
   Verify one outcome, no duplicate reward, and no changes to an unrelated
   captain or ship. Check all on-screen copy reads naturally in Traditional
   Chinese.

The connected JASS test uses the actual Guangzhou contact, wharf market, story
payout and gear handlers. It verifies a unique gift and a distinct effect on
the hero that wears it. It does not render frames in Reforged, prove native
controls, or use the separate developer satchel fixture as acceptance.


### Leaving the original start

While still near the inherited starting berth, use **船況與載貨** on
the original ship with an empty Harbor Trials manifest. It marks an
open wharf and names the local contact: Hangzhou for Kaifeng, and Hue
for the Hue and Thang Long starts. The marked berth is not an
automatic move or a grant. Sail there and select the wharf to review
real local freight; once a shipment is on this hull, the original
button shows that manifest instead. No separate new starter ship,
teleport, order acceptance, or global launcher is involved.

You can also keep a single captain, ship or other eligible visitor
selected and right-click the actual quest contact, wharf, outfitter,
shipyard, school, council or muster point once in service range. This
opens only that site's interaction for that visitor. An out-of-range
right-click still gives the original move order; after arriving,
right-click the contact again. No cargo or payment is committed by
right-clicking. Selecting the location first still works.

Hangzhou and Hue each post a short, 1-lot freight job alongside regular
rotating work: silk to Wenzhou, rice to Haojing. The opening order is
visible regardless of the rotation, costs the same refundable 10-gold
bond, and does not become a repeatable income source. Buy the exact lot
and complete the actual crossing on the same ship.
