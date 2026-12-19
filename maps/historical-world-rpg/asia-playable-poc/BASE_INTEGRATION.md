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
| Original city residences and sovereign settlement control | Legacy actual controller changes are the authority for verified matched cities. Resolve the stable settlement and owner from the successful change; do not infer ownership from distance or a similarly named port. Update taxes, offices, restrictions, and reconstruction at that one port. An expansion customs-post victory is not itself sovereign ownership. | Record before and after a real original capture; compare original residence, derived civic controller, actual docks, and local event board. Test wrong, unmapped, duplicate and stale identities. |
| Original diplomacy, siege, privateering, and fleet activity | Preserve original hostility and bilateral consent. Use a stricter shared access check where legacy ownership is known; commercial arrangements cannot silently override an original war. Authorize and settle a prize once under the matching authority. | Test wars, truce, commercial deals and boarding against the same parties; test mismatched factions, disputed control and stale permits. |
| Original port quests, tavern recruitment, temple faith, inventory and revival | Preserve quest triggers, reward outcomes, actual hero identity, and original abilities. Expansion journals can observe verified completions; no additional payout by default. Civic education and faith grants change services, not original ability ownership. | Compare one original quest and an expansion story in the same session. Recruit and recover a hero without cloning or revoking a legitimate ally, then reload. |
| Exploration, boss encounters and original victories | Keep world layout, original quest access, encounters and ending conditions. Guide players to actual sites without auto-completing them. Expansion charters do not silently alter a base victory condition. | Trigger each supported victory route from original state and check that optional expansion paths neither force nor block it. |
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
