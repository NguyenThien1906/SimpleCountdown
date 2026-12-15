from __future__ import annotations

import ctypes
from ctypes import wintypes
from datetime import datetime
import sys
import time
import tkinter as tk
from tkinter import messagebox
from typing import Any, List, Optional, Tuple

from assets import (
    Account,
    Assistant,
    BuilderApprentice,
    BuilderBite,
    BuilderPotion,
    ClockTower,
    Helper,
    LabPotion,
    LabAssistant,
    PetPotion,
    StudySoup,
)
from data import _simulate_elapsed

MILLISECONDS_PER_SECOND = 1_000


class TaskbarNotification:
    """Manage flashing for a Tk application's Windows taskbar window."""

    def __init__(self, overview) -> None:
        self.overview = overview

    def flash_until_foreground(self) -> None:
        if sys.platform != "win32":
            return

        class FlashWindowInfo(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.UINT),
                ("hwnd", wintypes.HWND),
                ("dwFlags", wintypes.DWORD),
                ("uCount", wintypes.UINT),
                ("dwTimeout", wintypes.DWORD),
            ]

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        get_ancestor = user32.GetAncestor
        get_ancestor.argtypes = [wintypes.HWND, wintypes.UINT]
        get_ancestor.restype = wintypes.HWND
        flash_window = user32.FlashWindowEx
        flash_window.argtypes = [ctypes.POINTER(FlashWindowInfo)]
        flash_window.restype = wintypes.BOOL
        window_handle = self.overview.winfo_toplevel().winfo_id()
        top_level_handle = get_ancestor(window_handle, 2)
        info = FlashWindowInfo(
            ctypes.sizeof(FlashWindowInfo),
            top_level_handle or window_handle,
            0x00000002 | 0x0000000C,
            0,
            0,
        )
        flash_window(ctypes.byref(info))

    def stop_flash(self) -> None:
        if sys.platform != "win32":
            return

        class FlashWindowInfo(ctypes.Structure):
            _fields_ = [
                ("cbSize", wintypes.UINT),
                ("hwnd", wintypes.HWND),
                ("dwFlags", wintypes.DWORD),
                ("uCount", wintypes.UINT),
                ("dwTimeout", wintypes.DWORD),
            ]

        user32 = ctypes.WinDLL("user32", use_last_error=True)
        get_ancestor = user32.GetAncestor
        get_ancestor.argtypes = [wintypes.HWND, wintypes.UINT]
        get_ancestor.restype = wintypes.HWND
        flash_window = user32.FlashWindowEx
        flash_window.argtypes = [ctypes.POINTER(FlashWindowInfo)]
        flash_window.restype = wintypes.BOOL
        window_handle = self.overview.winfo_toplevel().winfo_id()
        top_level_handle = get_ancestor(window_handle, 2)
        info = FlashWindowInfo(
            ctypes.sizeof(FlashWindowInfo),
            top_level_handle or window_handle,
            0,
            0,
            0,
        )
        flash_window(ctypes.byref(info))


class WindowsNotification:
    """Coordinate Windows notification behavior for the application."""

    TaskbarNotification = TaskbarNotification

    def __init__(self, overview) -> None:
        self.overview = overview
        self.taskbar = self.TaskbarNotification(overview)

    def flash_taskbar_until_foreground(self) -> None:
        self.taskbar.flash_until_foreground()

    def stop_taskbar_flash(self) -> None:
        self.taskbar.stop_flash()


