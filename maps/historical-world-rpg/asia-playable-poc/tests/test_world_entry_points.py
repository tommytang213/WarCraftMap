import unittest

from verify_private_candidate import verify_world_entry_points


def fixture():
    hooks = {
        "WorldServicesInit": "call TriggerAddAction(use, function WC3Poc_WorldPromptClick)\n"
                             "call TriggerRegisterPlayerUnitEvent(pick, p, EVENT_PLAYER_UNIT_SELECTED, null)",
        "WorldPromptClick": "set site = WC3Poc_WorldSiteAt(target)\ncall WC3Poc_WorldOpen(p, site, actor)",
        "WorldOpen": "set allowed = WC3Poc_WorldActorAllowed(p, site, actor)\n"
                     "call WC3Poc_QuestNpcInteract(p, contact, actor, port)\n"
                     "call WC3Poc_WorldSiteView(p, i, site, actor)",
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
