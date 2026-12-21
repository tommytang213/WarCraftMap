import unittest

from verify_private_candidate import verify_world_entry_points


def fixture():
    hooks = {
        "WorldServicesInit": "call TriggerAddAction(use, function WC3Poc_WorldPromptClick)\n"
                             "call TriggerRegisterPlayerUnitEvent(pick, p, EVENT_PLAYER_UNIT_SELECTED, null)",
        "WorldUpdatePrompt": "set WC3PocWorldPromptActor[i] = null\n"
                             "set WC3PocWorldPromptActor[i] = actor\n"
                             "if GetLocalPlayer() == p then\nendif",
        "WorldPromptClick": "if WC3PocWorldPromptActor[i] == WC3PocCivicWoodActor[i] then\n"
                            "set site = WC3Poc_WorldSiteAt(target)\n"
                            "call WC3Poc_WorldOpen(p, site, actor)\nendif",
        "WorldOpen": "set allowed = WC3Poc_WorldActorAllowed(p, site, actor)\n"
                     "call WC3Poc_QuestNpcInteract(p, contact, actor, port)\n"
                     "call WC3Poc_WorldSiteView(p, i, site, actor)",
        "WorldRoute": "if WC3PocUiPage[i] == WC3PocWorldContextPage[i] then\n"
                      "set WC3PocWorldContextAction[i * 16 + sibling] = null\n"
                      "call WC3Poc_UiDisplay(p, WC3PocWorldContextPage[i], false)\n"
                      "if WC3PocWorldContextSite[i] != WC3PocWorldBoundSite[i] or "
                      "WC3PocWorldContextActor[i] != WC3PocWorldBoundActor[i] or "
                      "not WC3Poc_WorldAction(p, i, n) then\nendif\nendif",
        "WorldAction": "set allowed = WC3Poc_WorldActorAllowed(p, site, actor)\n"
                       "call WC3Poc_FreightMenuShow(p, i, 1, 0, false)",
        "FreightFollowupLead": "set near = WC3Poc_QuestNpcNear(p, npc, actor, port)\n"
                              "call PingMinimapForPlayer(p, x, y, 5.0)",
    }
    return "".join(f"function WC3Poc_{name} takes nothing returns nothing\n{body}\nendfunction\n"
                   for name, body in hooks.items()).encode()


class PackedWorldEntryPointTests(unittest.TestCase):
    def test_game_archive_has_local_bindings_not_global_or_prototype(self):
        base = fixture()
        self.assertEqual(verify_world_entry_points(base)["renderedControls"],"not_run")
        for text in (b"set WC3PocHarborButton=otherframe",
                     b"call TriggerAddAction(buttonClick, function WC3Poc_HarborButtonClick )"):
            with self.subTest(text=text), self.assertRaisesRegex(ValueError,"global Harbor launcher"):
                verify_world_entry_points(base + text)
        with self.assertRaisesRegex(ValueError,"native shop fixture"):
            verify_world_entry_points(base + b"call WC3Poc_NativeServiceSetup(contact, raw)")
        with self.assertRaisesRegex(ValueError,"local entry point"):
            verify_world_entry_points(base.replace(b"WC3Poc_QuestNpcInteract",b"Missing"))


    def test_packed_dispatch_guard_cannot_be_replaced_by_a_comment_or_removed(self):
        original = fixture()
        self.assertEqual(verify_world_entry_points(original)["localDispatchGuard"], "present")
        for start in (b"if WC3PocUiPage", b"set WC3PocWorldContextAction",
                      b"if WC3PocWorldContextSite"):
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, "one-visit dispatch"):
                verify_world_entry_points(original.replace(start, b"// " + start))


    def test_packed_actor_snapshot_and_click_guard_must_be_live(self):
        original = fixture()
        self.assertEqual(verify_world_entry_points(original)["promptActorGuard"], "present")
        for start in (b"set WC3PocWorldPromptActor[i] = null",
                      b"set WC3PocWorldPromptActor[i] = actor",
                      b"if WC3PocWorldPromptActor"):
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, "actor guard"):
                verify_world_entry_points(original.replace(start, b"// " + start))
