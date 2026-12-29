"""Interactive guide layered over the same scene and legal gameplay actions."""
from ursina import Entity, Text, Button, Vec3, color, window, mouse, destroy

from game.tutorial import (SEED, SCOUT, BOAT, START, SITE, SAIL_HEX, LESSONS,
                           TutorialSession, build_checkpoint)
from game.phases import TurnPhase
from graphics.geometry import selection_ring
from graphics.island_scene import IslandScene


def rgb(*values):
    return color.rgb32(*values)


class TutorialView(IslandScene):
    """An isolated, retryable set of guided checkpoints, not a saved match."""
    history_available = False
    def __init__(self, *, on_menu, on_finish, camera_speed=100, zoom_speed=100):
        super().__init__(SEED, players=2, rising_tide=False, ocean_events=False,
                         creatures=False, on_menu=on_menu,
                         camera_speed=camera_speed, zoom_speed=zoom_speed)
        self.session = TutorialSession()
        self.on_finish = on_finish
        self.target_ring = None
        self.collapse_target = None
        self.guide = Entity(parent=self.ui_root, position=(0, .253, -.16))
        Entity(parent=self.guide, model="quad", scale=(.99, .205),
               color=color.rgba32(9, 31, 43, 248), z=.02)
        Entity(parent=self.guide, model="quad", scale=(.99, .005),
               position=(0, .101, 0), color=rgb(105, 219, 203))
        self.heading = Text(parent=self.guide, position=(-.466, .081, -.01),
                            scale=1.02, color=rgb(105, 219, 203))
        self.instruction = Text(parent=self.guide, position=(-.466, .043, -.01),
                                scale=.93, color=rgb(240, 247, 240), line_height=1.12)
        self.retry_button = self._button("Retry", -.343, self.retry_lesson, .23)
        self.focus_button = self._button("Focus", -.070, self.focus, .23)
        self.next_button = self._button("Next lesson", .292, self.next_lesson, .35)
        self._baseline = None
        self._describe_step()

    def _button(self, label, x, action, width):
        result = Button(parent=self.guide, text=label, position=(x, -.067, -.025),
                        scale=(width, .045), color=rgb(30, 65, 77),
                        highlight_color=rgb(57, 104, 115), pressed_color=rgb(38, 82, 87),
                        text_color=rgb(239, 246, 240), text_size=.85, radius=.07)
        result.on_click = action
        return result

    @property
    def step_id(self):
        return self.session.step.id if self.session.step else None

    def _step_target(self):
        step = self.session.step
        if step is None:
            return None
        return self.collapse_target if step.id == "coast_select" else step.target

    def _describe_step(self):
        from textwrap import wrap
        session = self.session
        lesson, step = session.lesson, session.step
        self.heading.text = f"LESSON {session.lesson_index + 1}/{len(LESSONS)}  |  {lesson.title}"
        if session.complete:
            self.instruction.text = "\n".join(wrap("Complete! " + lesson.recap, 65))
        else:
            self.instruction.text = "\n".join(wrap(
                f"{session.step_index + 1}/{len(lesson.steps)}  {step.instruction}", 65))
        self.next_button.disabled = not session.complete
        self.next_button.color = rgb(105, 219, 203) if session.complete else rgb(33, 49, 59)
        self.next_button.text_color = rgb(11, 35, 46) if session.complete else rgb(153, 176, 182)
        self.next_button.text = "Finish tutorial" if session.finished else "Next lesson"
        self.focus_button.disabled = session.lesson_index == 0
        self._baseline = (self.target.x, self.target.z, self.yaw, self.pitch, self.zoom)
        if self.target_ring is not None:
            destroy(self.target_ring)
            self.target_ring = None
        target = self._step_target()
        if target is not None:
            self.target_ring = Entity(parent=self.visuals[target],
                                     model=selection_ring(.99, .075),
                                     position=(0, .13, 0), double_sided=True,
                                     color=rgb(255, 219, 91))
        self._sync_guide()

    def _sync_guide(self):
        visible = not (self.role_panel.enabled or self.scorecard.enabled or self.tactical_panel.enabled)
        self.guide.enabled = visible
        self.guide.scale = min(1, max(.47, (window.aspect_ratio - .73) / 1.02))
        # Only the prescribed action is enabled; no alternate equipment actions
        # can invalidate the curated checkpoint through normal HUD buttons.
        self.equipment_panel.enabled = False
        self.controls.text = ("Follow the tutorial steps  |  Gold outer ring: practice target  |  Retry: reset lesson\n"
                              "WASD: pan  |  Arrows: orbit / tilt  |  Scroll: zoom  |  Home: reset camera  |  Esc: menu")
        if self.match is not None and self.match.finished:
            self.actor_text.text = "O: results | Retry: repeat lesson."
        if self.scorecard.enabled:
            self.scorecard.replay_button.text = "Retry lesson"

    def focus(self):
        if self.session.lesson_index == 0:
            return
        target = self._step_target()
        if target is None:
            match = self.match
            if match and self.actor_id is not None:
                target = match.location(self.actor_id)
            elif self.session.lesson_index in (2, 3, 4, 5):
                target = SAIL_HEX if self.session.lesson_index == 5 else SITE
            elif self.session.lesson_index == 6:
                target = self.collapse_target
        if target is None:
            self.reset_camera()
        else:
            x, z = target.world_xz()
            self.target = Vec3(x, 0, z)
            self.yaw, self.pitch, self.zoom = -30, 65, 18
            self._apply_camera()

    def _load_lesson(self):
        # Rebuild both model and visuals. No state from the previous attempt is retained.
        self.target_ring = None
        index = self.session.lesson_index
        self.rising_tide = index >= 6
        self.ocean_events = self.creatures_enabled = index == 6
        self.rebuild(SEED)
        self.reset_camera()
        cp = build_checkpoint(index, self.board)
        self.deployment = cp.deployment
        self.collapse_target = cp.collapse_target
        for placement in cp.deployment.placements:
            self._show_placement(placement)
        if cp.match is not None:
            self._start_match(cp.match)
        else:
            self._refresh_setup()
        self._describe_step()
        self.focus()

    def retry_lesson(self):
        self.session.retry()
        self._load_lesson()

    def _replay(self):
        if hasattr(self, "session"):
            self.retry_lesson()

    def next_lesson(self):
        if self.session.finished:
            self.on_finish()
        elif self.session.next_lesson():
            self._load_lesson()

    def _observe(self):
        step = self.step_id
        if step is None:
            self._sync_guide()
            return
        m = self.match
        dep = self.deployment
        x, z, yaw, pitch, zoom = self._baseline
        # Observe successful state transitions rather than treating any key press
        # as completion. Invalid or blocked actions cannot advance the lesson.
        done = False
        if step == "pan":
            done = abs(self.target.x-x)+abs(self.target.z-z) >= .15
        elif step == "orbit":
            done = abs(self.yaw-yaw)+abs(self.pitch-pitch) >= 1
        elif step == "zoom":
            done = abs(self.zoom-zoom) >= .5
        elif step == "inspect":
            done = self.selected is not None
        elif step == "roles_open":
            done = self.role_panel.enabled
        elif step == "roles_close":
            done = not self.role_panel.enabled
        elif step == "deploy_select":
            done = self.selected is not None and dep.valid_target(self.selected)
        elif step == "deploy_one":
            done = len(dep.placements) == 1
        elif step == "deploy_fill":
            done = dep.complete
        elif step == "start_match":
            done = m is not None and m.phase is TurnPhase.PREPARATION
        elif step == "select_scout" or step == "select_passenger":
            done = self.actor_id == SCOUT
        elif step == "walk_site":
            done = m.crew[SCOUT].land == SITE and SITE in m.artifact_sites
        elif step == "target_artifact":
            done = self.artifact_mode == "recover"
        elif step == "recover":
            done = bool(m.artifact_cargo(SCOUT))
        elif step == "board":
            done = m.crew[SCOUT].vessel_id == BOAT
        elif step == "select_helm":
            done = self.actor_id == BOAT
        elif step == "sail":
            done = m.vessels[BOAT].coord == SAIL_HEX
        elif step == "deposit_mode":
            done = self.artifact_mode == "deposit"
        elif step == "deposit":
            done = bool(m.artifact_secured(SCOUT)) and not m.crew[SCOUT].resolved
        elif step == "evacuate":
            done = m.crew[SCOUT].rescued
        elif step == "coast_select":
            done = self.selected == self.collapse_target
        elif step == "coast_confirm":
            done = m.last_collapse is not None and m.last_collapse.stress.coord == self.collapse_target
        elif step == "marine_preview":
            done = self.marine_range_view
        elif step == "marine_resolve":
            done = m.last_marine is not None and m.phase is TurnPhase.PREPARATION
        elif step == "surge":
            done = m.finished and m.last_surge is not None and self.scorecard.enabled
        elif step == "review":
            done = m.finished and m.results is not None and not self.scorecard.enabled
        if done:
            self.session.advance()
            self._describe_step()
        else:
            self._sync_guide()

    def click_tile(self, coord):
        if self.role_panel.enabled or self.scorecard.enabled or not self.session.step:
            return
        if "click" not in self.session.step.key.split("|"):
            return
        target = self._step_target()
        if target is not None and target != coord:
            self.status_text.text = "Choose the gold-ringed tutorial target, or use Focus."
            return
        if self.step_id == "deploy_select" and not self.deployment.valid_target(coord):
            self.status_text.text = "Choose an unoccupied dry land hex."
            return
        super().click_tile(coord)
        self._observe()

    def input(self, key):
        if self.role_panel.enabled or self.scorecard.enabled:
            super().input(key)
        elif key == "escape":
            super().input(key)
            return
        elif key == "left mouse down":
            # Screen-space buttons receive their own event; don't click through.
            if (self.guide.enabled and abs(mouse.x) < .50*self.guide.scale_x
                    and abs(mouse.y - self.guide.y) < .105*self.guide.scale_y):
                return
            super().input(key)
            return
        else:
            step = self.session.step
            # Camera remains available; guided practice cannot change seed/teams,
            # skip a phase, spend equipment, or prematurely reset the expedition.
            if (key in ("scroll up", "scroll down", "home")
                    or (step and key in step.key.split("|"))
                    or (key == "o" and self.session.finished)):
                super().input(key)
            else:
                return
        self._observe()

    def update(self):
        super().update()
        if hasattr(self, "session"):
            self._observe()
