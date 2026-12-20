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
