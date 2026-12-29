"""Exercise real desktop menu entities and callbacks on an offscreen renderer."""
from panda3d.core import Filename
from ursina import scene, window, held_keys, time
from math import isclose
from unittest.mock import patch
from game.preferences import Preferences
from game.balance import ALPHA8, BASELINE, FLEET_BASELINE, STANDARD, TUNED, FLEET_TUNED


def run_menu_smoke(app, flow, config, screenshot=None):
    menu = flow.menu

    def render():
        for _ in range(3):
            app.taskMgr.step()
            app.graphicsEngine.renderFrame()

    def capture(suffix):
        render()
        if screenshot is not None:
            p = screenshot if not suffix else screenshot.with_name(screenshot.stem+suffix+screenshot.suffix)
            assert app.win.saveScreenshot(Filename.fromOsSpecific(str(p.resolve())))

    assert menu.enabled and menu.screen == "home" and flow.view is None
    capture("")
    menu.controls_button.on_click()
    assert menu.screen == "help"
    capture("_help")
    menu.back_button.on_click()
    menu.new_game_button.on_click()
    assert menu.screen == "setup"
    assert menu.config.players == config.players
    capture("_setup")
    menu.seed_field.text = "invalid"
    menu.start_button.on_click()
    assert flow.view is None and menu.error.text
    # All six option groups use the same real button bindings.
    for name, value in (("players", config.players), ("pace", "alpha8"),
                        ("crew_balance", "beta1"), ("fleet_balance", "beta1"),
                        ("calm", True), ("auto_deploy", True)):
        menu.choices[name, value].on_click()
        assert getattr(menu.config, name) == value
    menu.random_button.on_click()
    assert menu.seed_field.text.isdecimal()
    menu.seed_field.text = "-731"
    menu.start_button.on_click()
    view = flow.view
    assert not menu.enabled and view.enabled and view.ui_root.enabled
    assert view.board.seed == -731 and view.players == config.players
    assert view.match is None and view.deployment.complete
    assert view.pace is ALPHA8 and view.crew_balance is BASELINE and view.fleet_balance is FLEET_BASELINE
    assert not view.rising_tide and not view.ocean_events
    view.input("enter")
    match = view.match
    assert match is not None and not match.tide.enabled and not match.marine.enabled
    view.input("i")
    view.input("escape")
    assert not view.role_panel.enabled and not menu.enabled
    view.input("escape")
    assert menu.screen == "confirm" and menu.enabled and not view.enabled and not view.ui_root.enabled
    capture("_confirm")
    # The real dispatch path, including the disabled ancestor check, cannot
    # advance the paused match while the confirmation is open.
    phase, round_number, points = match.phase, match.round, match.points
    app.input("enter", is_raw=True)
    assert (match.phase, match.round, match.points) == (phase, round_number, points)
    app.input("escape", is_raw=True)
    assert not menu.enabled
    assert flow.view is view and view.match is match and view.ui_root.enabled and view.enabled
    view.input("escape")
    menu.cancel_button.on_click()
    assert flow.view is view and view.match is match and not menu.enabled
    view.input("escape")
    menu.confirm_button.on_click()
    render()
    assert flow.view is None and menu.screen == "home" and menu.enabled
    assert view not in scene.entities and view.ui_root not in scene.entities
    # Begin a new match with stable defaults and manual deployment.
    menu.new_game_button.on_click()
    for name, value in (("players", 4 if config.players != 4 else 2), ("pace", "standard"),
                        ("crew_balance", "tuned"), ("fleet_balance", "tuned"),
                        ("calm", False), ("auto_deploy", False)):
        menu.choices[name, value].on_click()
    menu.seed_field.text = "42"
    menu.start_button.on_click()
    new_view = flow.view
    assert new_view is not view and new_view.board.seed == 42
    assert new_view.match is None and not new_view.deployment.placements
    assert new_view.pace is STANDARD and new_view.crew_balance is TUNED and new_view.fleet_balance is FLEET_TUNED
    new_view.input("f")
    new_view.input("enter")
    assert new_view.match.tide.enabled and new_view.match.marine.enabled
    new_view.input("escape")
    menu.confirm_button.on_click()
    render()
    # Command-line quick start uses this same flow, without menu configuration.
    flow.start(config, start_match=True)
    assert flow.view.match is not None and not menu.enabled
    flow.request_menu()
    menu.confirm_button.on_click()
    render()
    assert flow.view is None and menu.enabled
    run_settings_smoke(app, flow, capture)
    run_tutorial_smoke(app, flow, capture)
    run_history_smoke(app, flow, capture)
    run_save_smoke(app, flow, config, capture)
    run_beta_smoke(app, flow, config, capture)
    print("MENU, SETTINGS, TUTORIAL, HISTORY AND SAVE/LOAD GRAPHICS SMOKE TEST PASSED")


