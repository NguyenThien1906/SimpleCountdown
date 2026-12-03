from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Any, List

from settings import ApplicationSettings


class GlobalFeatures(ttk.Frame):
    """Provide tree collapse and village filter controls."""

    def __init__(
        self,
        master: tk.Misc,
        app: Any,
        settings: ApplicationSettings,
        collapse_level: str = "None",
        village_filter: str = "Both",
    ) -> None:
        super().__init__(master, style="App.TFrame")
        self.app = app
        self.settings = settings
        if collapse_level not in TreeCollapseControl.LEVELS:
            raise ValueError(f"Unknown collapse level: {collapse_level!r}")
        if village_filter not in VillageFilterControl.FILTERS:
            raise ValueError(f"Unknown village filter: {village_filter!r}")
        self.collapse_level = tk.StringVar(self, value=collapse_level)
        self.village_filter = tk.StringVar(self, value=village_filter)

        ttk.Label(self, text="Collapse:", style="Summary.TLabel").pack(
            side="left", padx=(0, 8)
        )
        collapse_menu = ttk.Menubutton(
            self,
            textvariable=self.collapse_level,
            width=15,
            style="App.TMenubutton",
        )
        collapse_options = tk.Menu(collapse_menu, tearoff=False)
        collapse_options.add_command(
            label="None",
            command=lambda: self._select_collapse_level("None"),
        )
        collapse_options.add_separator()
        for level in ("Account Group", "Account", "Village", "Upgrade Type"):
            collapse_options.add_command(
                label=level,
                command=lambda selected=level: self._select_collapse_level(
                    selected
                ),
            )
        collapse_menu.configure(menu=collapse_options)
        collapse_menu.pack(side="left")

        self._collapse_control = TreeCollapseControl(app)
        ttk.Label(self, text="Village:", style="Summary.TLabel").pack(
            side="left", padx=(16, 8)
        )
        village_menu = ttk.Menubutton(
            self,
            textvariable=self.village_filter,
            width=15,
            style="App.TMenubutton",
        )
        village_options = tk.Menu(village_menu, tearoff=False)
        village_options.add_command(
            label="Both",
            command=lambda: self._select_village("Both"),
        )
        village_options.add_separator()
        for village in ("Home Village", "Builder Base"):
            village_options.add_command(
                label=village,
                command=lambda selected=village: self._select_village(selected),
            )
        village_menu.configure(menu=village_options)
        village_menu.pack(side="left")
        self._village_filter_control = VillageFilterControl(app)
        self._reset_button_frame = ttk.Frame(self, style="App.TFrame")
        self._reset_button_frame.pack(side="left", padx=(16, 8))
        self._reset_button = ttk.Button(
            self._reset_button_frame,
            text="Reset Filters",
            command=self.reset_filters,
            style="App.TButton",
        )
        self._reset_button.pack()
        self._completion_dot = tk.Canvas(
            self._reset_button_frame,
            width=12,
            height=12,
            background="#f3f5f9",
            borderwidth=0,
            highlightthickness=0,
        )
        self._completion_dot.create_oval(
            2, 2, 10, 10, fill="#dc2626", outline="#ffffff", width=1
        )
        self._completion_notification_pending = False
        self._completion_dot.place(
            relx=1.0, rely=0.0, x=2, y=-2, anchor="ne"
        )
        self._completion_dot.place_forget()
        self._settings_button = ttk.Button(
            self,
            text="⚙",
            width=3,
            command=self._open_settings,
            style="App.TButton",
        )
        self._settings_button.pack(side="right")

    def _open_settings(self) -> None:
        self.settings.open_dialog(self.winfo_toplevel())

    def set_dark_mode(self, enabled: bool) -> None:
        self._completion_dot.configure(
            background="#24292f" if enabled else "#f3f5f9"
        )

    def reset_filters(self) -> None:
        self.collapse_level.set("None")
        self.village_filter.set("Both")
        self._clear_completion_notification()
        self._village_filter_control.show_village(self.village_filter.get())
        self._collapse_control.collapse_to_level(self.collapse_level.get())
        self.app._updates.refresh_display()

    def _select_collapse_level(self, level: str) -> None:
        self.collapse_level.set(level)
        self._collapse_control.collapse_to_level(self.collapse_level.get())
        self.app._updates.refresh_display()

    def _select_village(self, village: str) -> None:
        self.village_filter.set(village)
        if village == "Both":
            self._clear_completion_notification()
        self._village_filter_control.show_village(self.village_filter.get())
        self.app._updates.refresh_display()

    def apply_village_filter(self) -> None:
        self._village_filter_control.show_village(self.village_filter.get())
        if self.village_filter.get() == "Both":
            self._clear_completion_notification()
        self._collapse_control.collapse_to_level(self.collapse_level.get())
        self.app._updates.refresh_display()

    def notify_timer_completed(self, timer: Any) -> None:
        selected_village = self.village_filter.get()
        if selected_village != "Both" and timer.village != selected_village:
            self._completion_notification_pending = True
            self._completion_dot.place(
                relx=1.0, rely=0.0, x=2, y=-2, anchor="ne"
            )

    def notify_boost_completed(self, village: str) -> None:
        selected_village = self.village_filter.get()
        if selected_village != "Both" and village != selected_village:
            self._completion_notification_pending = True
            self._completion_dot.place(
                relx=1.0, rely=0.0, x=2, y=-2, anchor="ne"
            )

    def _clear_completion_notification(self) -> None:
        self._completion_notification_pending = False
        self._completion_dot.place_forget()

    def visible_timers(self, timers: List[Any]) -> List[Any]:
        return self._village_filter_control.visible_timers(
            timers, self.village_filter.get()
        )


