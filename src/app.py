from __future__ import annotations

import argparse
from datetime import datetime, timedelta
<<<<<<< HEAD
<<<<<<< Updated upstream
=======
import math
from pathlib import Path
import sys
import time
>>>>>>> Stashed changes
=======
from pathlib import Path
import sys
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
import tkinter as tk
from tkinter import messagebox, ttk
from typing import Any, List, Optional, Tuple

from behaviors import TimerMouseControls, TimerUpdateController
from assets import Account, ClockTower, Helper, Timer
from data import (
    load_accounts,
    load_accounts_from_records,
    save_accounts,
)
from data_translation import extract_timers_from_json
from global_features import GlobalFeatures
from settings import ApplicationSettings, load_settings
from timer_behavior import BuilderBaseControl, HomeVillageControl


def _tier_color(
    phase_index: int, phase_count: int, base: str, target: str
) -> str:
    """Blend each timer tier evenly from the theme base color to red."""
    urgency = phase_index / (phase_count - 1)
    base_rgb = tuple(int(base[index : index + 2], 16) for index in (1, 3, 5))
    target_rgb = tuple(int(target[index : index + 2], 16) for index in (1, 3, 5))
    blended = [
        round(start + (end - start) * urgency)
        for start, end in zip(base_rgb, target_rgb)
    ]
    return "#" + "".join(f"{channel:02x}" for channel in blended)


class TimerTreeView(ttk.Frame):
    """Render timer, helper, and summary rows in the account tree."""

    def __init__(self, master: tk.Misc, app: TimerApp) -> None:
        """Create the tree view and initialize its widgets, images, styles, and tags.
        Inputs are the Tk parent widget and owning TimerApp; this returns None and
        stores the configured Treeview for later timer, helper, and summary updates.
        """
        super().__init__(master, style="Surface.TFrame", padding=1)
        self.app = app
        self._configure_styles()
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self,
<<<<<<< HEAD
<<<<<<< Updated upstream
            columns=("actual_time_left", "remaining", "ends_at", "resources"),
=======
            columns=("actual_time_left", "remaining", "ends_at", "note"),
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            show="tree headings",
            style="Timers.Treeview",
        )
        self._assigned_timer_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._unassigned_timer_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._row_indent_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._draw_assigned_timer_icon()
        self.tree.heading("#0", text="ACCOUNT / TIMER", anchor="w")
        self.tree.heading("actual_time_left", text="ACTUAL DURATION", anchor="e")
        self.tree.heading("remaining", text="DURATION", anchor="e")
        self.tree.heading("ends_at", text="ENDS AT", anchor="e")
        self.tree.heading("note", text="NOTE", anchor="w")
        self.tree.column(
            "#0", anchor="w", width=200, minwidth=100, stretch=True
        )
        self.tree.column("actual_time_left", anchor="e", width=145, stretch=False)
<<<<<<< HEAD
        self.tree.column("remaining", anchor="e", width=150, stretch=False)
        self.tree.column("ends_at", anchor="w", width=125, stretch=False)
        self.tree.column("resources", anchor="w", width=110, stretch=False)
=======
            columns=(
                ("actual_time_left", "remaining", "ends_at", "note")
                + (("end_at_diff_ms",) if app.test_mode else ())
            ),
            show="tree headings",
            style="Timers.Treeview",
        )
        self._assigned_timer_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._unassigned_timer_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._row_indent_image = tk.PhotoImage(
            master=self.tree, width=16, height=16
        )
        self._draw_assigned_timer_icon()

        # tree design
        self.tree.heading("#0", text="ACCOUNT / TIMER", anchor="w")
        self.tree.heading("actual_time_left", text="ACTUAL DURATION", anchor="e")
        self.tree.heading("remaining", text="DURATION", anchor="e")
        self.tree.heading("ends_at", text="ENDS AT", anchor="e")
        self.tree.heading("note", text="NOTE", anchor="w")
        if app.test_mode:
            self.tree.heading("end_at_diff_ms", text="END DIFF (ms)", anchor="e")

        # tree columns
        self.tree.column("#0", anchor="w", width=200, minwidth=100, stretch=True)
        self.tree.column("actual_time_left", anchor="e", width=145, stretch=False)
        self.tree.column("remaining", anchor="e", width=115, stretch=False)
        self.tree.column("ends_at", anchor="e", width=115, stretch=False)
        self.tree.column("note", anchor="w", width=180, minwidth=80, stretch=True)
        if app.test_mode:
            self.tree.column("end_at_diff_ms", anchor="e", width=155, stretch=False)

        # tree scrollbar & set objects to the grid
=======
        self.tree.column("remaining", anchor="e", width=115, stretch=False)
        self.tree.column("ends_at", anchor="e", width=115, stretch=False)
        self.tree.column("note", anchor="w", width=180, minwidth=80, stretch=True)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.grid(row=0, column=0, sticky="nsew")
        scrollbar.grid(row=0, column=1, sticky="ns")
        self._configure_tags()

    def _draw_assigned_timer_icon(self) -> None:
<<<<<<< HEAD
        """Draw the blue pixel icon used for timers currently assigned to an assistant.
        This method takes no arguments, mutates the cached PhotoImage, and returns None.
        """
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        color = "#2563eb"
        for x in range(2, 10):
            for y in range(6, 8):
                self._assigned_timer_image.put(color, to=(x, y))
        for step in range(5):
            x = 8 + step
            for thickness in (0, 1):
                self._assigned_timer_image.put(
                    color, to=(x, 3 + step + thickness)
                )
                self._assigned_timer_image.put(
                    color, to=(x, 11 - step - thickness)
                )

    def timer_image(self, timer: Timer) -> tk.PhotoImage:
