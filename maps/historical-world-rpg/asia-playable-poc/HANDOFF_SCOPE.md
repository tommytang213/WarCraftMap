# Harbor Trials private handoff scope

This is the Asia derivative, not the global Age of Sail release. The agreed
target is a coherent single-save expansion of the existing map: hours of
substantive play, meaningful historical divergence, distinct country rewards,
and no forced final ending. The original archive stays unchanged. In-world services use original port positions and 54 original service-catalog dry anchors and 5 separate paid-bag outfitters (59 packed sites); new models and gear art are private rebuild inputs. Current
offline assertions indicate what ran in the JASS model or packed archive;
they do not constitute a Warcraft III client playthrough.

## Original and new systems together

| Player-facing system | Existing authority and verified extension behavior | Concrete next check or limit |
| --- | --- | --- |
| Start, difficulty and calendar | Original startup and timeline remain authoritative; the added guide can be ignored. The archive verifier pins the startup seam. The 3 original victory conditions record milestones without ending the new map. | Packed-script checks verify 3 one-time rebinds, no extra original terminal callers, and disabled finale. JASS runtime checks verify one journal outcome per eligible captain; native firing is unverified. |
| Traditions and navy | Original traditions and technology remain in their own ledger. New company training and individual ship service improve specific attached units. The inherited doctrine display is read-only. | Both original and commissioned units can contribute to actual harbor defense; original infantry also support eligible assaults with real rice, and 6 original armed hull variants can screen an existing hostile flotilla. Check exact spawn/ownership boundaries for any unit receiving both a base technology effect and an expansion modifier. Do not merge the XP ledgers or duplicate original controller rewards. |
| Port research and works | Added school tiers unlock civic upgrades. Original naval technology tier 2 qualifies for a capped pilotage tuition credit; only the better applicable tuition discount is charged. Mixed-faith public bursaries can pay part of one eligible local specialist course for a tier-3 sovereign or qualifying visitor. | Civic and legacy research are not the same tree. Check progress before and after service denial and verify later research unlocks stay attainable across capture and embargo transitions. |
| Items and cargo | The selected hero uses 6 original quick slots, up to 6 separately purchased backpacks with up to 30 slots each, and 9 typed equipment slots. Twelve named new physical pieces are earned from local contacts; original quest and passive items keep their native behavior. Warehouse and ship cargo have single provenance records; native physical silk/porcelain sales contribute to shared local demand at 8 verified markets without duplicating a physical item or payout. A verified original timber hand-in can unlock a later story without paying the base reward again. | Preserve one custody and one payment per object. No general conversion of original inventory into trade lots; do not imply one exists. |
| Country rewards | All 30 exact original promotion actions remain intact. Ranks 1–5 open sponsor-specific orders, fitting, freight and works privileges, and later commissions. Privileges require the earned rank and current bilateral sponsor; personal story branches remain personal. 5 separate coastal privileges require serving the active faction and completing a named bonded delivery. | Check unearned, defected, later rejoined and already-spent paths across all 3 sponsors. Do not mint the original rank reward again. |
| Sovereignty and politics | Original sovereign ownership is read at 6 verified residences. Verified transfers start reconstruction and vacate an appointed office. Expansion customs occupation is a separate authority across 11 harbors. Original declarations remain an access constraint where the original sovereign is mapped. | Do not call an expansion customs conquest an original city transfer. Unmapped original ownership is unknown. Preserve both player savings and steward charter during capture. |
| Money and freight | The original bank is the only personal savings ledger. Cash and public treasury are separate. Freight bonds reserve exact lawful lots on exact assigned hulls. Convoys move stock and are not duplicate private deliveries. | Verify interrupted/cancelled/lost-hull settlement cannot credit the player twice or mint trade goods. |
| Quests, date and aftermath | 5 optional starter contracts; 263 Traditional Chinese port stories, 526 branches and 49 dated openings; stories can leave public market, defense or policy effects and unlock personal sequels. Calendar continues after the final authored opening in 1720. | The 104 unpaused calendar hours are not measured gameplay or a playtime promise. Check that milestones, offers and routes remain reachable without deliberate idle waits; do not infer native pacing from terrain. |
| Player progression | Original level cap 100, original item and bag thresholds preserved. Level-90 masteries, companion careers and bounded personal and ship growth add choices without changing the base map cap. | Raising the cap is not shipped; it would require verifying the original level-linked inventory and promotions first. |
| Rebuild, locale and release | Verified base input and deterministic rebuild; only the scoped script and localized strings are replaced. World-gear mode adds the authored resources and its item object data, not a fixture. New player-facing text and corrected inherited strings use Traditional Chinese. Private input and output binaries stay off GitHub. | Independent exact-revision review and final offline rebuild remain mandatory. The owner subsequently waived native gameplay and save/reload as handoff requirements. The reported input freeze motivated removal of the global launcher; actual Reforged rendering, native save/reload and multiplayer remain unverified. Preserve [the future native runbook](NATIVE_VERIFICATION.md) without requiring player QA. |

## Order of work before handoff

1. Close verified scope gaps against actual entry points. Start with original/new
   ownership and progression seams, branch reachability, and transactions where a
   bad repeat or ownership change could lose progress or double-pay. Treat pure UI
   polish separately. Do not add more quests merely to make a counter larger.
2. Audit early growth and at least 2 different routes through later years against
   packed rules and catalog conditions. Record concrete viable alternatives and
   encounter prerequisites. Distinguish fixture-backed balance from live pacing.
3. Review the exact packed source revision independently. Triage findings
   against the code; fix serious findings and repeat required exact-revision
   checks. No review input includes original script extracts, original maps,
   derived map archives or save files.
4. Run the full offline suite, deterministic archive rebuild and static map and
   JASS checks on the final source. Record the native-test waiver and unverified rendering, then deliver the exact private map and a short,
   spoiler-light starting guide. Do not hand the player a QA checklist.

The offline long-route fixture now exercises 2 separate simulated campaigns
without resetting each campaign's journal or wallet. It plays either 1592
relief branch and its private sequel, either 1699 Johor trade case and its
sequel, and a chapter still playable in 1714. It checks exact payments,
branch-specific access, and the temporary 1713 price difference caused by
the earlier choice. It seeds a small budget and advances the clock explicitly;
this demonstrates reachability and accounting, not native pacing or a
claim that all of the time between these chapters has been played.


The trade fixture keeps an 85-gold starting wallet across two independent
careers: Manila timber (1611) and Hue rice (1682). The two careers fund
different real institution chains after seed civic eligibility and local
trust. On each first licensed delivery, an enemy customs controller closes
the destination. A return at the wrong berth fails; an authorized return at
origin keeps exactly the same cargo but loses 4 gold of the 10-gold bond.
When trade and the offer rotation reopen, the same cargo is rebooked with a
new bond and finally delivered once. Both results are profitable after the
loss, and the test asserts the actual wallet, goods, and research costs
at every step. The simulated takeover sets the controller as a fixture;
autonomous capture itself is tested separately. No measured playtime or
native balance result is claimed.

The packed base's custom objects are checked for all four original
tradition consumer families. The map-authored upgrades are not assigned to
the stock objects used for the new roster. A mixed-army watch fixture tests
an original formation, two commissioned companies, and a replacement:
only the registered local company can settle the watch; transfer away and
back or a second death callback cannot give another reward. Naval tests
separately exercise two same-class escorts, per-hull experience, and
cancellation of the assigned hull on transfer.