class TreeCollapseControl:
    """Collapse account-tree rows to a selected hierarchy level."""

    LEVELS = ("None", "Account Group", "Account", "Village", "Upgrade Type")

    def __init__(self, app: Any) -> None:
        self.app = app

    def collapse_to_level(self, level: str) -> None:
        if level not in self.LEVELS:
            raise ValueError(f"Unknown collapse level: {level!r}")

        for account in self.app.accounts:
            account_id = self.app._account_rows.get(id(account))
            if account_id is None:
                continue
            self.app.tree.item(account_id, open=level not in ("Account Group", "Account"))
            for village_id in self.app.tree.get_children(account_id):
                self.app.tree.item(
                    village_id, open=level in ("None", "Upgrade Type")
                )
                if level in ("None", "Upgrade Type"):
                    for category_id in self.app.tree.get_children(village_id):
                        if category_id in self.app._timer_list_categories:
                            self.app.tree.item(category_id, open=level == "None")
        for group_id in self.app._group_rows.values():
            self.app.tree.item(group_id, open=level != "Account Group")


class VillageFilterControl:
    """Show one village's tree rows or both villages."""

    VILLAGES = ("Home Village", "Builder Base")
    FILTERS = (*VILLAGES, "Both")

    def __init__(self, app: Any) -> None:
        self.app = app

    def show_village(self, village: str) -> None:
        if village not in self.FILTERS:
            raise ValueError(f"Unknown village filter: {village!r}")

        for account in self.app.accounts:
            account_key = id(account)
            account_id = self.app._account_rows.get(account_key)
            if account_id is None:
                continue
            for index, village_name in enumerate(self.VILLAGES):
                village_id = self.app._village_rows.get(
                    (account_key, village_name)
                )
                if village_id is None:
                    continue
                should_show = village == "Both" or village == village_name
                is_attached = village_id in self.app.tree.get_children(account_id)
                if should_show:
                    self.app.tree.move(village_id, account_id, index)
                elif is_attached:
                    self.app.tree.detach(village_id)

    def visible_timers(self, timers: List[Any], village: str) -> List[Any]:
        if village not in self.FILTERS:
            raise ValueError(f"Unknown village filter: {village!r}")
        if village == "Both":
            return list(timers)
        return [timer for timer in timers if timer.village == village]
