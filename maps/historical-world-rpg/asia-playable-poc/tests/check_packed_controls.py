#!/usr/bin/env python3
"""Exercise selected handlers from a hash-bound private map with mocked game natives."""
import argparse
from contextlib import ExitStack
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import test_exact_local_selection as service
import test_nonmodal_panel as panels
import test_panel_runtime as panel_runtime
import test_explore_runtime as explore
import test_records_menu_runtime as records
import test_crew_menu_runtime as crew_menu
import test_growth_menu_runtime as growth_menu
import test_progression_runtime as progression
import test_crew_access_runtime as crew_access
import test_company_war_runtime as companies
import test_career_runtime as careers
import test_front_ration_runtime as land
import test_history_runtime as history
import test_legacy_post_provision as garrison
import test_legacy_supply_tech as supply_tech
import test_naval_screen_runtime as sea
import test_original_ship_dock as dock
import test_school_fund_runtime as schools
import test_import_runtime as import_runtime
import test_original_yard_runtime as yard
import test_original_starter_ships as opening
import test_opening_origin_advice as origin_advice
import test_original_captain_action as captain
import test_inventory_frame_guard as sheet_guard
import test_paid_bag_cells as bags
import test_starter_ledger_menu_runtime as ledger
import test_world_boot as boot
import test_world_service_journal as journal
import test_world_site_resilience as resilience
import test_story_integration as stories
import test_siege_integration as siege
import test_legacy_market_receipt as legacy_market
import test_original_local_quests as local_quests
import test_satchel_bags as bag_progress
import test_satchel_gear_ui as gear_compare
import test_legacy_wood_rebuild as timber
import test_native_acquired_hulls as hulls
import test_coast_compact_runtime as compact
import test_faith_runtime as faith
from verify_private_candidate import verify_bound_archive


def ledger_frames(bindings, functions):
    for target, source in {
        "DialogButton": "DialogAddButton",
        "Display": "DialogDisplay",
        "DialogClear": "DialogClear",
        "DialogTitle": "DialogSetMessage",
    }.items():
        bindings["WC3Poc_Ui" + target] = bindings[source]
    return ledger_run_functions(bindings, functions)


ledger_run_functions = ledger.run_functions
history_run_functions = history.run_functions
panel_run_functions = panel_runtime.run_functions
explore_run_functions = explore.run_functions
records_run_functions = records.run_functions
crew_run_functions = crew_menu.run_functions
growth_run_functions = growth_menu.run_functions


def panel_frames(bindings, functions):
    for target, source in {"DialogButton": "DialogAddButton", "Display": "DialogDisplay",
                           "DialogClear": "DialogClear", "DialogTitle": "DialogSetMessage"}.items():
        if source in bindings:
            bindings["WC3Poc_Ui" + target] = bindings[source]
    return panel_run_functions(bindings, functions)

def explore_frames(bindings, functions):
    for target, source in {"DialogButton": "DialogAddButton", "Display": "DialogDisplay",
                           "DialogClear": "DialogClear", "DialogTitle": "DialogSetMessage"}.items():
        if source in bindings:
            bindings["WC3Poc_Ui" + target] = bindings[source]
    return explore_run_functions(bindings, functions)

def records_frames(bindings, functions):
    for target, source in {"DialogButton": "DialogAddButton", "Display": "DialogDisplay",
                           "DialogClear": "DialogClear", "DialogTitle": "DialogSetMessage"}.items():
        if source in bindings:
            bindings["WC3Poc_Ui" + target] = bindings[source]
    return records_run_functions(bindings, functions)

def crew_frames(bindings, functions):
    for target, source in {"DialogButton": "DialogAddButton", "Display": "DialogDisplay",
                           "DialogClear": "DialogClear", "DialogTitle": "DialogSetMessage"}.items():
        if source in bindings:
            bindings["WC3Poc_Ui" + target] = bindings[source]
    return crew_run_functions(bindings, functions)