class TimerUpdateController:
    """Advance timer and helper state and keep overview rows synchronized."""
    NANOSECONDS_PER_MILLISECOND = 1_000_000
    LOW_POWER_TIMER_THRESHOLD_SECONDS = 5 * 60
    LOW_POWER_REFRESH_PHASES = 10

    # Initialize from a TimerApp overview object and create notification state.
    def __init__(self, overview) -> None:
        self.overview = overview
        self._last_tick_time_ns = time.monotonic_ns()
        self._elapsed_remainder_ns = 0
        self._elapsed_remainder_ms = 0
        self._completion_flash_elapsed_ms = 0
        self._low_power_refresh_phase = 0
        self.windows_notification = WindowsNotification(overview)
        self._flash_taskbar_until_foreground = (
            self.windows_notification.flash_taskbar_until_foreground
        )
        self._stop_taskbar_flash = (
            self.windows_notification.stop_taskbar_flash
        )
        self._summary_base_tags: dict[str, Tuple[str, ...]] = {}
        self._unnoticed_timer_ids: set[str] = set()
        self._unnoticed_boost_ids: set[str] = set()
        self._completion_flash_phase = False

    # Advance timers and helpers by elapsed time, update Tk rows,
    # notify completed items, and schedule the next call; returns None.
    def tick(self) -> None:
        overview = self.overview
        
        # Measure monotonic elapsed time and retain any fractional second.
        now_ns = time.monotonic_ns()
        elapsed_ns = max(0, now_ns - self._last_tick_time_ns)
        self._last_tick_time_ns = now_ns
        elapsed_milliseconds, self._elapsed_remainder_ns = divmod(
            self._elapsed_remainder_ns + elapsed_ns,
            self.NANOSECONDS_PER_MILLISECOND,
        )
        elapsed_seconds, self._elapsed_remainder_ms = divmod(
            self._elapsed_remainder_ms + elapsed_milliseconds,
            MILLISECONDS_PER_SECOND,
        )
        # If no whole milliseconds have elapsed, schedule the next tick and return.
        if elapsed_milliseconds == 0:
            self._schedule_next_tick(self._last_tick_time_ns)
            return

        # Snapshot states before simulation for notifications.
        previous_timer_times = {
            timer_id: timer.actual_time_left
            for timer_id, timer in overview._timer_items
        }
        previous_assistant_tracking = {
            item_id: self.tracking_seconds(assistant)
            for item_id, assistant, *_ in overview._assistant_items
        }

        # Simulate elapsed time for each account's timers and helpers.
        for account in overview.accounts:
            _simulate_elapsed(account, elapsed_seconds)

        # Detect completions and force those timer rows to refresh immediately.
        timer_completed = False # for global notif
        completed_timer_ids: set[str] = set()
        for timer_id, timer in overview._timer_items:
            timer_completed_now = (
                previous_timer_times[timer_id] > 0
                and timer.actual_time_left == 0
            )
            if timer_completed_now:
                completed_timer_ids.add(timer_id)
                if overview.is_timer_section_tracked(timer):
                    timer_completed = True
                    self._unnoticed_timer_ids.add(timer_id)
                    overview.global_features.notify_timer_completed(timer)

        # Detect completed boost tracking and notify for newly finished boosts.
        boost_completed = False
        for item_id, assistant, *_ in overview._assistant_items:
            if (
                overview.settings.track_boosts
                and self.is_trackable_boost(assistant)
                and not (
                    isinstance(assistant, ClockTower)
                    and self._clock_tower_tracking_disabled_for_row(item_id)
                )
                and previous_assistant_tracking[item_id] > 0
                and self.tracking_seconds(assistant) == 0
                and (isinstance(assistant, ClockTower) or not assistant.assigned)
                and overview.is_tree_item_section_tracked(item_id)
            ):
                self._unnoticed_boost_ids.add(item_id)
                overview.global_features.notify_boost_completed(
                    "Builder Base" if isinstance(assistant, ClockTower) else "Home Village"
                )
                boost_completed = True

        # Start taskbar flashing on new completions; otherwise advance its pulse.
        if timer_completed or boost_completed:
            self._completion_flash_phase = True
            self._completion_flash_elapsed_ms = 0
            self.windows_notification.flash_taskbar_until_foreground()
        elif self._has_unnoticed_notifications():
            pulse_elapsed_ms = (
                self._completion_flash_elapsed_ms + elapsed_milliseconds
            )
            elapsed_pulse_seconds, self._completion_flash_elapsed_ms = divmod(
                pulse_elapsed_ms, MILLISECONDS_PER_SECOND
            )
            if elapsed_pulse_seconds % 2 == 1:
                self._completion_flash_phase = not self._completion_flash_phase
        else:
            self._completion_flash_elapsed_ms = 0

        # Render assistant and potion rows once after the model catch-up.
        for (
            item_id,
            assistant,
            _account,
            assistant_name,
            _eligible,
        ) in overview._assistant_items:
            overview.tree.item(
                item_id,
                text=overview.timer_view.assistant_label(
                    assistant_name, assistant
                ),
                values=overview.timer_view.assistant_values(assistant),
                tags=self.assistant_tags(item_id),
            )

        for account in overview.accounts:
            for potion, potion_name in (
                (account.builder_potion, "Builder Potion"),
                (account.builder_bite, "Builder Bite"),
                (account.lab_potion, "Lab Potion"),
                (account.study_soup, "Study Soup"),
                (account.pet_potion, "Pet Potion"),
            ):
                if potion.active_duration == 0 or not potion.active_status:
                    overview.timer_view.remove_potion_row(potion)
                else:
                    overview.timer_view.refresh_potion_row(potion, potion_name)

        # Refresh timer and summary rows, then schedule the next callback.
        self.refresh_display(
            self._timer_ids_for_refresh(completed_timer_ids)
        )
        self._schedule_next_tick(self._last_tick_time_ns)

    def _timer_ids_for_refresh(
        self, forced_timer_ids: Optional[set[str]] = None
    ) -> set[str]:
        overview = self.overview
        if not overview.settings.low_power_mode:
            return {timer_id for timer_id, _ in overview._timer_items}

        phase = self._low_power_refresh_phase
        self._low_power_refresh_phase = (
            phase + 1
        ) % self.LOW_POWER_REFRESH_PHASES
        timer_ids = set(forced_timer_ids or ())
        long_timer_index = 0
        for timer_id, timer in overview._timer_items:
            if timer.actual_time_left <= self.LOW_POWER_TIMER_THRESHOLD_SECONDS:
                timer_ids.add(timer_id)
            else:
                if long_timer_index % self.LOW_POWER_REFRESH_PHASES == phase:
                    timer_ids.add(timer_id)
                long_timer_index += 1
        return timer_ids

    # Schedule the next callback so its start stays about one second after this
    # tick began; a longer tick is followed immediately by the next callback.
    def _schedule_next_tick(self, tick_started_at_ns: int) -> None:
        elapsed_ms = (
            time.monotonic_ns() - tick_started_at_ns
        ) // self.NANOSECONDS_PER_MILLISECOND
        self.overview.after(max(0, 1000 - elapsed_ms), self.tick)

    # Refresh the timer, assistant, potion, clock-tower, summary, and overall
    # displays. timer_ids is an optional set[str] of timer row IDs; returns None.
    def refresh_display(self, timer_ids: Optional[set[str]] = None) -> None:
        tree_state = self._capture_tree_state()
        self.refresh_timer_end_times(timer_ids)
        for item_id, assistant, *_ in self.overview._assistant_items:
            self.overview.tree.item(
                item_id,
                values=self.overview.timer_view.assistant_values(assistant),
                tags=self.assistant_tags(item_id),
            )
        for account in self.overview.accounts:
            for potion, potion_name in (
                (account.builder_potion, "Builder Potion"),
                (account.builder_bite, "Builder Bite"),
                (account.lab_potion, "Lab Potion"),
                (account.study_soup, "Study Soup"),
                (account.pet_potion, "Pet Potion"),
            ):
                self.overview.timer_view.refresh_potion_row(potion, potion_name)
            self.overview.timer_view.refresh_clock_tower_cooldown_row(
                account.clock_tower
            )
        self.refresh_collapsed_summaries(timer_ids)
        self.update_summary()
        self._restore_tree_state(tree_state)

    # Capture each Tk tree item's open state; takes no input and returns
    # dict[str, bool], mapping item IDs to whether each row is expanded.
    def _capture_tree_state(self) -> dict[str, bool]:
        tree = self.overview.tree
        state: dict[str, bool] = {}
        pending = list(tree.get_children())
        while pending:
            item_id = pending.pop()
            state[item_id] = bool(tree.item(item_id, "open"))
            pending.extend(tree.get_children(item_id))
        return state

    # Restore open states from state: dict[str, bool], updating only existing
    # Tk item IDs; returns None.
    def _restore_tree_state(self, state: dict[str, bool]) -> None:
        tree = self.overview.tree
        for item_id, is_open in state.items():
            if tree.exists(item_id):
                tree.item(item_id, open=is_open)

    # Recalculate timer end times and redraw timer rows. timer_ids is an
    # optional set[str] of row IDs to refresh; returns None.
    def refresh_timer_end_times(
        self, timer_ids: Optional[set[str]] = None
    ) -> None:
        overview = self.overview
        all_timer_ids = {timer_item[0] for timer_item in overview._timer_items}
        ended_ids = {
            timer_id
            for timer_id, timer in overview._timer_items
            if timer.actual_time_left == 0
        }
        had_unnoticed_notifications = self._has_unnoticed_notifications()
        self._unnoticed_timer_ids.intersection_update(all_timer_ids & ended_ids)
        timer_by_id = dict(overview._timer_items)
        self._unnoticed_timer_ids = {
            timer_id
            for timer_id in self._unnoticed_timer_ids
            if overview.is_timer_section_tracked(timer_by_id[timer_id])
        }
        assistant_ids = {item_id for item_id, *_ in overview._assistant_items}
        self._unnoticed_boost_ids.intersection_update(assistant_ids)
        self._unnoticed_boost_ids = {
            item_id
            for item_id in self._unnoticed_boost_ids
            if overview.is_tree_item_section_tracked(item_id)
            and not self._clock_tower_tracking_disabled_for_row(item_id)
        }
        if (
            had_unnoticed_notifications
            and not self._has_unnoticed_notifications()
        ):
            self.windows_notification.stop_taskbar_flash()
        summary_ids = {summary_item[0] for summary_item in overview._summary_items}
        self._summary_base_tags = {
            item_id: tags
            for item_id, tags in self._summary_base_tags.items()
            if item_id in summary_ids
        }
        for timer_id, timer in overview._timer_items:
            if timer_ids is not None and timer_id not in timer_ids:
                continue
            seconds_until_done = timer.actual_time_left
            end_time = datetime.fromtimestamp(
                time.time() + seconds_until_done
            )
            overview._end_times[timer_id] = end_time
            tags = overview.timer_view.timer_tags(seconds_until_done)
            if timer_id in self._unnoticed_timer_ids:
                phase = "on" if self._completion_flash_phase else "off"
                tags = (f"timer_complete_flash_{phase}",)
            overview.tree.item(
                timer_id,
                image=overview.timer_view.timer_image(timer),
                values=overview.timer_view.timer_values(
                    timer, end_time, seconds_until_done
                ),
                tags=tags,
            )
        if overview.test_mode and timer_ids is not None:
            for timer_id, timer in overview._timer_items:
                if timer_id not in timer_ids:
                    overview.tree.set(
                        timer_id,
                        "end_at_diff_ms",
                        overview.timer_view.timer_end_diff_ms(timer),
                    )

    # Check whether any timer or boost completion remains unnoticed; takes no
    # input and returns bool.
    def _has_unnoticed_notifications(self) -> bool:
        return bool(self._unnoticed_timer_ids or self._unnoticed_boost_ids)

    # Select the Tk tag tuple for an assistant row. item_id is a str and the
    # result is Tuple[str, ...].
    def assistant_tags(self, item_id: str) -> Tuple[str, ...]:
        if item_id in self._unnoticed_boost_ids:
            phase = "on" if self._completion_flash_phase else "off"
            return (f"apprentice_flash_{phase}",)
        assistant = next(
            assistant
            for row_id, assistant, *_ in self.overview._assistant_items
            if row_id == item_id
        )
        tracking_seconds = self.tracking_seconds(assistant)
        if (
            self.overview.settings.track_boosts
            and self.is_trackable_boost(assistant)
            and not (
                isinstance(assistant, ClockTower)
                and self._clock_tower_tracking_disabled_for_row(item_id)
            )
            and tracking_seconds > 0
        ):
            tracking_tags = tuple(
                tag.replace("timer_", "apprentice_", 1)
                for tag in self.overview.timer_view.timer_tags(tracking_seconds)
            )
            if tracking_tags:
                return tracking_tags
        return ("apprentice",)

    # Static: return an Assistant or ClockTower object's remaining duration in
    # seconds. assistant is Any and the result is int.
    @staticmethod
    def tracking_seconds(assistant: Any) -> int:
        if isinstance(assistant, ClockTower):
            return assistant.recharge_cooldown
        return assistant.active_duration

    # Static: report whether an Assistant object is trackable as a boost.
    # assistant is Any and the result is bool.
    @staticmethod
    def is_trackable_boost(assistant: Any) -> bool:
        if isinstance(assistant, (BuilderApprentice, LabAssistant)):
            return not assistant.active_status and not assistant.assigned
        return True

    # Synchronize an Account's Timer objects with an Assistant, potion, or
    # Helper. recalculate is an optional bool; mutates timers and returns None.
    def sync_helper_timers(
        self, account: Account, helper: Helper, recalculate: bool = False
    ) -> None:
        for timer in account.timers:
            is_ongoing = any(
                existing is helper for existing in timer.ongoing_helpers
            )
            if isinstance(helper, Assistant):
                assigned = helper.assigned and helper.assigned_timer is timer
                active = assigned and helper.active_status
                should_recalculate = recalculate and (
                    assigned
                    or timer.assigned_assistant is helper
                    or is_ongoing
                )
            else:
                assigned = False
                if isinstance(helper, BuilderPotion):
                    affects_timer = (
                        timer.village == "Home Village"
                        and timer.category == "Building"
                    )
                elif isinstance(helper, BuilderBite):
                    affects_timer = (
                        timer.village == "Home Village"
                        and timer.category == "Building"
                    )
                elif isinstance(helper, LabPotion):
                    affects_timer = (
                        timer.village == "Home Village"
                        and timer.category == "Lab"
                    )
                elif isinstance(helper, StudySoup):
                    affects_timer = (
                        timer.village == "Home Village"
                        and timer.category in ("Lab", "Pet")
                    )
                elif isinstance(helper, PetPotion):
                    affects_timer = (
                        timer.village == "Home Village"
                        and timer.category == "Pet"
                    )
                else:
                    affects_timer = timer.village == "Builder Base"
                active = affects_timer and helper.active_status
                should_recalculate = recalculate and (
                    affects_timer and (active or is_ongoing)
                )
            timer.sync_helper(
                helper,
                assigned=assigned,
                active=active,
                recalculate=should_recalculate,
            )

    # Handle a Tk tree toggle event; _event is a tk.Event and returns None.
    def on_tree_toggle(self, _event: tk.Event) -> None:
        self.overview.after_idle(self.refresh_collapsed_summaries)

    # Handle a Tk tree click event. event is tk.Event and identifies completed
    # timer or boost rows to acknowledge; returns None.
    def on_tree_click(self, event: tk.Event) -> None:
        item_id = self.overview.tree.identify_row(event.y)
        if item_id in self._unnoticed_timer_ids:
            self._notice_completed_row(item_id)
        elif item_id in self._unnoticed_boost_ids:
            self._notice_boost_row(item_id)

    # Acknowledge a completed timer row by item_id: str, stop flashing if all
    # notices are clear, refresh, and return None.
    def _notice_completed_row(self, item_id: str) -> None:
        if item_id not in self._unnoticed_timer_ids:
            return

        self._unnoticed_timer_ids.remove(item_id)
        if not self._has_unnoticed_notifications():
            self.windows_notification.stop_taskbar_flash()
        self.refresh_display()

    # Acknowledge a completed boost row by item_id: str, stop flashing if all
    # notices are clear, refresh, and return None.
    def _notice_boost_row(self, item_id: str) -> None:
        if item_id not in self._unnoticed_boost_ids:
            return

        self._unnoticed_boost_ids.remove(item_id)
        if not self._has_unnoticed_notifications():
            self.windows_notification.stop_taskbar_flash()
        self.refresh_display()

    # Refresh collapsed account or section summaries. timer_ids is an optional
    # set[str] of timer row IDs to limit work; returns None.
    def refresh_collapsed_summaries(
        self, timer_ids: Optional[set[str]] = None
    ) -> None:
        overview = self.overview
        timer_row_ids = {
            id(timer): timer_id for timer_id, timer in overview._timer_items
        }
        for item_id, label, timers in overview._summary_items:
            is_open = overview.tree.item(item_id, "open")
            visible_timers = overview.global_features.visible_timers(timers)
            visible_timers = [
                timer
                for timer in visible_timers
                if overview.is_timer_section_tracked(timer)
            ]
            boost_rows = self._boost_rows_for_summary(item_id)
            unnoticed_boost_ids = boost_rows & self._unnoticed_boost_ids
            if not is_open and (visible_timers or boost_rows):
                shortest_timer = min(
                    visible_timers, key=lambda timer: timer.actual_time_left
                ) if visible_timers else None
                shortest_boost_id = min(
                    boost_rows,
                    key=lambda boost_id: next(
                        self.tracking_seconds(assistant)
                        for row_id, assistant, *_ in overview._assistant_items
                        if row_id == boost_id
                    ),
                ) if boost_rows else None
                shortest_timer_seconds = (
                    shortest_timer.actual_time_left
                    if shortest_timer is not None
                    else float("inf")
                )
                shortest_boost_seconds = (
                    next(
                        self.tracking_seconds(assistant)
                        for row_id, assistant, *_ in overview._assistant_items
                        if row_id == shortest_boost_id
                    )
                    if shortest_boost_id is not None
                    else float("inf")
                )
                shortest = (
                    "timer",
                    shortest_timer,
                ) if shortest_timer_seconds <= shortest_boost_seconds else (
                    "boost",
                    shortest_boost_id,
                )
                if (
                    timer_ids is not None
                    and not unnoticed_boost_ids
                    and shortest[0] == "timer"
                    and timer_row_ids.get(id(shortest[1])) not in timer_ids
                ):
                    continue
                visible_timer_ids = {id(timer) for timer in visible_timers}
                unnoticed_ids = {
                    timer_id
                    for timer_id, timer in overview._timer_items
                    if timer_id in self._unnoticed_timer_ids
                    and id(timer) in visible_timer_ids
                }
                unnoticed_count = len(unnoticed_ids) + len(unnoticed_boost_ids)
                summary_label = (
                    f"{label} ({unnoticed_count})" if unnoticed_count else label
                )
                if item_id not in self._summary_base_tags:
                    self._summary_base_tags[item_id] = overview.tree.item(
                        item_id, "tags"
                    )
                if shortest[0] == "boost":
                    boost_id = shortest[1]
                    boost = next(
                        assistant
                        for row_id, assistant, *_ in overview._assistant_items
                        if row_id == boost_id
                    )
                    shortest_seconds = self.tracking_seconds(boost)
                    summary_values = overview.timer_view.cooldown_values(
                        shortest_seconds
                    )
                    summary_tags = overview.timer_view.timer_summary_tags(
                        shortest_seconds
                    )
                    if boost_id in unnoticed_boost_ids:
                        phase = "on" if self._completion_flash_phase else "off"
                        summary_tags = (f"timer_complete_flash_{phase}",)
                elif shortest[1] is None:
                    phase = "on" if self._completion_flash_phase else "off"
                    summary_tags = (f"timer_complete_flash_{phase}",)
                    summary_values = ("", "", "")
                else:
                    shortest_timer = shortest[1]
                    summary_tags = overview.timer_view.timer_summary_tags(
                        shortest_timer.actual_time_left
                    )
                    summary_values = overview.timer_view.timer_values(shortest_timer)
                overview.tree.item(
                    item_id,
                    text=summary_label,
                    values=self._summary_values_with_account_note(
                        item_id, summary_values
                    ),
                    tags=summary_tags,
                )
            elif timer_ids is None or not overview.settings.track_boosts:
                base_tags = self._summary_base_tags.pop(
                    item_id, overview.tree.item(item_id, "tags")
                )
                overview.tree.item(
                    item_id,
                    text=label,
                    values=self._summary_values_with_account_note(
                        item_id, ("", "", "")
                    ),
                    tags=base_tags,
                )

    # Append an account note to summary values. item_id is str and values is
    # Tuple[str, ...]; returns a Tuple[str, ...].
    def _summary_values_with_account_note(
        self, item_id: str, values: Tuple[str, ...]
    ) -> Tuple[str, ...]:
        account = next(
            (
                account
                for account in self.overview.accounts
                if self.overview._account_rows.get(id(account)) == item_id
            ),
            None,
        )
        if account is None:
            return values
        return (*values, account.notes)

    # Find boost rows belonging to summary_id: str and visible under current
    # village/tracking settings; returns set[str].
    def _boost_rows_for_summary(self, summary_id: str) -> set[str]:
        overview = self.overview
        if not overview.settings.track_boosts:
            return set()
        assistant_rows = {
            item_id: assistant
            for item_id, assistant, *_ in overview._assistant_items
        }
        selected_village = overview.global_features.village_filter.get()
        result = set()
        for boost_id, assistant in assistant_rows.items():
            current_id = boost_id
            is_descendant = False
            while current_id:
                current_id = overview.tree.parent(current_id)
                if current_id == summary_id:
                    is_descendant = True
                    break
            if not is_descendant:
                continue
            village = "Builder Base" if isinstance(assistant, ClockTower) else "Home Village"
            if selected_village == "Both" or selected_village == village:
                if (
                    self.is_trackable_boost(assistant)
                    and overview.is_tree_item_section_tracked(boost_id)
                    and not (
                        isinstance(assistant, ClockTower)
                        and self._clock_tower_tracking_disabled_for_row(boost_id)
                    )
                ):
                    result.add(boost_id)
        return result

    # Determine whether the ClockTower row item_id: str has tracking disabled;
    # returns bool.
    def _clock_tower_tracking_disabled_for_row(self, item_id: str) -> bool:
        assistant = next(
            (
                assistant
                for row_id, assistant, *_ in self.overview._assistant_items
                if row_id == item_id
            ),
            None,
        )
        return isinstance(assistant, ClockTower) and not (
            self.overview.is_tree_item_section_tracked(item_id)
        )

    # Update the overview label with running and completed timer counts; takes
    # no input and returns None.
    def update_summary(self) -> None:
        overview = self.overview
        running = sum(timer.value > 0 for _, timer in overview._timer_items)
        completed = len(overview._timer_items) - running
        overview._summary_label.configure(
            text=f"{running} running  ·  {completed} completed"
        )