def run_settings_smoke(app, flow, capture):
    menu = flow.menu
    store = flow.store
    assert not store.path.exists()
    original_config = menu.config
    # Cancel and Esc close the draft without persistence or menu configuration changes.
    menu.settings_button.on_click()
    assert menu.screen == "settings"
    settings = flow.settings
    capture("_settings_display")
    settings.choices["fullscreen", True].on_click()
    settings.values["camera_speed"][2].on_click()
    assert settings.draft.fullscreen and settings.draft.camera_speed == 125
    settings.cancel_button.on_click()
    assert menu.screen == "home" and not store.path.exists()
    assert flow.preferences == Preferences() and menu.config == original_config
    menu.settings_button.on_click()
    flow.settings.choices["resolution", "1600x900"].on_click()
    app.input("escape", is_raw=True)
    assert menu.screen == "home" and not store.path.exists()
    assert flow.preferences == Preferences()

    menu.settings_button.on_click()
    settings = flow.settings
    settings.choices["fullscreen", True].on_click()
    settings.choices["resolution", "1600x900"].on_click()
    settings.values["camera_speed"][2].on_click()
    settings.values["camera_speed"][2].on_click()
    settings.values["zoom_speed"][2].on_click()
    settings.tabs["audio"].on_click()
    settings.values["music_volume"][1].on_click()
    settings.values["sfx_volume"][2].on_click()
    capture("_settings_audio")
    settings.tabs["game"].on_click()
    capture("_settings_game")
    for name, value in (("players", 3), ("pace", "alpha8"), ("crew_balance", "beta1"),
                        ("fleet_balance", "beta1"), ("calm", True), ("auto_deploy", True)):
        settings.choices[name,value].on_click()
    # A malformed seed is not silently lost while switching tabs.
    menu.seed_field.text = "invalid"
    settings.tabs["audio"].on_click()
    settings.save_button.on_click()
    assert menu.screen == "settings" and settings.tab == "game"
    assert menu.seed_field.text == "invalid" and settings.warning
    assert not store.path.exists() and flow.preferences == Preferences()
    settings.random_button.on_click()
    assert menu.seed_field.text.isdecimal()
    menu.seed_field.text="-731"
    # Failed persistence must not commit the draft, even in memory.
    with patch.object(store, "save", side_effect=OSError("simulated write failure")):
        settings.save_button.on_click()
    assert menu.screen == "settings" and "Could not save" in settings.warning
    assert not store.path.exists() and flow.preferences == Preferences()
    settings.save_button.on_click()
    saved = store.load().preferences
    assert menu.screen == "home" and saved == flow.preferences == settings.draft
    assert saved.fullscreen and saved.resolution == "1600x900"
    assert (saved.camera_speed,saved.zoom_speed,saved.music_volume,saved.sfx_volume) == (150,125,70,90)
    assert menu.config == saved.game_defaults()
    # Saved auto-fill changes deployment, not whether the application has a menu.
    menu.new_game_button.on_click()
    assert menu.screen == "setup" and menu.seed_field.text == "-731" and flow.view is None
    menu.start_button.on_click()
    view = flow.view
    assert view.deployment.complete and view.match is None
    assert view.players == 3 and view.board.seed == -731
    assert view.pace == ALPHA8 and view.crew_balance == BASELINE and view.fleet_balance == FLEET_BASELINE
    assert not view.rising_tide
    assert view.camera_speed == 1.5 and view.zoom_speed == 1.25
    # Numeric changes affect actual camera input, not just stored values.
    view.reset_camera()
    initial_zoom = view.zoom
    view.input("scroll up")
    assert isclose(view.zoom, initial_zoom - 2.5)
    initial_yaw = view.yaw
    old_dt = time.dt
    try:
        time.dt = .05
        held_keys["right arrow"] = 1
        view.update()
    finally:
        time.dt = old_dt
        held_keys["right arrow"] = 0
    assert isclose(view.yaw, initial_yaw + 70*.05*1.5)
    view.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None

    # Reopening Settings reads the committed preferences; Restore Defaults is
    # still only a draft operation until Save Changes is pressed.
    menu.settings_button.on_click()
    settings = flow.settings
    assert settings.draft == saved
    settings.tabs["game"].on_click()
    settings.restore_button.on_click()
    assert settings.draft == Preferences() and menu.seed_field.text == "2026"
    settings.cancel_button.on_click()
    assert flow.preferences == saved and store.load().preferences == saved
    menu.settings_button.on_click()
    settings = flow.settings
    settings.restore_button.on_click()
    settings.save_button.on_click()
    assert flow.preferences == Preferences() == store.load().preferences
    assert menu.config == Preferences().game_defaults()
    assert menu.screen == "home"


