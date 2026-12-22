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
import test_company_war_runtime as companies
import test_career_runtime as careers
import test_front_ration_runtime as land
import test_history_runtime as history
import test_legacy_post_provision as garrison
import test_legacy_supply_tech as supply_tech
import test_naval_screen_runtime as sea
import test_original_ship_dock as dock
import test_original_yard_runtime as yard
import test_original_starter_ships as opening
import test_original_captain_action as captain
import test_paid_bag_cells as bags
import test_starter_ledger_menu_runtime as ledger
import test_world_boot as boot
import test_world_service_journal as journal
import test_world_site_resilience as resilience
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
        service_order,
        yard.OriginalYardRuntime("test_original_alliance_is_checked_at_use_and_yard_type_and_handle_are_exact"),
        starter_at_sea,
        captain_action,
        service.ExactLocalSelection("test_duplicates_other_players_and_death_do_not_erase_the_remaining_visitors"),
        journal.JournalWorldSeparation("test_physical_location_owns_relocated_actions"),
        resilience.WorldSiteResilience("test_origin_offer_requires_the_local_wharf_current_visitor_and_opening_window"),
        service.LocalServiceVisitor("test_ashore_fallback_prefers_nearest_contact_not_town_center"),
        panels.NonmodalPanelTests("test_escape_engine_event_dismisses_only_the_triggering_players_view"),
        panels.NonmodalPanelTests("test_paginate_keep_button_identity_reject_stale_and_close"),
        panels.NonmodalPanelTests("test_state_per_player_and_no_remote_visual_mutation"),
        panels.NonmodalPanelTests("test_unbuilt_page_cannot_show_blank_cover_or_consume_action_rows"),
        bags.PaidBagCellRuntime("test_full_owned_bag_is_not_confused_with_empty_locked_bag"),
        bags.PaidBagCellRuntime("test_paid_unlock_before_store_and_sixth_bag_final_cell_does_not_touch_gear"),
        ledger.StarterLedgerMenuTests("test_confirmation_survives_only_the_original_contract_generation"),
        history_choice,
        history.HistoryTests("test_recovery_effect_is_one_time_and_needs_current_occupation"),
        opening.StarterShipIntegration("test_only_exact_original_ship_gets_a_first_selection_pin"),
        opening.StarterShipIntegration("test_first_lead_uses_own_origin_and_a_live_open_wharf"),
        opening.StarterShipIntegration("test_first_ashore_hint_uses_real_contact_and_no_quest_mutation"),
        land.FrontRationTests("test_supply_uses_real_surplus_and_never_overdraws_or_refreshes_a_war"),
        garrison.LegacyPostProvision("test_post_rice_follows_current_enlisted_soldiers_not_stale_unit_ownership"),
        sea.NavalScreenTests("test_native_screen_settles_only_for_exact_armed_hull_without_commissioned_xp"),
        sea.NavalScreenTests("test_original_and_commissioned_hulls_share_one_real_campaign_settlement"),
        companies.CompanyWarRuntimeTests("test_field_supply_transfer_conserves_rations_and_restores_starved_receiver"),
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
        for name in ("civic", "ports", "world_services", "panel", "panel_nonmodal", "satchel_custody",
                     "satchel_bags", "satchel_paid_cells", "satchel_rewards", "warehouse", "politics", "progression"):
            (folder / (name + ".j")).symlink_to(script)
        for module, name, value in (
            (service, "SRC", folder / "civic.j"), (journal, "SRC", script), (resilience, "SRC", script), (panels, "SRC", folder),
            (bags, "SRC", folder), (bags, "paid_custody", lambda packed, *_: packed),
            (bags, "paid_rewards", lambda packed: packed),
            (ledger, "SRC", script), (ledger, "run_functions", ledger_frames),
            (opening, "ROOT", root), (yard, "ROOT", root), (dock, "SRC", script), (captain, "CAPTAIN_SCRIPT", script), (land, "SRC", script),
            (sea, "SRC", script), (garrison, "SRC", script), (supply_tech, "SRC", script), (companies, "SRC", script), (careers, "SRC", folder),
            (history, "SRC", script), (history, "run_functions", history_after_boot),
        ):
            stack.enter_context(patch.object(module, name, value))
        result = unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or result.testsRun != 35 or result.skipped:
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
    print(f"35 modeled packed-script checks passed: {sha}. Native Reforged not run.")
