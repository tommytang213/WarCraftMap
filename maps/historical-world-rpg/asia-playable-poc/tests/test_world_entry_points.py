import unittest

from verify_private_candidate import verify_world_entry_points


def fixture():
    hooks = {
        "WorldServicesInit": "call TriggerAddAction(use, function WC3Poc_WorldPromptClick)\n"
                             "call TriggerRegisterPlayerUnitEvent(pick, p, EVENT_PLAYER_UNIT_SELECTED, null)",
        "WorldUpdatePrompt": "set WC3PocWorldPromptActor[i] = null\n"
                             "set WC3PocWorldPromptActor[i] = actor\n"
                             "if GetLocalPlayer() == p then\nendif",
        "WorldPromptClick": "if WC3PocWorldPromptActor[i] == WC3PocCivicWoodActor[i] and "
                            "WC3PocCivicSelectionCount[i] == 1 and BlzGetTriggerFrame() == WC3PocWorldPrompt then\n"
                            "set site = WC3Poc_WorldSiteAt(target)\n"
                            "call WC3Poc_WorldOpen(p, site, actor)\nelse\n"
                            "call WC3Poc_OldClueShow(p, i, reply)\n"
                            "set opened = WC3Poc_WorldHelmOpen(p, i, actor)\n"
                            "call WC3Poc_WorldCompanyOpen(p, i, actor)\nendif",
        "WorldOpen": "set allowed = WC3Poc_WorldActorAllowed(p, site, actor)\n"
                     "call WC3Poc_QuestNpcInteract(p, contact, actor, port)\n"
                     "call WC3Poc_WorldSiteView(p, i, site, actor)",
        "WorldRoute": "if WC3PocUiPage[i] == WC3PocWorldContextPage[i] then\n"
                      "set WC3PocWorldContextAction[i * 16 + sibling] = null\n"
                      "call WC3Poc_UiDisplay(p, WC3PocWorldContextPage[i], false)\n"
                      "if WC3PocWorldContextSite[i] <= 0 or WC3PocCivicSelectionCount[i] != 1 or "
                      "(WC3PocCivicWoodActor[i] != WC3PocWorldContextActor[i] and WC3PocCivicWoodActor[i] != WC3PocWorldSite[WC3PocWorldContextSite[i]]) or "
                      "WC3PocWorldContextSite[i] != WC3PocWorldBoundSite[i] or "
                      "WC3PocWorldContextActor[i] != WC3PocWorldBoundActor[i] or "
                      "not WC3Poc_WorldActorAllowed(p, WC3PocWorldContextSite[i], WC3PocWorldContextActor[i]) or "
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


    def test_packed_route_requires_current_selection_and_visitor(self):
        original=fixture()
        for condition in (b"WC3PocCivicSelectionCount[i] != 1",
                          b"WC3PocCivicWoodActor[i] != WC3PocWorldContextActor[i]",
                          b"not WC3Poc_WorldActorAllowed(p, WC3PocWorldContextSite[i], WC3PocWorldContextActor[i])"):
            with self.subTest(condition=condition), self.assertRaisesRegex(ValueError, "one-visit dispatch"):
                verify_world_entry_points(original.replace(condition,b"false",1))

    def test_packed_actor_snapshot_and_click_guard_must_be_live(self):
        original = fixture()
        self.assertEqual(verify_world_entry_points(original)["promptActorGuard"], "present")
        for start in (b"set WC3PocWorldPromptActor[i] = null",
                      b"set WC3PocWorldPromptActor[i] = actor",
                      b"if WC3PocWorldPromptActor"):
            with self.subTest(start=start), self.assertRaisesRegex(ValueError, "actor guard"):
                verify_world_entry_points(original.replace(start, b"// " + start))

    def test_packed_prompt_requires_current_frame_and_one_selected_actor(self):
        original = fixture()
        for condition in (b" and WC3PocCivicSelectionCount[i] == 1",
                          b" and BlzGetTriggerFrame() == WC3PocWorldPrompt"):
            with self.subTest(condition=condition), self.assertRaisesRegex(ValueError, "actor guard"):
                verify_world_entry_points(original.replace(condition, b""))
        for action in (b"call WC3Poc_OldClueShow(p, i, reply)",
                       b"set opened = WC3Poc_WorldHelmOpen(p, i, actor)",
                       b"call WC3Poc_WorldCompanyOpen(p, i, actor)"):
            outer = original.replace(b"if WC3PocWorldPromptActor", action + b"\nif WC3PocWorldPromptActor", 1)
            with self.subTest(action=action), self.assertRaisesRegex(ValueError, "actor guard"):
                verify_world_entry_points(outer)


class PackedServiceSitesTests(unittest.TestCase):
    def test_actual_site_port_position_and_walkability_must_match(self):
        from verify_private_candidate import verify_packed_service_sites

        jass = (b'    call WC3Poc_WorldPlace(1, 7, 10.0, -20.0, 270.0, "outfitter")\n'
                b'    set WC3PocWorldExpected = 1\n')
        expected = [(1,7,10,-20,270)]
        dry = lambda x,y: (x,y) == (10,-20)
        self.assertEqual(verify_packed_service_sites(jass, expected, dry), 1)
        for wrong in (jass.replace(b"1, 7", b"2, 7"), jass.replace(b"10.0", b"11.0")):
            with self.assertRaisesRegex(ValueError, "differs from the authored site catalog"):
                verify_packed_service_sites(wrong, expected, dry)
        with self.assertRaisesRegex(ValueError, "service count differs"):
            verify_packed_service_sites(jass.replace(b"Expected = 1", b"Expected = 2"), expected, dry)
        with self.assertRaisesRegex(ValueError, "not on walkable land"):
            verify_packed_service_sites(jass, expected, lambda *_:False)

    def test_native_yard_uses_exact_original_handle_not_a_duplicate_new_site(self):
        from verify_private_candidate import verify_packed_service_sites

        jass = (b"function CreateShipyards takes nothing returns nothing\n"
                b"set u=CreateUnit(p,'h00Y',100.,-200.,270.)\n"
                b"set WC3PocOriginalYard[1]=u\nendfunction\n"
                b"    call WC3Poc_WorldAttachYard(1)\n"
                b"    set WC3PocWorldExpected = 1\n")
        expected = [(1,3,10,-20,270)]
        yards = {1:(b"CreateShipyards",b"u",100,-200)}
        def native_only(*_):
            self.fail("A reused native yard is not a new dry anchor.")
        self.assertEqual(verify_packed_service_sites(jass,expected,native_only,native_yards=yards),1)
        with self.assertRaisesRegex(ValueError, "bound original yard handle changed"):
            verify_packed_service_sites(jass.replace(b"Yard[1]=u", b"Yard[1]=other"),expected,
                                        native_only,native_yards=yards)
        with self.assertRaisesRegex(ValueError, "differs from the authored site catalog"):
            verify_packed_service_sites(jass.replace(b"WC3Poc_WorldAttachYard(1)",
                b'WC3Poc_WorldPlace(1, 3, 10.0, -20.0, 270.0, "shipyard")'),
                expected,native_only,native_yards=yards)


class PackedLobbyIdentityTests(unittest.TestCase):
    def test_title_distinguishes_derivative_and_preserves_exact_lobby_tail(self):
        import struct
        from build import MAP_NAME
        from verify_private_candidate import verify_lobby_identity

        header = struct.pack("<III",25,1,2)
        original = header + b"prior map\0inherited metadata"
        derived = header + MAP_NAME + b"\0inherited metadata"
        config = (b"function config takes nothing returns nothing\n"
                  b'call SetMapName("' + MAP_NAME + b'")\nendfunction\n')
        self.assertEqual(verify_lobby_identity(config,derived,original)["inheritedLobbyBytes"],"preserved")
        with self.assertRaisesRegex(ValueError,"lobby title"):
            verify_lobby_identity(config,original,original)
        with self.assertRaisesRegex(ValueError,"lobby title"):
            verify_lobby_identity(config.replace(MAP_NAME,b"wrong"),derived,original)
        with self.assertRaisesRegex(ValueError,"inherited slots"):
            verify_lobby_identity(config,derived+b" modified",original)