def run_tutorial_smoke(app, flow, capture):
    from game.tutorial import (SEED, SCOUT, BOAT, START, SITE, BOAT_HEX,
                               SAIL_HEX, STATION)
    menu = flow.menu
    config, preferences = menu.config, flow.preferences
    menu.tutorial_button.on_click()
    view = flow.view
    assert flow.in_tutorial and view.players == 2 and view.board.seed == SEED
    assert view.step_id == "pan" and not menu.enabled
    capture("_tutorial_navigation")
    # Invalid actions and premature Next cannot bypass the tutorial.
    view.input("f")
    view.input("4")
    view.next_button.on_click()
    assert view.step_id == "pan" and view.players == 2 and not view.deployment.placements
    # Pause/discard dialog does not allow the hidden tutorial to progress.
    view.input("escape")
    assert menu.screen == "confirm" and not view.enabled
    app.input("enter", is_raw=True)
    assert view.step_id == "pan"
    menu.cancel_button.on_click()
    assert view.enabled and view.ui_root.enabled and not menu.enabled

    def hold(key):
        old_dt = time.dt
        try:
            time.dt = .1
            held_keys[key] = 1
            view.update()
        finally:
            time.dt = old_dt
            held_keys[key] = 0

    def key(name, expected):
        view.input(name)
        assert view.step_id == expected, (name, expected, view.step_id)

    def click(coord, expected):
        view.click_tile(coord)
        assert view.step_id == expected, (coord, expected, view.step_id)

    def next_lesson(index):
        assert view.session.complete
        view.next_button.on_click()
        assert view.session.lesson_index == index

    hold("w")
    assert view.step_id == "orbit"
    hold("right arrow")
    assert view.step_id == "zoom"
    key("scroll up", "inspect")
    click(START, None)
    next_lesson(1)
    key("i", "roles_close")
    assert view.role_panel.enabled and not view.guide.enabled
    key("escape", "deploy_select")
    # Cannot deploy onto the sea.
    click(BOAT_HEX, "deploy_select")
    click(START, "deploy_one")
    key("space", "deploy_fill")
    view.retry_button.on_click()
    assert view.step_id == "roles_open" and not view.deployment.placements
    key("i", "roles_close")
    key("i", "deploy_select")
    click(START, "deploy_one")
    key("space", "deploy_fill")
    key("f", "start_match")
    key("enter", None)
    assert view.match is not None
    next_lesson(2)
    assert SITE not in view.match.artifact_sites
    click(SITE, "select_scout")
    click(START, "walk_site")
    click(SITE, None)
    assert SITE in view.match.artifact_sites
    capture("_tutorial_discovery")
    next_lesson(3)
    click(SITE, "target_artifact")
    key("j", "recover")
    click(SITE, None)
    assert view.match.artifact_cargo(SCOUT)
    next_lesson(4)
    click(SITE, "board")
    click(BOAT_HEX, "select_helm")
    key("tab", "sail")
    assert view.actor_id == BOAT
    capture("_tutorial_sailing")
    click(SAIL_HEX, None)
    next_lesson(5)
    click(SAIL_HEX, "select_passenger")
    key("tab", "deposit_mode")
    key("p", "deposit")
    click(STATION, "evacuate")
    assert not view.match.crew[SCOUT].rescued and view.match.artifact_secured(SCOUT)
    click(STATION, None)
    assert view.match.crew[SCOUT].rescued
    capture("_tutorial_rescue")
    next_lesson(6)
    click(view.collapse_target, "coast_confirm")
    key("enter", "marine_preview")
    assert view.match.last_collapse.stress.submerged
    key("m", "marine_resolve")
    capture("_tutorial_hazards")
    key("enter", None)
    assert view.match.last_marine is not None
    next_lesson(7)
    capture("_tutorial_surge")
    key("enter", "review")
    assert view.match.finished and view.scorecard.enabled and not view.guide.enabled
    view.input("l")
    assert view.scorecard.enabled and not view.history_panel.enabled
    capture("_tutorial_scores")
    key("o", None)
    assert view.session.finished and view.guide.enabled
    capture("_tutorial_complete")
    view.next_button.on_click()
    assert flow.view is None and menu.enabled and menu.screen == "home"
    assert menu.config == config and flow.preferences == preferences and not flow.in_tutorial
    # Independent launch, confirmed exit, and no training settings leakage.
    menu.tutorial_button.on_click()
    retry = flow.view
    assert retry is not view and retry.step_id == "pan"
    retry.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None and menu.config == config
    assert flow.store.load().preferences == preferences