<<<<<<< HEAD
        """Choose the assigned or unassigned image for the supplied timer instance.
        The input is a Timer; the output is the matching cached tk.PhotoImage based
        on whether any account assistant references that exact timer object.
        """
        for account in self.app.accounts:
            for assistant in filter(
                None, (account.builder_apprentice, account.lab_assistant)
=======
        for account in self.app.accounts:
            for assistant in (
                account.builder_apprentice,
                account.lab_assistant,
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            ):
                if assistant.assigned and assistant.assigned_timer is timer:
                    return self._assigned_timer_image
        return self._unassigned_timer_image

    def _configure_styles(self) -> None:
<<<<<<< HEAD
        """Configure shared ttk styles using the application's current light/dark theme.
        This method takes no arguments, updates widget appearance globally, and returns None.
        """
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        style = ttk.Style(self)
        if "clam" in style.theme_names() and style.theme_use() != "clam":
            style.theme_use("clam")

        dark_mode = self.app.settings.dark_mode
        app_background = "#24292f" if dark_mode else "#f3f5f9"
        surface_background = "#2d333b" if dark_mode else "#ffffff"
        foreground = "#f0f3f6" if dark_mode else "#1c2538"
        muted_foreground = "#c2c8d0" if dark_mode else "#69758a"
        control_background = "#3b424a" if dark_mode else "#ffffff"
        control_active_background = "#454d56" if dark_mode else "#f0f2f7"
        style.configure("App.TFrame", background=app_background)
        style.configure("Surface.TFrame", background=surface_background)
        style.configure("Settings.TFrame", background=app_background)
        style.configure(
            "App.TButton",
            background=control_background,
            foreground=foreground,
        )
        style.configure(
            "App.TMenubutton",
            background=control_background,
            foreground=foreground,
        )
        style.map(
            "App.TButton",
            background=[
                ("active", control_active_background),
                ("pressed", control_active_background),
            ],
            foreground=[("disabled", muted_foreground)],
        )
        style.map(
            "App.TMenubutton",
            background=[
                ("active", control_active_background),
                ("pressed", control_active_background),
            ],
        )
        style.configure(
            "Settings.TLabel",
            background=app_background,
            foreground=foreground,
        )
        style.configure(
            "Title.TLabel",
            background=app_background,
            foreground=foreground,
            font=("Segoe UI", 20, "bold"),
        )
        style.configure(
            "Subtitle.TLabel",
            background=app_background,
            foreground=muted_foreground,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Summary.TLabel",
            background=app_background,
            foreground=muted_foreground,
            font=("Segoe UI", 9),
        )
        style.configure(
            "Timers.Treeview",
            background=surface_background,
            fieldbackground=surface_background,
            foreground="#f0f3f6" if dark_mode else "#364158",
            font=("Segoe UI", 10),
            rowheight=34,
            borderwidth=0,
        )
        style.configure(
            "Timers.Treeview.Heading",
            background="#3b424a" if dark_mode else "#f7f8fb",
            foreground="#d0d7de" if dark_mode else "#7a8497",
            font=("Segoe UI", 8, "bold"),
            padding=(12, 10),
            relief="flat",
        )
        style.map(
            "Timers.Treeview",
            background=[("selected", "#4b5563" if dark_mode else "#e7ebfa")],
            foreground=[("selected", "#ffffff" if dark_mode else "#26365f")],
        )
        style.map(
            "Timers.Treeview.Heading",
            background=[
                ("active", "#454d56" if dark_mode else "#f0f2f7")
            ],
        )

    def _configure_tags(self) -> None:
<<<<<<< HEAD
        """Configure Treeview tags for accounts, helpers, urgency levels, and summaries.
        This method takes no arguments, derives colors from the current theme, and returns None
        after updating the tree's row fonts, foregrounds, and backgrounds.
        """
        dark_mode = self.app.settings.dark_mode
        default_foreground = "#f0f3f6" if dark_mode else "#34405c"
        muted_foreground = "#d0d7de" if dark_mode else "#69758a"
>>>>>>> Stashed changes
=======
        dark_mode = self.app.settings.dark_mode
        default_foreground = "#f0f3f6" if dark_mode else "#34405c"
        muted_foreground = "#d0d7de" if dark_mode else "#69758a"
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        self.tree.tag_configure(
            "account", font=("Segoe UI", 10, "bold"), foreground=default_foreground
        )
        self.tree.tag_configure(
            "group", font=("Segoe UI", 10, "bold"), foreground="#7c3aed"
        )
        self.tree.tag_configure(
            "category", font=("Segoe UI", 9, "bold"), foreground=muted_foreground
        )
        self.tree.tag_configure(
            "section_disabled",
            font=("Segoe UI", 9, "bold"),
            foreground="#ffffff",
            background="#000000",
        )
        self.tree.tag_configure(
            "apprentice",
            font=("Segoe UI", 9, "bold"),
            foreground="#d0d7de" if dark_mode else "#4d5b78",
        )
        timer_base = "#2d333b" if dark_mode else "#ffffff"
        timer_target = "#dc2626"
        timer_phase_count = 7
        timer_backgrounds = tuple(
            _tier_color(phase, timer_phase_count, timer_base, timer_target)
            for phase in range(1, timer_phase_count)
        )
        timer_foregrounds = (
            ("#ffffff",) * 5
            if dark_mode
            else ("#34405c", "#34405c", "#34405c", "#7f1d1d", "#ffffff")
        )
        for tag, background, foreground in zip(
            (
                "timer_under_24h",
                "timer_under_6h",
                "timer_under_1h",
                "timer_under_15m",
                "timer_under_5m",
            ),
            timer_backgrounds,
            timer_foregrounds,
        ):
            self.tree.tag_configure(
                tag,
                foreground=foreground,
                background=background,
            )
            self.tree.tag_configure(
                tag.replace("timer_", "apprentice_", 1),
                font=("Segoe UI", 9, "bold"),
                foreground=foreground,
                background=background,
            )
        self.tree.tag_configure(
            "timer_complete", foreground="#ffffff", background="#dc2626"
        )
        self.tree.tag_configure(
            "timer_complete_flash_on",
            foreground="#ffffff",
            background="#991b1b",
        )
        self.tree.tag_configure(
            "timer_complete_flash_off",
            foreground="#713f12",
            background="#fef08a",
        )
        self.tree.tag_configure(
            "apprentice_flash_on",
            font=("Segoe UI", 9, "bold"),
            foreground="#ffffff",
            background="#991b1b",
        )
        self.tree.tag_configure(
            "apprentice_flash_off",
            font=("Segoe UI", 9, "bold"),
            foreground="#713f12",
            background="#fef08a",
        )
        summary_backgrounds = timer_backgrounds
        for tag, background, foreground in zip(
            (
                "timer_summary_under_24h",
                "timer_summary_under_6h",
                "timer_summary_under_1h",
                "timer_summary_under_15m",
                "timer_summary_under_5m",
            ),
            summary_backgrounds,
            timer_foregrounds,
        ):
            self.tree.tag_configure(
                tag,
                font=("Segoe UI", 9, "bold"),
                foreground=foreground,
                background=background,
            )
        self.tree.tag_configure(
            "timer_summary_complete",
            font=("Segoe UI", 9, "bold"),
            foreground="#ffffff",
            background="#b91c1c",
        )

<<<<<<< HEAD
<<<<<<< Updated upstream
    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
=======
    def refresh_theme(self) -> None:
        self._configure_styles()
        self._configure_tags()
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    def set_show_precalculated_durations(self, visible: bool) -> None:
        display_columns = (
            ("actual_time_left", "remaining", "ends_at", "note")
            if visible
            else ("actual_time_left", "ends_at", "note")
        )
<<<<<<< HEAD
=======
    def refresh_theme(self) -> None:
        """Reapply widget styles and row tags after the application's theme changes.
        This method takes no arguments, refreshes both style registries in place, and returns None.
        """
        self._configure_styles()
        self._configure_tags()

    def set_show_precalculated_durations(self, visible: bool) -> None:
        """Show or hide the pre-calculated duration column in the timer tree.
        The input is a visibility flag; the method updates displayed columns and returns None.
        """
        display_columns = (
            ("actual_time_left", "remaining", "ends_at", "note")
            if visible
            else ("actual_time_left", "ends_at", "note")
        )
        if self.app.test_mode:
            display_columns += ("end_at_diff_ms",)
        self.tree.configure(displaycolumns=display_columns)
>>>>>>> Stashed changes
=======
        self.tree.configure(displaycolumns=display_columns)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    def add_timer_row(self, parent_id: str, timer: Timer) -> None:
        """Insert a timer row beneath the given parent and register it for updates.
        Inputs are a Treeview parent ID and Timer; the method computes display values, tags,
        and end time, stores update metadata, and returns None.
        """
        app = self.app
        seconds_until_done = timer.actual_time_left
        end_time = datetime.fromtimestamp(timer.actual_end_at)
        timer_id = self.tree.insert(
            parent_id,
            "end",
            text=timer.name,
            image=self.timer_image(timer),
            values=self.timer_values(timer, end_time, seconds_until_done),
            tags=self.timer_tags(seconds_until_done),
        )
        app._timer_items.append((timer_id, timer))
        app._end_times[timer_id] = end_time

    @staticmethod
    def timer_tags(seconds_until_done: float) -> Tuple[str, ...]:
        """Map remaining seconds to the timer urgency tag used for row coloring.
        The input is a duration with millisecond precision; the output is a one-tag tuple for
        urgency/completion, or an empty tuple when more than 24 hours remain.
        """
        if seconds_until_done <= 0:
            return ("timer_complete",)
        if seconds_until_done <= 5 * 60:
            return ("timer_under_5m",)
        if seconds_until_done <= 15 * 60:
            return ("timer_under_15m",)
        if seconds_until_done <= 60 * 60:
            return ("timer_under_1h",)
        if seconds_until_done <= 6 * 60 * 60:
            return ("timer_under_6h",)
        if seconds_until_done <= 24 * 60 * 60:
            return ("timer_under_24h",)
        return ()

    @staticmethod
    def timer_summary_tags(seconds_until_done: int) -> Tuple[str, ...]:
        """Convert a timer urgency tag into its summary-row equivalent.
        The input is remaining seconds; the output is an adapted one-tag tuple, or an empty
        tuple when the timer has no urgency tag.
        """
        timer_tag = TimerTreeView.timer_tags(seconds_until_done)
        if not timer_tag:
            return ()
        return (timer_tag[0].replace("timer_", "timer_summary_", 1),)

    def add_assistant_row(
        self,
        parent_id: str,
        account: Account,
        assistant: Any,
        assistant_name: str,
        assignable_timers: List[Timer],
    ) -> None:
        """Insert an assistant row and retain the data needed for later refreshes.
        Inputs identify the parent, account, assistant, display name, and eligible timers;
        the method inserts and tags the row, registers it with the app, and returns None.
        """
        item_id = self.tree.insert(
            parent_id,
            "end",
            text=self.assistant_label(assistant_name, assistant),
            image=self._row_indent_image,
            values=self.assistant_values(assistant),
            tags=("apprentice",),
        )
        self.app._assistant_items.append(
            (item_id, assistant, account, assistant_name, assignable_timers)
        )
        self.tree.item(item_id, tags=self.app._updates.assistant_tags(item_id))

    def refresh_assistant_row(self, assistant: Any) -> None:
        """Refresh the existing tree row belonging to the supplied assistant object.
        The input is an assistant instance; matching text, cooldown values, and update tags
        are rewritten in place, and the method returns None whether or not a row is found.
        """
        for (
            item_id,
            row_assistant,
            _account,
            assistant_name,
            _eligible,
        ) in self.app._assistant_items:
            if row_assistant is assistant:
                self.tree.item(
                    item_id,
                    text=self.assistant_label(assistant_name, assistant),
                    values=self.assistant_values(assistant),
                    tags=self.app._updates.assistant_tags(item_id),
                )
                break

    def add_potion_row(
        self, parent_id: str, potion: Helper, potion_name: str
    ) -> str:
        """Insert a potion/helper row under the requested parent category.
        Inputs are the parent ID, Helper instance, and display name; the output is the new
        Treeview item ID, which callers can store for subsequent updates or removal.
        """
        item_id = self.tree.insert(
            parent_id,
            0,
            text=self.potion_label(potion, potion_name),
            image=self._row_indent_image,
            values=self.assistant_values(potion),
            tags=("apprentice",),
        )
        return item_id

    def refresh_potion_row(self, potion: Helper, potion_name: str) -> None:
        """Update the label and cooldown values for an already-rendered potion row.
        Inputs are the Helper instance and its display name; the matching row is updated if
        registered, and the method returns None without creating a missing row.
        """
        item_id = self.app._potion_rows.get(id(potion))
        if item_id is not None:
            self.tree.item(
                item_id,
                text=self.potion_label(potion, potion_name),
                values=self.assistant_values(potion),
            )

    def remove_potion_row(self, potion: Helper) -> None:
        """Remove a potion row from both the app's row registry and the Treeview.
        The input is the Helper instance; the method deletes its registered row when present
        and returns None, doing nothing if that potion has no registered row.
        """
        item_id = self.app._potion_rows.pop(id(potion), None)
        if item_id is not None:
            self.tree.delete(item_id)

<<<<<<< HEAD
<<<<<<< Updated upstream
    @staticmethod
    def format_time(seconds: int) -> str:
=======
    def show_clock_tower_cooldown_row(
        self, parent_id: str, clock_tower: ClockTower
    ) -> None:
        """Create or refresh the Clock Tower cooldown row under a parent category.
        Inputs are the parent ID and ClockTower instance; the method registers a new row or
        updates the existing one, then returns None.
        """
=======
    def show_clock_tower_cooldown_row(
        self, parent_id: str, clock_tower: ClockTower
    ) -> None:
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        item_id = self.app._clock_tower_cooldown_rows.get(id(clock_tower))
        if item_id is None:
            item_id = self.tree.insert(
                parent_id,
                0,
                text="Clock Tower cooldown",
                image=self._row_indent_image,
                values=self.cooldown_values(clock_tower.recharge_cooldown),
                tags=self.clock_tower_cooldown_tags(clock_tower),
            )
            self.app._clock_tower_cooldown_rows[id(clock_tower)] = item_id
        else:
            self.refresh_clock_tower_cooldown_row(clock_tower)

    def refresh_clock_tower_cooldown_row(self, clock_tower: ClockTower) -> None:
<<<<<<< HEAD
        """Refresh the cooldown value and urgency tags for an existing Clock Tower row.
        The input is a ClockTower instance; its registered Treeview row is updated when found,
        and the method returns None without creating a missing row.
        """
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        item_id = self.app._clock_tower_cooldown_rows.get(id(clock_tower))
        if item_id is None:
            return
        self.tree.item(
            item_id,
            values=self.cooldown_values(clock_tower.recharge_cooldown),
            tags=self.clock_tower_cooldown_tags(clock_tower),
        )

    def clock_tower_cooldown_tags(
        self, clock_tower: ClockTower
    ) -> Tuple[str, ...]:
<<<<<<< HEAD
        """Determine the display tags for a Clock Tower cooldown row.
        The input is a ClockTower; the output is an apprentice-style urgency tag tuple, or
        the default apprentice tag when boost tracking is disabled or not applicable.
        """
        if (
            not self.app.settings.track_boosts
            or self.clock_tower_tracking_disabled(clock_tower)
        ):
=======
        if not self.app.settings.track_boosts:
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            return ("apprentice",)
        return tuple(
            tag.replace("timer_", "apprentice_", 1)
            for tag in self.timer_tags(clock_tower.recharge_cooldown)
        ) or ("apprentice",)

<<<<<<< HEAD
    def clock_tower_tracking_disabled(self, clock_tower: ClockTower) -> bool:
        """Check whether the Clock Tower's account has an explicit tracking timer.
        The input is a ClockTower instance; the output is True when its account contains the
        matching Builder Base building timer, otherwise False.
        """
        account = next(
            (account for account in self.app.accounts if account.clock_tower is clock_tower),
            None,
        )
        return account is not None and any(
            timer.name.strip().casefold() == "clock tower"
            and timer.village == "Builder Base"
            and timer.category == "Building"
            for timer in account.timers
        )

    def cooldown_values(self, seconds: float) -> Tuple[str, str, str]:
        """Build Treeview column values for a cooldown duration in seconds.
        The input is a duration with millisecond precision; the output contains a formatted
        duration, an empty pre-calculated field, and an end time when the cooldown is active.
        """
=======
    def cooldown_values(self, seconds: int) -> Tuple[str, str, str]:
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        ends_at = ""
        if seconds > 0:
            ends_at = self.format_end_at(
                datetime.now() + timedelta(seconds=seconds)
            )
        return self.format_time(seconds), "", ends_at

<<<<<<< HEAD
    def format_time(self, seconds: float) -> str:
        """Format a duration according to the user's full-duration display preference.
        The input is a number of seconds; the output is a compact days/hours/minutes string
        or a full `days:hours:minutes:seconds` string when configured.
        """
        seconds = max(0, math.ceil(seconds))
>>>>>>> Stashed changes
=======
    def format_time(self, seconds: int) -> str:
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        days, remainder = divmod(seconds, 24 * 60 * 60)
        hours, remainder = divmod(remainder, 60 * 60)
        minutes, seconds = divmod(remainder, 60)
        if self.app.settings.show_full_durations:
            return f"{days}:{hours:02}:{minutes:02}:{seconds:02}"
        if days:
            return f"{days}d{hours:02}h"
        if hours:
            return f"{hours:02}h{minutes:02}m"
        return f"{minutes:02}m{seconds:02}s"

    @staticmethod
    def format_end_at(end_time: datetime) -> str:
        """Format an absolute end datetime for display in the tree's end-time column.
        The input is a datetime; the output is a localized-style `DD/MM HH:MM` string.
        """
        return end_time.strftime("%d/%m %H:%M")

    def timer_values(
        self,
        timer: Timer,
        end_time: Optional[datetime] = None,
<<<<<<< Updated upstream
        actual_time_left: Optional[int] = None,
<<<<<<< HEAD
    ) -> Tuple[str, str, str, str]:
=======
        actual_time_left: Optional[float] = None,
    ) -> Tuple[str, ...]:
        """Build the displayed actual duration, configured duration, and end-time values.
        Inputs are a Timer plus optional end datetime and remaining seconds; test mode appends
        the signed end-time difference in milliseconds.
        """
