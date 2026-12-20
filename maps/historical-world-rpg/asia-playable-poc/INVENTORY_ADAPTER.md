# Selected hero inventory authority (in-development)

Use one view, not separate pages. Draw the exact selected hero's original
native bag on the left, locking positions above actual native capacity.
Render true equipped coat, kit and accessory on the right. For gear, -1
means unsupported or inconsistent, zero is empty, and positive IDs come
only from the existing expansion equipment authorities. Heroes without
expansion gear cannot equip anything through this prototype.

Item handle, charges, object name and native icon are read-only. Nothing
recreates, removes, stores or rewrites original native items. Existing
engine passives, original quests and bag thresholds are unchanged. No
cargo, warehouse, freight or unassigned relics are drawn as bag items.

InvSelectedHero/InvBagSize/InvBagItem/InvBagIcon/InvGearId/InvGearLabel
read through the existing single-selection witness. Do not persist a
copy of any handle or call synchronized mutations from local rendering.
The Reforged native BlzGetItemIconPath(item) may yield an empty string;
show a neutral placeholder instead of a fabricated icon.

InvApplyGear(player, unit, expectedPort, slot, expectedId, desiredId)
is for a synchronized handler only. It revalidates the live exact
selection, port, slot and current custody before delegating already
owned wardrobe or stored-accessory changes. It never buys gear or
transfers another wearer's relic. Stored wearables grant no effect;
there are no new persisted fields. Do not move arbitrary native gear
into virtual slots or suppress any arbitrary stock passive without an
exact verified item and effect classification. The physical native bag
remains authoritative for inherited items.

Frame synchronization and native rendering/save/reload are unverified.

Accepted gear toolbar interactions use synchronized frame clicks, a
single-consumption quote for the exact selected hero and current slot,
and the existing coat, kit, and relic custody/bonus handlers. The quote
is rechecked against location, open trade, level, and ownership. This
does not turn original bag items into gear or activate the separate 30/9
client fixture. An expanded item bag is still a separate release task.

## Expanded physical satchel work

`src/satchel_custody.j` is an isolated work-in-progress for 24 extra
positions alongside the original 6 quick slots. It moves the exact native
item handle with serialized cell and item guards. Unregistered original
quest items, passives, ordinary items, and cargo cannot enter it. Moving a
piece back requires true free quick capacity. An engine-level placement
refusal keeps the hidden item in its previous slot; only a verified physical
holder can take custody. No item object definitions, minting path, automatic
pickups, or player controls are wired in this checkpoint. Death/resurrection,
permanent loss, original trigger interactions and persistence still need
release contracts. This is not shipped and not evidence of native 30/9
compatibility.

The exact base has 18 pickup, 5 drop, 2 pawn, and 1 item sale registration.
Several handlers are generic by item class; a different raw ID alone does
not isolate a new authored item. The isolated fixture rewriter pins all 26
action bodies and inserts an exact new-object exclusion before the old
actions. It never rewrites conditions or touches the action body for an
inherited item. The default builder does not apply it. A separate fixture
must demonstrate that its object records are otherwise passive-free and
that no unqualified item class can enter the expanded bag.

For developer-only archive validation, `build.py --satchel-fixture` requires
`--authored-assets` with the three fixture icons and an output filename
ending in `.satchel-fixture.w3x`. The private receipt is marked
`fixtureOnly`, and the builder refuses the experimental icons for normal
builds. It adds the audited W3T to the map's member directory, not to the
art import table, and verifies readback. The first fixture checkpoint did not spawn
items or provide inventory interaction. Its later UI can issue 3 test items,
move them and recover them, but is still not proof of native behavior. Neither
the fixture nor the inherited map is a public artifact.

### Typed gear experiment

The private fixture also compiles an isolated authority for 6 additional
typed gear slots alongside the existing coat, kit and accessory. The authored gear variant of the private fixture can claim its 12 original
pieces in 6 additional equipment slots from local contacts after the existing story, freight, survey, watch
or school milestone. They remain absent from the normal build. The isolated
gear authority can swap an
eligible bag item and equipped item without a native drop or pickup. Both
expected handles and the selected hero, type, location, trade status and two
custody cells are checked. Unequipping to a genuinely empty bag slot moves
the exact equipped item back, while a qualifying recovery in Guangzhou can
restore an abandoned worn item to the bag without copying it.

A claim checks the neutral clerk actually selected, the exact bound visiting
hero, the live contact session and the completed route. Full bags, stale
selection, repeated or reentrant actions cannot create another item. The
move into the satchel does not fire native pickup or replace the original
payout. The same compact character sheet now exposes all 6 typed actions
in this mode. Move an exact bag item to its matching slot or swap it with
the exact worn item; click an equipped slot then an empty bag cell to
stow the item. The base 6-slot bar and 3 wardrobe controls remain separate
from physical expansion gear, and both sit on the same screen.

The expansion effects read the exact item throughout, with no permanent
rewrite of hero or item stats: a hat absorbs 10% of normal ranged hits,
a shield 12% of normal melee hits, and traveling shoes another 6% while
actually following a move order. Gloves add 2 and the blade adds 8% up to
6 on normal melee hits against non-buildings. The belt restores 2 health
per 4-second rest check at an open harbor outside combat. No benefit
comes from a piece in the bag or from an enemy-owned, illusory, aboard or
dead wearer. These effects and controls are still isolated and modeled
offline, not native-verified or ready for player handoff.

The separate `--world-gear` internal candidate opts into the same verified
satchel code with only the 12 real ZE objects and matching portraits. It
removes test issuance functions, controls, translatable strings, and ZI
object definitions, rather than hiding the fixtures. The original map is
unaltered and the default compatible derivative remains separately
rebuildable. This is not a release decision or native verification.

Every added physical slot now has a sidegrade: ranged versus desperate melee
protection, grip for bow or blade, standing versus moving protection, ranged
versus melee shield, steady versus opportunistic blade, and rest for life
versus mana. The later pieces are obtained at other existing contacts after
verifiable ship surveys, paid freight, completed local quests or a funded
school. When 2 Ryukyu circuits have been completed, the contact offers the
first unclaimed reward before the next. The combined attack protection
from these new pieces is capped at 22%; old armor and item effects are not
rewritten.