def run_history_smoke(app, flow, capture):
    from dataclasses import replace
    from game.history import EventCategory as EC
    from game.tutorial import (build_checkpoint, SEED, START, SITE, SCOUT,
                               BOAT_HEX, SAIL_HEX, STATION)
    menu = flow.menu
    config = replace(menu.config, seed=SEED, players=2, auto_deploy=False, calm=True,
                     pace="standard", crew_balance="tuned", fleet_balance="tuned")
    # A regular match (not TutorialView) with curated legal manual deployment.
    view = flow.start(config)
    view.input("l")
    assert not view.history_panel.enabled and view.match is None
    for placement in build_checkpoint(2).deployment.placements:
        view.click_tile(placement.coord)
        view.input("space")
    view.input("enter")
    view.input("enter")
    m = view.match
    assert m is not None and SITE not in m.artifact_sites
    view.click_tile(START)
    view.click_tile(SITE)
    view.input("j")
    view.click_tile(SITE)
    assert len(m.artifact_cargo(SCOUT)) == 1
    # Rejected operations, modal navigation and filters cannot alter game rules.
    state = (m.history, m.round, m.phase, m.points, view.actor_id, view.selected)
    view.input("l")
    p = view.history_panel
    assert p.enabled and not view.hud_left.enabled and not view.hud_right.enabled
    assert p.browser.visible[0].message.startswith("Coral Scout 1 recovered")
    assert p.browser.page_count > 1
    capture("_history_all")
    view.input("enter")
    view.input("r")
    view.click_tile(BOAT_HEX)
    assert state == (m.history, m.round, m.phase, m.points, view.actor_id, view.selected)
    view.input("page down")
    assert p.browser.page == 1
    view.input("page up")
    assert p.browser.page == 0
    p.category_buttons[EC.TREASURE].on_click()
    assert all(e.category is EC.TREASURE for e in p.browser.visible)
    p.older_round.on_click()
    assert p.browser.round_number == 1
    p.round_button.on_click()
    assert p.browser.round_number is None
    p.team_button.on_click()
    assert p.browser.team == "Coral" and all(e.team == "Coral" for e in p.browser.visible)
    capture("_history_filtered")
    p.category_buttons[EC.SURGE].on_click()
    assert p.empty.enabled and not p.browser.visible
    capture("_history_empty")
    view.input("escape")
    assert not p.enabled and view.hud_left.enabled and view.hud_right.enabled and not menu.enabled
    assert state == (m.history, m.round, m.phase, m.points, view.actor_id, view.selected)
    view.click_tile(BOAT_HEX)
    view.input("tab")
    view.click_tile(SAIL_HEX)
    view.input("tab")
    view.input("p")
    view.click_tile(STATION)
    assert m.artifact_secured(SCOUT) and not m.crew[SCOUT].rescued
    # The normal scorecard can open the log without advancing or resetting play.
    view.input("o")
    assert view.scorecard.enabled
    view.input("l")
    assert view.history_panel.enabled and not view.scorecard.enabled
    assert view.history_panel.browser.visible[0].message.startswith("Coral Scout 1 deposited")
    view.history_panel.close_button.on_click()
    assert not view.history_panel.enabled
    view.input("escape")
    assert menu.enabled and menu.screen == "confirm"
    menu.confirm_button.on_click()
    assert flow.view is None
    # A fresh normal game has a fresh log and the original match remains untouched.
    flow.start(config, start_match=True)
    other = flow.view
    other.input("l")
    assert other.history_panel.enabled
    assert other.match.history[0].sequence == 1
    assert len(other.match.history) < len(m.history)
    assert not any(e.category is EC.MOVEMENT for e in other.match.history)
    other.input("l")
    other.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None