>>>>>>> Stashed changes
=======
    ) -> Tuple[str, str, str]:
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        if actual_time_left is None:
            actual_time_left = timer.actual_time_left
        if end_time is None:
            end_time = datetime.fromtimestamp(timer.actual_end_at)
        values = (
            self.format_time(actual_time_left),
            self.format_time(timer.value),
            self.format_end_at(end_time),
        )
        if not self.app.test_mode:
            return values

        return (
            *values,
            "",
            self.timer_end_diff_ms(timer, actual_time_left),
        )

    @staticmethod
    def timer_end_diff_ms(
        timer: Timer, actual_time_left: Optional[float] = None
    ) -> str:
        if actual_time_left is None:
            actual_time_left = timer.actual_time_left
        predicted_end_ns = (
            time.time_ns() + round(actual_time_left * 1_000_000_000)
        )
        actual_end_ns = round(timer.actual_end_at * 1_000_000_000)
        difference_ms = (predicted_end_ns - actual_end_ns) / 1_000_000
        return f"{difference_ms:.3f}"

    @staticmethod
    def assistant_label(assistant_name: str, assistant: Any) -> str:
        """Create a status label describing an assistant's state and multiplier.
        Inputs are the assistant's name and assistant-like object; the output includes active
        status, assignment status when applicable, and a normalized multiplier such as `2x`.
        """
        status = "Active" if assistant.active_status else "Inactive"
        multiplier = (
            str(int(assistant.multiplier))
            if assistant.multiplier == int(assistant.multiplier)
            else str(assistant.multiplier)
        )
        if isinstance(assistant, ClockTower):
            return f"{assistant_name} ({status}, {multiplier}x)"
        assignment = "Assigned" if assistant.assigned else "Unassigned"
        return f"{assistant_name} ({status}, {assignment}, {multiplier}x)"

    @staticmethod
    def potion_label(potion: Helper, potion_name: str) -> str:
        """Create the display label for a potion/helper and its current status.
        Inputs are a Helper and its name; the output is a concise label containing active state
        and multiplier, such as `Builder Potion (Active, 1.5x)`.
        """
        status = "Active" if potion.active_status else "Inactive"
        return f"{potion_name} ({status}, {potion.multiplier}x)"

