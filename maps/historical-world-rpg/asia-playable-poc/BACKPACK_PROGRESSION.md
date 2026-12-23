# Harbor Trials standalone Asia: paid backpacks
The `--world-gear --paid-bags` private build uses the paid-supplies art
manifest. The earlier private download is unchanged; a hero’s old fixed
satchel does not silently become a set of purchased containers. Start a
fresh game when switching map revisions. Native save/reload and visual
controls are not verified.

- In the integration build, Guangzhou, Quanzhou, Hangzhou, Ryukyu, and Hue each have a
  separate outfitter stall with an awning, packs and baskets. Walk the captain
  to 碼頭行裝商 and use the local interaction; the captain can also right-click
  the stall from nearby. The wharf does not buy bags, and a ship does not
  speak or pay on behalf of a captain. The quote names the captain, bag,
  new capacity and total gold. Moving away, losing access, declining, or
  lacking gold does not charge. Reforged interaction remains unverified.
- Keep up to 6 independent travel bags. The outfitter sells initial capacities of 6, 12, or 18 positions;
  subsequent paid upgrades add 6 each, up to 30 per bag. No
  bag occupies a native quick slot, and bags do not nest. Use the hero
  sheet’s numbered bag tabs. Locked cells cannot accept an item.
- Supplies have distinct per-item limits. Quick stacks fill before bags
  and bags are searched in order. Then use a free quick slot or the first
  eligible open bag position. Unaccepted portions remain where they were.
  Select a stack and use one portion. A supply cannot be consumed for
  no benefit. The outfitter only finishes a purchase when it can deliver
  the selected portion, or refunds if the engine refuses delivery.
- The original six quick slots, native quests and passive items, and
  commodity ship holds retain their own rules. Only explicitly packaged
  objects may use the expanded custody ledger. An earned piece that cannot
  fit stays unclaimed at its contact. Equipping is a separate exact-item
  action; storing a piece does not grant its equipment effect.
- Native handles are transient allocation only. This build is not an
  implementation of the full campaign’s stable-ID save or migration
  contract. The held cargo and inherited progress of an earlier map file
  cannot be imported into this version.

Offline coverage includes local quote/confirmation, independent captains,
open/locked capacity, stack order and overflow, exact-item consumption,
and purchases/quest rewards/equipment in the same Guangzhou sequence.