def run_save_smoke(app, flow, config, capture):
    from dataclasses import replace
    from game.savegame import snapshot, RECOVERY
    from game.tutorial import (build_checkpoint, SEED, START, SITE, SCOUT,
                               BOAT_HEX, SAIL_HEX, STATION)
    menu, store = flow.menu, flow.save_store
    # Use a real match with artifact cargo, a shared vessel and permanent
    # deposit, then restore it into a new scene and inspect actual rendering.
    matrix_players = config.players
    config = replace(config, seed=SEED, players=2, auto_deploy=False, calm=True,
                     pace="standard", crew_balance="tuned", fleet_balance="tuned")
    view = flow.start(config)
    view.input("f5")
    assert not menu.enabled and view.match is None
    for placement in build_checkpoint(2).deployment.placements:
        view.click_tile(placement.coord)
        view.input("space")
    view.input("enter")
    assert store.info(RECOVERY).occupied
    view.input("enter")
    view.click_tile(START)
    view.click_tile(SITE)
    view.input("j")
    view.click_tile(SITE)
    view.click_tile(BOAT_HEX)
    view.input("tab")
    view.click_tile(SAIL_HEX)
    view.input("tab")
    view.input("p")
    view.click_tile(STATION)
    m = view.match
    assert m.artifact_secured(SCOUT) and not m.crew[SCOUT].rescued
    original = snapshot(flow.current_config(),view.deployment,m)
    assert store.load(RECOVERY).match.history == m.history
    unchanged_recovery=store.path(RECOVERY).read_bytes()
    view.input("l")
    view.input("l")
    view.input("c")
    assert store.path(RECOVERY).read_bytes() == unchanged_recovery
    # Open save screen directly with a key, name then save a slot.
    view.input("f5")
    assert menu.screen == "saves" and menu.save_mode == "save"
    assert not view.enabled and not view.ui_root.enabled
    menu.slot_buttons["slot1"].on_click()
    menu.save_name_field.text = "Harbor expedition"
    capture("_save_slots")
    app.input("enter",is_raw=True)  # disabled board cannot spend a turn
    assert snapshot(flow.current_config(),view.deployment,m) == original
    menu.save_action.on_click()
    assert store.info("slot1").name == "Harbor expedition"
    first = store.path("slot1").read_bytes()
    # Overwrite requires a second deliberate press; Back keeps the old file.
    menu.save_name_field.text = "Replacement"
    menu.save_action.on_click()
    assert menu.overwrite_pending and store.path("slot1").read_bytes() == first
    menu.back_button.on_click()
    assert menu.screen == "confirm"
    menu.cancel_button.on_click()
    assert view.enabled and m is view.match and not menu.enabled
    # Save another name through the pause menu.
    view.input("escape")
    menu.pause_save_button.on_click()
    menu.slot_buttons["slot2"].on_click()
    menu.save_name_field.text = "Second expedition"
    menu.save_action.on_click()
    assert store.info("slot2").occupied
    menu.back_button.on_click()
    menu.confirm_button.on_click()
    assert flow.view is None and menu.screen == "home"
    # An invalid file remains safely marked unavailable.
    store.path("slot3").write_text("{broken")
    recovery_bytes = store.path(RECOVERY).read_bytes()
    menu.load_button.on_click()
    assert menu.screen == "saves" and menu.save_mode == "load"
    menu.slot_buttons["slot3"].on_click()
    assert menu.save_action.disabled and flow.view is None
    menu.slot_buttons["slot1"].on_click()
    capture("_load_slots")
    menu.save_action.on_click()
    loaded = flow.view
    assert loaded is not view and loaded.enabled and not menu.enabled
    assert snapshot(flow.current_config(),loaded.deployment,loaded.match) == original
    assert loaded.match.history == m.history
    assert loaded.crew_visuals[SCOUT].parent is loaded.vessel_visuals[loaded.match.crew[SCOUT].vessel_id]
    assert store.path(RECOVERY).read_bytes() == recovery_bytes
    capture("_loaded_board")
    loaded.input("l")
    assert loaded.history_panel.enabled and loaded.history_panel.browser.entries == m.history
    loaded.input("l")
    loaded.input("enter")
    assert store.load(RECOVERY).match.phase == loaded.match.phase
    assert store.path("slot1").read_bytes() == first
    loaded.input("escape")
    menu.confirm_button.on_click()
    menu.load_button.on_click()
    menu.slot_buttons[RECOVERY].on_click()
    menu.save_action.on_click()
    assert flow.view.match.phase is loaded.match.phase
    assert not flow.view.match.finished
    flow.view.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None and menu.screen == "home"
    # Tutorial remains isolated and cannot expose or replace the recovery slot.
    latest = store.path(RECOVERY).read_bytes()
    menu.tutorial_button.on_click()
    flow.view.input("f5")
    assert not menu.enabled
    flow.view.input("escape")
    assert menu.pause_save_button is None
    menu.confirm_button.on_click()
    assert store.path(RECOVERY).read_bytes() == latest

    # Exercise full-hazard restore and actual terminal scorecard for the
    # matrix's team count, including rendered submerged hexes.
    hazard = replace(config, seed=42, players=matrix_players, calm=False)
    view = flow.start(hazard,start_match=True)
    m = view.match
    for _ in range(600):
        if m.finished or m.tide.flooded:
            break
        if m.collapse_targets:
            m.collapse(min(m.collapse_targets,key=lambda h:(m.tide.integrity[h],h)))
        else:
            m.advance_phase()
    assert m.tide.flooded and not m.finished
    store.save("slot4","Flooded expedition",flow.current_config(),view.deployment,m)
    frozen = snapshot(flow.current_config(),view.deployment,m)
    flow.request_menu()
    menu.confirm_button.on_click()
    menu.load_button.on_click()
    menu.slot_buttons["slot4"].on_click()
    menu.save_action.on_click()
    view=flow.view
    assert snapshot(flow.current_config(),view.deployment,view.match)==frozen
    assert view.flood_visuals==view.match.tide.flooded
    assert len(view.crew_visuals)==6*matrix_players
    m=view.match
    for _ in range(1200):
        if m.finished:
            break
        if m.collapse_targets:
            m.collapse(min(m.collapse_targets,key=lambda h:(m.tide.integrity[h],h)))
        else:
            m.advance_phase()
    assert m.finished
    store.save("slot4","Final expedition",flow.current_config(),view.deployment,m,overwrite=True)
    expected=m.results
    flow.request_menu()
    menu.confirm_button.on_click()
    menu.load_button.on_click()
    menu.slot_buttons["slot4"].on_click()
    menu.save_action.on_click()
    view=flow.view
    assert view.scorecard.enabled and view.match.results==expected
    view.input("f5")
    assert menu.screen=="saves" and not view.enabled
    menu.slot_buttons["slot4"].on_click()
    menu.save_action.on_click()
    assert menu.overwrite_pending
    menu.save_action.on_click()
    assert store.info("slot4").phase=="Complete"
    menu.back_button.on_click()
    menu.cancel_button.on_click()
    assert view.scorecard.enabled
    view.input("l")
    assert view.history_panel.enabled
    view.input("l")
    view.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None