<<<<<<< HEAD
<<<<<<< Updated upstream
    def assistant_values(self, assistant: Any) -> Tuple[str, str, str, str]:
        return (
            "",
            self.format_time(assistant.cooldown),
            "",
            "",
        )
=======
    def assistant_values(self, assistant: Any) -> Tuple[str, str, str]:
        """Return Treeview column values representing an assistant's cooldown.
        The input is an assistant-like object with a cooldown value; the output is the same
        three-string tuple produced by cooldown_values, including an optional end time.
        """
        return self.cooldown_values(assistant.active_duration)
>>>>>>> Stashed changes
=======
    def assistant_values(self, assistant: Any) -> Tuple[str, str, str]:
        return self.cooldown_values(assistant.cooldown)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277


class TimerApp(ttk.Frame):
    """App displays timers and stuff from each account."""

    def __init__(
        self,
        master: tk.Misc,
        accounts: Optional[List[Account]] = None,
        test_mode: bool = False,
        **kwargs: Any,
    ) -> None:
        super().__init__(master, **kwargs)
        self.test_mode = test_mode
        self.accounts = load_accounts() if accounts is None else accounts
        self._save_error_shown = False
        self._save_after_id: Optional[str] = None
        self._account_rows: dict[int, str] = {}
        self._group_rows: dict[str, str] = {}
        self._group_summary_timers: dict[str, List[Timer]] = {}
        self._timer_items: List[Tuple[str, Timer]] = []
        self._summary_items: List[Tuple[str, str, List[Timer]]] = []
        self._end_times: dict[str, datetime] = {}
        self._assistant_items: List[Tuple[str, Any, Account, str, List[Timer]]] = []
        self._building_category_accounts: dict[str, Account] = {}
        self._lab_category_accounts: dict[str, Account] = {}
        self._pet_category_accounts: dict[str, Account] = {}
        self._timer_list_categories: dict[str, Tuple[Account, str, str]] = {}
        self._village_rows: dict[Tuple[int, str], str] = {}
        self._potion_rows: dict[int, str] = {}
        self._clock_tower_cooldown_rows: dict[int, str] = {}
        self._updates = TimerUpdateController(self)
        self._mouse_controls = TimerMouseControls(self)
        self.settings = ApplicationSettings(load_settings(), self)

        # app configuration
        self.configure(style="App.TFrame", padding=(24, 20)) # overall frame design
        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # content layout
        self.global_features = GlobalFeatures(self, self, settings=self.settings)
        self.global_features.grid(row=0, column=0, sticky="ew", pady=(0, 8))

        self.timer_view = TimerTreeView(self, self)
        self.timer_view.grid(row=1, column=0, sticky="nsew")
        self.tree = self.timer_view.tree
        self.timer_view.set_show_precalculated_durations(
            self.settings.show_precalculated_durations
        )
        self.settings.set_dark_mode(self.settings.dark_mode)

        footer = ttk.Frame(self, style="App.TFrame")
        footer.grid(row=2, column=0, sticky="ew", pady=(12, 0))
        self._summary_label = ttk.Label(footer, style="Summary.TLabel")
        self._summary_label.pack(side="left")

        # content view
        self._populate()
        self.tree.bind("<<TreeviewOpen>>", self._updates.on_tree_toggle)
        self.tree.bind("<<TreeviewClose>>", self._updates.on_tree_toggle)
        self.tree.bind("<Button-3>", self._mouse_controls.show_context_menu) # right click
        self.tree.bind("<Button-1>", self._updates.on_tree_click, add="+")
        self.tree.bind("<Button-1>", self._mouse_controls.on_left_click, add="+") # left click
        self.bind_all("<Button-1>", self._on_application_click, add="+")
        self.winfo_toplevel().bind(
            "<FocusOut>", self._on_application_focus_out, add="+"
        )
        self._updates.update_summary()
        self.after(1000, self._updates.tick)
        self._schedule_periodic_save()

    def persist_accounts(self) -> None:
        try:
            save_accounts(
                self.accounts,
                settings=self.settings.as_data(),
            )
        except OSError as error:
            if not self._save_error_shown:
                messagebox.showerror(
                    "Unable to save timers",
                    f"The timer data could not be saved:\n{error}",
                    parent=self.winfo_toplevel(),
                )
                self._save_error_shown = True
        else:
            self._save_error_shown = False

    def _schedule_periodic_save(self) -> None:
        self._save_after_id = self.after(10_000, self._periodic_save)

    def _periodic_save(self) -> None:
        self._save_after_id = None
        self.persist_accounts()
        self._schedule_periodic_save()

    def close(self) -> None:
        if self._save_after_id is not None:
            self.after_cancel(self._save_after_id)
            self._save_after_id = None
        self.persist_accounts()
        self.winfo_toplevel().destroy()

    def _on_application_click(self, event: tk.Event) -> None:
        if event.widget is not self.tree:
            self._clear_tree_selection()

    def _on_application_focus_out(self, _event: tk.Event) -> None:
        self.after_idle(self._clear_selection_if_focus_left_application)

    def _clear_selection_if_focus_left_application(self) -> None:
        focused_widget = self.focus_get()
        if (
            focused_widget is None
            or focused_widget.winfo_toplevel() is not self.winfo_toplevel()
        ):
            self._clear_tree_selection()

    def _clear_tree_selection(self) -> None:
        selection = self.tree.selection()
        if selection:
            self.tree.selection_remove(*selection)

    def _populate(self) -> None:
        for account in self.accounts:
            self._populate_account(account)
        self._updates.refresh_collapsed_summaries()

    def _ensure_group_row(self, group: str) -> str:
        group_id = self._group_rows.get(group)
        if group_id is not None:
            return group_id
        group_timers: List[Timer] = []
        group_id = self.tree.insert(
            "", "end", text=group, open=True, tags=("group",)
        )
        self._group_rows[group] = group_id
        self._group_summary_timers[group] = group_timers
        self._summary_items.append((group_id, group, group_timers))
        return group_id

    def _account_parent(self, account: Account) -> str:
        return self._ensure_group_row(account.group) if account.group else ""

    def is_timer_section_tracked(self, timer: Timer) -> bool:
        account = next(
            account
            for account in self.accounts
            if any(account_timer is timer for account_timer in account.timers)
        )
        return account.section_tracking.get(
            timer.village, True
        ) and account.section_tracking.get(
            f"{timer.village}/{timer.category}", True
        )

    def set_section_tracking(
        self,
        account: Account,
        village: str,
        category: Optional[str],
        tracked: bool,
    ) -> None:
        key = village if category is None else f"{village}/{category}"
        account.section_tracking[key] = tracked

    def section_tags(
        self, account: Account, village: str, category: Optional[str] = None
    ) -> Tuple[str, ...]:
        return (
            ("category",)
            if self.is_section_tracked(account, village, category)
            else ("section_disabled",)
        )

    def is_tree_item_section_tracked(self, item_id: str) -> bool:
        category = self._timer_list_categories.get(item_id)
        if category is not None:
            account, village, category_name = category
            return self.is_section_tracked(account, village, category_name)

        for (account_id, village), village_id in self._village_rows.items():
            if village_id != item_id:
                continue
            account = next(account for account in self.accounts if id(account) == account_id)
            return self.is_section_tracked(account, village, None)

        parent_id = self.tree.parent(item_id)
        while parent_id:
            if parent_id in self._timer_list_categories or any(
                village_id == parent_id for village_id in self._village_rows.values()
            ):
                return self.is_tree_item_section_tracked(parent_id)
            parent_id = self.tree.parent(parent_id)
        return True

    def is_section_tracked(
        self, account: Account, village: str, category: Optional[str]
    ) -> bool:
        village_tracked = account.section_tracking.get(village, True)
        category_tracked = (
            True
            if category is None
            else account.section_tracking.get(f"{village}/{category}", True)
        )
        return village_tracked and category_tracked

    def _populate_account(self, account: Account) -> None:
        for helper in filter(
            None,
            (
                account.builder_apprentice,
            account.lab_assistant,
            account.clock_tower,
            account.builder_potion,
            account.builder_bite,
            account.lab_potion,
            account.study_soup,
            account.pet_potion,
            ),
        ):
            self._updates.sync_helper_timers(account, helper)
        for timer in account.timers:
            timer.recalculate_actual_time_left()
        parent_id = self._account_parent(account)
        if account.group:
            self._group_summary_timers[account.group].extend(account.timers)
        account_id = self.tree.insert(
            parent_id,
            "end",
            text=account.name,
            values=("", "", "", account.notes),
            open=True,
            tags=("account",),
        )
        self._account_rows[id(account)] = account_id
        self._summary_items.append((account_id, account.name, account.timers))
        home_village_id = HomeVillageControl().populate(self, account, account_id)
        self._village_rows[(id(account), "Home Village")] = home_village_id
        builder_base_id = BuilderBaseControl().populate(self, account, account_id)
        self._village_rows[(id(account), "Builder Base")] = builder_base_id
        for (
            category_id,
            category_account,
        ) in self._building_category_accounts.items():
            if category_account is account:
                for boost, boost_name in (
                    (account.builder_potion, "Builder Potion"),
                    (account.builder_bite, "Builder Bite"),
                ):
                    if boost.active_status:
                        self._mouse_controls.potions.show_potion_row(
                            boost, category_id, boost_name
                        )
        for (
            category_id,
            category_account,
        ) in self._lab_category_accounts.items():
            if category_account is account:
                for boost, boost_name in (
                    (account.lab_potion, "Lab Potion"),
                    (account.study_soup, "Study Soup"),
                ):
                    if boost.active_status:
                        self._mouse_controls.potions.show_potion_row(
                            boost, category_id, boost_name
                        )
        for (
            category_id,
            category_account,
        ) in self._pet_category_accounts.items():
            if category_account is account and account.pet_potion.active_status:
                self._mouse_controls.potions.show_potion_row(
                    account.pet_potion, category_id, "Pet Potion"
                )
        self.global_features.apply_village_filter()
        self._updates.refresh_collapsed_summaries()

    def add_account(self, name: str) -> Account:
        account = Account(name=name)
        self.accounts.append(account)
        self._populate_account(account)
        self._updates.update_summary()
        return account

    def set_account_group(self, account: Account, group: Optional[str]) -> None:
        normalized_group = group.strip() if group is not None else None
        if normalized_group == "":
            normalized_group = None
        old_group = account.group
        if old_group == normalized_group:
            return
        account_id = self._account_rows[id(account)]
        account_is_open = bool(self.tree.item(account_id, "open"))
        account.group = normalized_group
        if old_group:
            old_timers = self._group_summary_timers.get(old_group)
            if old_timers is not None:
                account_timer_ids = {id(timer) for timer in account.timers}
                old_timers[:] = [
                    timer for timer in old_timers if id(timer) not in account_timer_ids
                ]
        parent_id = self._account_parent(account)
        if normalized_group:
            self._group_summary_timers[normalized_group].extend(account.timers)
        self.tree.move(account_id, parent_id, "end")
        self.tree.item(account_id, open=account_is_open)
        if old_group:
            old_group_id = self._group_rows.get(old_group)
            if old_group_id is not None and not self.tree.get_children(old_group_id):
                self.tree.delete(old_group_id)
                del self._group_rows[old_group]
                del self._group_summary_timers[old_group]
                self._summary_items = [
                    item for item in self._summary_items if item[0] != old_group_id
                ]
        self._updates.refresh_collapsed_summaries()
        self.persist_accounts()

    def import_account_json(self, account: Account, raw_text: str) -> None:
        record = extract_timers_from_json(raw_text)[0]
        input_tag = record["tag"]
        existing_tag = account.tag
        if (
            not isinstance(input_tag, str)
            or not isinstance(existing_tag, str)
            or input_tag.strip().upper() != existing_tag.strip().upper()
        ):
            matching_account = next(
                (
                    other
                    for other in self.accounts
                    if other is not account
                    and isinstance(other.tag, str)
                    and other.tag.strip().upper() == input_tag.strip().upper()
                ),
                None,
            )
            message = (
                "The input account tag does not match the selected account.\n\n"
                f"Selected account tag: {existing_tag or '(none)'}\n"
                f"Input account tag: {input_tag}\n"
            )
            if matching_account is not None:
                message += (
                    f"\nThe input account tag matches account {matching_account.name}."
                )
            message += "\n\nDo you want to continue?"
            if not messagebox.askyesno(
                "Account tag mismatch",
                message,
                parent=self.winfo_toplevel(),
            ):
                return
        record["name"] = account.name
        record["notes"] = account.notes
        if account.group is not None:
            record["group"] = account.group
        replacement = load_accounts_from_records([record])[0]
        replacement.section_tracking = dict(account.section_tracking)

        account_index = self.accounts.index(account)
        account_id = self._account_rows[id(account)]
        account_is_open = bool(self.tree.item(account_id, "open"))
        tree_state = self._updates._capture_tree_state()
        updated_accounts = list(self.accounts)
        updated_accounts[account_index] = replacement
        save_accounts(
            updated_accounts,
            settings=self.settings.as_data(),
        )

        self.remove_account(account)
        self.accounts.insert(account_index, replacement)
        self._populate_account(replacement)
        replacement_id = self._account_rows[id(replacement)]
        replacement_parent = self._account_parent(replacement)
        grouped_accounts_before = [
            other
            for other in self.accounts[:account_index]
            if other.group == replacement.group
        ]
        replacement_position = len(grouped_accounts_before)
        self.tree.move(replacement_id, replacement_parent, replacement_position)
        self._updates._restore_tree_state(tree_state)
        self.tree.item(replacement_id, open=account_is_open)
        self._updates.update_summary()

    def move_account(self, account: Account, destination: int) -> None:
        current = self.accounts.index(account)
        if not 0 <= destination < len(self.accounts):
            raise IndexError("Account destination is outside the account list.")
        if current == destination:
            return
        self.accounts.pop(current)
        self.accounts.insert(destination, account)
        parent_id = self._account_parent(account)
        sibling_count = len(self.tree.get_children(parent_id))
        sibling_index = min(destination, sibling_count)
        self.tree.move(self._account_rows[id(account)], parent_id, sibling_index)

    def remove_account(self, account: Account) -> None:
        account_id = self._account_rows.pop(id(account))
        account_timer_ids = {id(timer) for timer in account.timers}
        descendant_ids: set[str] = set()
        pending = list(self.tree.get_children(account_id))
        while pending:
            item_id = pending.pop()
            descendant_ids.add(item_id)
            pending.extend(self.tree.get_children(item_id))
        account_village_rows = [
            (village_name, village_id)
            for (account_id_key, village_name), village_id
            in self._village_rows.items()
            if account_id_key == id(account)
        ]
        for village_name, village_id in account_village_rows:
            if village_id not in self.tree.get_children(account_id):
                pending = [village_id]
                while pending:
                    item_id = pending.pop()
                    descendant_ids.add(item_id)
                    pending.extend(self.tree.get_children(item_id))
                self.tree.delete(village_id)
            self._village_rows.pop((id(account), village_name), None)
        descendant_ids.add(account_id)

        self.tree.delete(account_id)
        if account.group:
            group_timers = self._group_summary_timers.get(account.group)
            if group_timers is not None:
                account_timer_ids = {id(timer) for timer in account.timers}
                group_timers[:] = [
                    timer for timer in group_timers if id(timer) not in account_timer_ids
                ]
            group_id = self._group_rows.get(account.group)
            if group_id is not None and not self.tree.get_children(group_id):
                self.tree.delete(group_id)
                del self._group_rows[account.group]
                del self._group_summary_timers[account.group]
                self._summary_items = [
                    item for item in self._summary_items if item[0] != group_id
                ]
        timer_ids = {
            item_id
            for item_id, timer in self._timer_items
            if id(timer) in account_timer_ids
        }
        self._timer_items = [
            (item_id, timer)
            for item_id, timer in self._timer_items
            if id(timer) not in account_timer_ids
        ]
        for timer_id in timer_ids:
            self._end_times.pop(timer_id, None)
        self._assistant_items = [
            item
            for item in self._assistant_items
            if item[2] is not account
        ]
        self._summary_items = [
            item for item in self._summary_items if item[0] not in descendant_ids
        ]
        for category_accounts in (
            self._building_category_accounts,
            self._lab_category_accounts,
            self._pet_category_accounts,
        ):
            for category_id, category_account in list(category_accounts.items()):
                if category_account is account:
                    del category_accounts[category_id]
        for category_id, category in list(self._timer_list_categories.items()):
            if category[0] is account:
                del self._timer_list_categories[category_id]
        for potion in (
            account.builder_potion,
            account.builder_bite,
            account.lab_potion,
            account.study_soup,
            account.pet_potion,
        ):
            self._potion_rows.pop(id(potion), None)
        self._clock_tower_cooldown_rows.pop(id(account.clock_tower), None)
        self.accounts.remove(account)
        self._updates.refresh_collapsed_summaries()
        self._updates.update_summary()

def main() -> None:
    parser = argparse.ArgumentParser(description="Run the account timer app.")
    parser.add_argument(
        "--test",
        action="store_true",
        help="show timer end-time differences in milliseconds",
    )
    args = parser.parse_args()

    root = tk.Tk()
    resource_directory = Path(
        getattr(sys, "_MEIPASS", Path(__file__).parent)
    )
    icon_image = tk.PhotoImage(
        master=root, file=str(resource_directory / "clock_ico.png")
    )
    root.iconphoto(True, icon_image)
    root.title("Account Timers")
    root.geometry("1000x500")
    root.minsize(600, 360)
    root.configure(background="#f3f5f9")

    app = TimerApp(root, test_mode=args.test)
    app.pack(fill="both", expand=True)

    root.protocol("WM_DELETE_WINDOW", app.close)

    root.mainloop()


if __name__ == "__main__":
    main()