def growth_frames(bindings, functions):
    for target, source in {"DialogButton": "DialogAddButton", "Display": "DialogDisplay",
                           "DialogClear": "DialogClear", "DialogTitle": "DialogSetMessage"}.items():
        if source in bindings:
            bindings["WC3Poc_Ui" + target] = bindings[source]
    return growth_run_functions(bindings, functions)

def history_after_boot(bindings, functions):
    bindings["WC3PocBootComplete"] = True
    return history_run_functions(bindings, functions)


def check(candidate, expected_sha):
    archive, actual = verify_bound_archive(candidate, expected_sha, "candidate SHA-256 mismatch")
    starter_at_sea = opening.StarterShipIntegration(
        "test_at_sea_uses_that_hulls_physical_goods_and_exact_freight_then_docks_same_hull")
    starter_at_sea.packed_locale = True
    legacy_supply = supply_tech.LegacySupplyResearch(
        "test_paid_resupply_preserves_exact_rice_and_gold_and_matches_preview")
    legacy_supply.packed_locale = True
    captain_action = captain.OriginalCaptainAction(
        "test_native_cast_opens_only_selected_original_captains_existing_inventory")
    captain_action.packed_candidate = True
    service_order = yard.OriginalYardRuntime("test_open_from_actual_order_only_and_preserve_exact_actor")
    service_order.packed_candidate = True
    history_choice = history.HistoryTests("test_exact_prior_world_choice_changes_later_history_once")
    history_choice.packed_locale = True
    suite = unittest.TestSuite([
        legacy_supply,
        schools.SchoolFundRuntime("test_tuition_requires_exact_school_not_a_harbor_bystander"),
        service_order,
        yard.OriginalYardRuntime("test_original_alliance_is_checked_at_use_and_yard_type_and_handle_are_exact"),
        starter_at_sea,
        captain_action,
        service.ExactLocalSelection("test_duplicates_other_players_and_death_do_not_erase_the_remaining_visitors"),
        journal.JournalWorldSeparation("test_physical_location_owns_relocated_actions"),
        journal.JournalWorldSeparation("test_selected_vessel_binds_exact_hull_without_borrowing_another_berth"),
        journal.JournalWorldSeparation("test_open_local_view_expires_when_clerk_or_wharf_changes_owner_or_is_hidden"),
        resilience.WorldSiteResilience("test_origin_offer_requires_the_local_wharf_current_visitor_and_opening_window"),
        resilience.WorldSiteResilience("test_wharf_ship_service_requires_a_live_accessible_yard_in_the_same_port"),
        resilience.WorldContextDispatch("test_context_expires_when_visitor_leaves_or_selection_is_lost"),
        resilience.WorldContextDispatch("test_local_service_child_pages_close_on_departure_before_dispatch_or_refresh"),
        resilience.WorldContextDispatch("test_action_rechecks_selection_and_visitor_before_refresh_tick"),
        resilience.WorldContextDispatch("test_selecting_local_contact_opens_only_its_reachable_view"),
        stories.StoryIntegrationTests("test_missing_destination_contact_blocks_payment_and_rechecks_restored_site"),
        journal.JournalWorldSeparation("test_contextual_prompt_cannot_open_the_newly_selected_contact_using_the_old_label"),
        journal.JournalWorldSeparation("test_physical_location_owns_relocated_actions"),
        panel_runtime.PanelTests("test_diplomacy_rejects_changed_counterparty_and_preserves_clause"),
        panel_runtime.PanelTests("test_dock_rechecks_exact_ship_and_cargo_before_transfer"),
        panel_runtime.PanelTests("test_dock_selected_ship_offers_refit_and_yard_lists_local_commissions"),
        explore.ExploreRuntimeTests("test_local_chart_desk_binds_the_exact_visitor_across_each_wharf"),
        records.RecordsMenuTests("test_click_later_pages_and_show_only_owned_story_and_chart_records"),
        crew_menu.CrewMenuRuntimeTests("test_confirm_quote_and_bind_request_to_the_exact_living_companion"),
        crew_access.CrewAccessRuntimeTests("test_world_recruitment_alias_uses_actual_muster"),
        growth_menu.GrowthMenuRuntimeTests("test_stale_stat_allocation_revival_quote_and_foreign_buttons"),
        progression.ProgressionRuntimeTests("test_live_revival_uses_real_home_muster_and_refunds_native_failure"),
        service.LocalServiceVisitor("test_ashore_fallback_prefers_nearest_contact_not_town_center"),
        panels.NonmodalPanelTests("test_escape_engine_event_dismisses_only_the_triggering_players_view"),
        panels.NonmodalPanelTests("test_paginate_keep_button_identity_reject_stale_and_close"),
        panels.NonmodalPanelTests("test_state_per_player_and_no_remote_visual_mutation"),
        panels.NonmodalPanelTests("test_unbuilt_page_cannot_show_blank_cover_or_consume_action_rows"),
        bags.PaidBagCellRuntime("test_full_owned_bag_is_not_confused_with_empty_locked_bag"),
        bags.PaidBagCellRuntime("test_paid_unlock_before_store_and_sixth_bag_final_cell_does_not_touch_gear"),
        ledger.StarterLedgerMenuTests("test_confirmation_survives_only_the_original_contract_generation"),
        panel_runtime.PanelTests("test_freight_offers_expose_starter_contracts_only_at_the_exact_opening_visit"),
        panel_runtime.PanelTests("test_native_warehouse_root_reaches_accessories_without_warehouse_access"),
        panel_runtime.PanelTests("test_council_faith_uses_visible_research_dialog_without_school_access"),
        sheet_guard.InventoryFrameBoot("test_characters_only_overlay_closes_on_ship_selection_without_stealing_other_ui"),
        history_choice,
        history.HistoryTests("test_recovery_effect_is_one_time_and_needs_current_occupation"),
        opening.StarterShipIntegration("test_only_exact_original_ship_gets_a_first_selection_pin"),
        opening.StarterShipIntegration("test_first_lead_uses_own_origin_and_a_live_open_wharf"),
        opening.StarterShipIntegration("test_first_ashore_hint_uses_real_contact_and_no_quest_mutation"),
        opening.StarterShipIntegration("test_inherited_start_choice_pins_real_wharf_without_reselection"),
        origin_advice.OpeningOriginAdvice("test_origin_advice_stays_on_exact_order_with_no_extra_rewards"),
        origin_advice.OpeningOriginAdvice("test_actual_clerk_advice_requires_owned_fulfillment_and_respects_story_result"),
        land.FrontRationTests("test_supply_uses_real_surplus_and_never_overdraws_or_refreshes_a_war"),
        garrison.LegacyPostProvision("test_post_rice_follows_current_enlisted_soldiers_not_stale_unit_ownership"),
        sea.NavalScreenTests("test_lost_patrol_slot_cannot_be_reused_until_its_encounter_ends"),
        sea.NavalScreenTests("test_native_slot_is_reserved_for_its_own_sortie_not_another_convoy"),
        import_runtime.ImportTrafficTests("test_original_exact_armed_hull_earns_convoy_not_commissioned_xp"),
        import_runtime.ImportTrafficTests("test_original_capture_and_recapture_between_ticks_never_earns_reward"),
        panel_runtime.PanelTests("test_convoy_identity_and_prize_preview_are_checked_before_commit"),
        sea.NavalScreenTests("test_native_screen_settles_only_for_exact_armed_hull_without_commissioned_xp"),
        sea.NavalScreenTests("test_original_and_commissioned_hulls_share_one_real_campaign_settlement"),
        companies.CompanyWarRuntimeTests("test_field_supply_transfer_conserves_rations_and_restores_starved_receiver"),
        companies.CompanyHireTransactionTests("test_failed_muster_preserves_transferred_unit_and_refunds_then_retry_replaces"),
        panel_runtime.PanelTests("test_company_rechecks_roster_unit_rice_price_and_war_objective"),
        companies.CompanyWarRuntimeTests("test_local_warehouse_donation_stocks_real_campaign_and_preserves_bonded_lots"),
    ])
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(careers.CareerRuntimeTests))
    suite.addTests(unittest.defaultTestLoader.loadTestsFromTestCase(dock.OriginalShipDockTests))
    with tempfile.TemporaryDirectory() as tmp, ExitStack() as stack:
        root = Path(tmp)
        folder = root / "src"
        folder.mkdir()
        # Only institution seed data uses source to assemble its scenario fixture.
        # All land/sea and starter action handlers below use the packed script.
        (root / "scenario").symlink_to(land.SRC.parent.parent / "scenario")
        (folder / "institutions.j").symlink_to(land.SRC.with_name("institutions.j"))
        script = folder / "war3map.j"
        script.write_bytes(archive.read("war3map.j"))
        boot_runtime = boot.WorldBootTests(
            "test_generated_boot_is_single_use_and_stops_after_interrupted_phase")
        boot_runtime.packed_boot_script = script
        suite.addTest(boot_runtime)
        opening_impacts=stories.StoryIntegrationTests("test_early_port_stories_change_real_shared_state_only_once")
        opening_impacts.packed_story_script=script
        suite.addTest(opening_impacts)
        quote=stories.StoryIntegrationTests("test_choice_quote_reveals_actual_payout_trust_and_settled_public_effect")
        quote.packed_story_script=script
        suite.addTest(quote)
        long_route=stories.StoryIntegrationTests("test_early_and_late_routes_keep_live_journal_and_pay_once_in_one_campaign_state")
        long_route.packed_story_script=script
        suite.addTest(long_route)
        suite.addTest(compact.CoastalCompact("test_three_independent_assents_and_one_payment_only"))
        suite.addTest(compact.CoastalCompact("test_wrong_faction_refused_and_war_episode_or_seat_cutover_invalidates"))
        suite.addTest(faith.FaithRuntimeTests("test_public_grant_backs_both_networks_without_changing_personal_faith"))
        suite.addTest(faith.FaithRuntimeTests("test_conversion_gates_cost_reputation_and_records_same_transition_once"))
        for method in ("test_attach_once_to_exact_selected_acquired_hull_and_reuse_service",
                       "test_preserve_original_conflict_and_reject_unregistered_or_changed_owner",
                       "test_failed_registry_does_not_leave_unowned_ability_and_dead_hull_cannot_dispatch",
                       "test_native_cast_preserves_original_starter_and_exact_acquired_owner"):
            suite.addTest(hulls.AcquiredHullFixtureTests(method))
        suite.addTest(stories.StoryIntegrationTests("test_paid_story_ends_once_on_exact_traveler_transfer_and_recapture"))
        sequels=stories.StoryIntegrationTests("test_opening_freight_choices_lead_to_exact_second_commissions")
        sequels.packed_story_script=script
        suite.addTest(sequels)
        receipt = stories.StoryIntegrationTests("test_personal_receipt_never_claims_another_captains_world_outcome")
        receipt.packed_locale = True
        suite.addTest(receipt)
        suite.addTest(siege.SiegeIntegrationTests("test_original_attackers_and_paid_company_share_one_supply_authority"))
        sale = legacy_market.OriginalMarketReceiptTests("test_exact_named_market_can_reduce_only_matching_shared_demand_once")
        sale.packed_script = script
        suite.addTest(sale)
        quest = local_quests.LocalQuestTrust("test_original_local_work_opens_same_researched_warehouse_without_bypassing_access")
        quest.packed_script = script
        suite.addTest(quest)
        compare = gear_compare.SelectedHeroGearControls("test_comparison_uses_live_exact_incoming_and_worn_handles")
        compare.packed_script = script
        suite.addTest(compare)
        suite.addTest(timber.TimberRebuildTests("test_only_exact_native_item_with_committed_repair"))
        vendor = bag_progress.BagProgressionTests("test_outfitter_clicks_quote_and_cancel_or_buy_then_upgrade")
        vendor.packed_locale = True
        suite.addTest(vendor)
        opening_vendors = bag_progress.BagProgressionTests("test_opening_port_outfitters_quote_and_purchase_and_reject_unregistered_imposter")
        opening_vendors.packed_locale = True
        suite.addTest(opening_vendors)
        hero_cells = bags.PaidBagCellRuntime("test_extra_hero_can_wear_recover_and_receive_periodic_equipment_service")
        hero_cells.packed_runtime = True
        suite.addTest(hero_cells)
        suite.addTest(bags.PaidBagCellRuntime("test_all_original_and_expansion_heroes_have_distinct_paid_bags_and_gear"))
        for name in ("civic", "ports", "accord_keys", "world_services", "panel", "panel_nonmodal", "satchel_custody",
                     "satchel_bags", "satchel_paid_cells", "satchel_rewards", "warehouse", "politics", "progression", "garrison", "front", "company", "service_curve", "satchel_vendor", "crew", "routes", "survey", "naval", "ship_assignment", "imports", "commonwealth"):
            (folder / (name + ".j")).symlink_to(script)
        school_folder = root / "packed_schools"
        school_folder.mkdir()
        for name in ("world_services","institutions","civic","commonwealth","panel"):
            (school_folder / (name + ".j")).symlink_to(script)
        scope_folder = root / "packed_scope"
        scope_folder.mkdir()
        for name in ("accords", "faith", "commonwealth"):
            (scope_folder / (name + ".j")).symlink_to(script)
        for module, name, value in (
            (compact, "SRC", scope_folder), (faith, "SOURCE", scope_folder/"faith.j"),
            (hulls, "SRC", script), (schools, "SRC", school_folder),
            (stories, "SRC", folder), (siege, "SRC", folder), (bag_progress, "SOURCE", folder / "satchel_bags.j"), (service, "SRC", folder / "civic.j"), (journal, "SRC", script), (resilience, "SRC", script), (panels, "SRC", folder), (panel_runtime, "SRC", script), (panel_runtime, "run_functions", panel_frames), (explore, "SRC", script), (explore, "run_functions", explore_frames), (records, "ROOT", folder), (records, "run_functions", records_frames), (crew_menu, "SRC", folder), (crew_menu, "run_functions", crew_frames), (crew_access, "SRC", folder), (sheet_guard, "SRC", script),
            (timber, "CIVIC", script), (bags, "SRC", folder), (bags, "paid_custody", lambda packed, *_: packed),
            (bags, "paid_rewards", lambda packed: packed),
            (ledger, "SRC", script), (ledger, "run_functions", ledger_frames),
            (opening, "ROOT", root), (origin_advice, "SRC", folder), (yard, "ROOT", root), (dock, "SRC", script), (captain, "CAPTAIN_SCRIPT", script), (land, "SRC", script),
            (sea, "SRC", script), (import_runtime, "SRC", script), (garrison, "SRC", script), (supply_tech, "SRC", script), (companies, "SRC", script), (careers, "SRC", folder),
            (history, "SRC", script), (history, "run_functions", history_after_boot),
            (growth_menu, "SRC", script), (growth_menu, "run_functions", growth_frames),
            (progression, "SRC", folder / "progression.j"),
        ):
            stack.enter_context(patch.object(module, name, value))
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 94 or result.skipped:
        raise ValueError("packed control regression failed")
    return actual


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path)
    parser.add_argument("sha256")
    args = parser.parse_args()
    try:
        sha = check(args.candidate, args.sha256)
    except (OSError, ValueError) as error:
        parser.exit(1, str(error) + "\n")
    print(f"94 modeled packed-script checks passed: {sha}. Native Reforged not run.")
