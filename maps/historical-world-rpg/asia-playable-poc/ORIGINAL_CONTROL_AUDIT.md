# Original controls: code-level audit

Verified against the exact private Asia base used by the builder. The
original archive and authored text remain unchanged. Findings below describe
behavior, not ingame rendering or a native playthrough.

| Inherited chat-only surface | Count of distinct handlers | Current disposition |
| --- | ---: | --- |
| Camera reset and original player-to-player diplomacy opener | 2 | Compact hub exposes both as clicks, calling the original one-step action using an explicit player. Original diplomacy retains its own dialog and mechanics. |
| Physical item/hero gated invitation and sovereign accession | 2 | Both confirmable from original government controls. Invitation delegates the original owned-inventory conversions. Accession previews the exact living original hero and seal, then calls the shared original action; nested trigger destruction targets the original trigger, once. |
| Original book, clue and quest answers | 6 | Selectable replies after the original encounter. Bound to the original living hero, using the original proximity/quest conditions and one-shot action; wrong replies change nothing, and completion closes the original quest trigger and its original log entry. |
| Hidden map/knowledge discoveries revealed by prompted answers | 2 | The original encounter records its living player-owned witness, then offers a selectable reply under Routes and next steps. Correct reply uses the same original discovery and disables repeat payouts; wrong replies change nothing. |

The private JASS contains 12 exact-match chat handler registrations across
177 registration sites (including the per-player repeats). No handler reads
the actual chat string after selection. All 12 identified handlers have source-level click paths. This does not prove native visual layout, every inherited non-chat action, or every new gameplay verb.
Some normal play actions have native buttons or world interactions and do
not appear in this chat-only audit. Verify those separately wherever needed.

Build adapters are fail-closed for changed original action bodies. Optional
chat shortcuts keep calling the same original semantics. Never synthesize
a chat event, execute an original quest trigger with the wrong event
context, reset a destroyed trigger, duplicate its rewards, or publish
private script extracts or map archives.

After removing the global launcher, the original faction relation and camera
adapters were stranded. Both now have direct contextual actions at the actual
council and wharf respectively. The council uses a nonmodal local target
screen and shares the exact original alliance/war mutation, including the
existing receipt bridge; it does not open the old native modal dialog.
The old command aliases and their original dialogs remain available.
The original starting and clue guidance now explains the corresponding
click actions. Native rendering remains unverified.