def run_beta_smoke(app, flow, config, capture):
    """Regression coverage for real menu navigation and recovery failures."""
    from dataclasses import replace
    from game.savegame import RECOVERY, SaveError, snapshot
    menu, store = flow.menu, flow.save_store
    view = flow.start(replace(config, seed=9223372036854775807, calm=True),
                      start_match=True)
    match = view.match
    old = store.path(RECOVERY).read_bytes()
    with patch.object(store, "save", side_effect=SaveError("simulated unavailable directory")) as failed:
        view.input("enter")
        assert failed.call_count == 1
        assert view.recovery_banner.enabled and flow.recovery_warning
        view.input("c")
        assert failed.call_count == 1  # An inspection must not retry a write.
        assert view.recovery_banner.enabled
        assert store.path(RECOVERY).read_bytes() == old
        assert view.seed_text.width * view.seed_text.scale_x <= .335
        capture("_recovery_warning")
        view.input("o")
        assert view.scorecard.enabled and view.scorecard.recovery_warning.enabled
        capture("_recovery_scorecard")
        view.input("o")
        view.input("escape")
        assert menu.recovery_warning and menu.screen == "confirm"
        capture("_recovery_pause")
        menu.pause_save_button.on_click()
        assert menu.recovery_warning
        menu.back_button.on_click()
        menu.cancel_button.on_click()
    frozen = snapshot(flow.current_config(),view.deployment,match)
    # Users can still save a named slot when the previous recovery attempt failed.
    view.input("f5")
    menu.save_name_field.text = "W"*32
    with patch.object(menu, "save_slots", wraps=menu.save_slots) as catalog:
        menu.slot_buttons["slot3"].on_click()
        assert not catalog.called
    assert menu.save_name_field.text == "W"*32
    menu.save_action.on_click()  # slot3 held an invalid save in Alpha 5 smoke
    assert menu.overwrite_pending
    menu.save_action.on_click()
    assert store.info("slot3").name == "W"*32
    assert snapshot(flow.current_config(),view.deployment,match) == frozen
    assert store.path(RECOVERY).read_bytes() == old
    capture("_long_save_name")
    menu.back_button.on_click()
    menu.cancel_button.on_click()
    assert view.recovery_banner.enabled
    view.input("enter")
    assert not view.recovery_banner.enabled and not flow.recovery_warning
    assert store.load(RECOVERY).match.phase == match.phase
    view.input("escape")
    menu.confirm_button.on_click()
    # A cached row is only presentation; an actual load must still validate.
    menu.load_button.on_click()
    menu.slot_buttons["slot3"].on_click()
    capture("_long_load_name")
    slot = store.path("slot3")
    original = slot.read_bytes()
    slot.write_text("{damaged after opening catalog")
    menu.save_action.on_click()
    assert flow.view is None and menu.screen == "saves"
    assert menu.save_action.disabled and menu.save_infos["slot3"].error
    slot.write_bytes(original)
    menu.back_button.on_click()
    menu.load_button.on_click()
    menu.slot_buttons["slot3"].on_click()
    menu.save_action.on_click()
    assert snapshot(flow.current_config(),flow.view.deployment,flow.view.match) == frozen
    flow.view.input("escape")
    menu.confirm_button.on_click()
    assert flow.view is None and menu.screen == "home"
