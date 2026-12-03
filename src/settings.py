from dataclasses import dataclass
import json
from pathlib import Path
import sys
import tkinter as tk
from tkinter import ttk
<<<<<<< HEAD
<<<<<<< Updated upstream
from typing import Callable, Optional
=======
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
from typing import Any, Callable, Optional, Union


@dataclass(frozen=True)
class AppSettings:
<<<<<<< HEAD
=======
    low_power_mode: bool = False
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
    dark_mode: bool = False
    track_boosts: bool = False
    show_precalculated_durations: bool = True
    show_full_durations: bool = False
<<<<<<< HEAD
    low_power_mode: bool = False
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277


def _default_data_path() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent / "data.json"
    return Path(__file__).resolve().parent / "data.json"


def load_settings(
    file_path: Optional[Union[str, Path]] = None,
) -> AppSettings:
    path = Path(file_path) if file_path is not None else _default_data_path()
    try:
        with path.open("r", encoding="utf-8") as data_file:
            document = json.load(data_file)
    except FileNotFoundError:
        return AppSettings()

    if not isinstance(document, dict):
        return AppSettings()
    settings = document.get("settings")
    if settings is None:
        return AppSettings()
    if not isinstance(settings, dict):
        raise ValueError("The application settings must be an object.")

<<<<<<< HEAD
=======
    low_power_mode = settings.get("low_power_mode", False)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
    dark_mode = settings.get("dark_mode", False)
    track_boosts = settings.get("track_boosts", False)
    show_precalculated_durations = settings.get(
        "show_precalculated_durations", True
    )
    show_full_durations = settings.get("show_full_durations", False)
<<<<<<< HEAD
    low_power_mode = settings.get("low_power_mode", False)
    if (
        not isinstance(dark_mode, bool)
        or not isinstance(track_boosts, bool)
        or not isinstance(show_precalculated_durations, bool)
        or not isinstance(show_full_durations, bool)
        or not isinstance(low_power_mode, bool)
    ):
        raise ValueError("Application settings must be boolean values.")
    return AppSettings(
=======
    if (
        not isinstance(low_power_mode, bool)
        or not isinstance(dark_mode, bool)
        or not isinstance(track_boosts, bool)
        or not isinstance(show_precalculated_durations, bool)
        or not isinstance(show_full_durations, bool)
    ):
        raise ValueError("Application settings must be boolean values.")
    return AppSettings(
        low_power_mode,
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        dark_mode,
        track_boosts,
        show_precalculated_durations,
        show_full_durations,
<<<<<<< HEAD
        low_power_mode,
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
    )


class SettingFeature:
    """Store one boolean setting and notify its owner when it changes."""

    def __init__(
        self,
        enabled: bool,
        application: Any,
    ) -> None:
        self.enabled = enabled
        self.application = application

    def set_enabled(self, enabled: bool) -> None:
        self.enabled = enabled
        self._on_changed()
        self.application.persist_accounts()

    def _on_changed(self) -> None:
        raise NotImplementedError


<<<<<<< HEAD
=======
class LowPowerModeSetting(SettingFeature):
    """Control reduced-frequency timer updates."""

    def _on_changed(self) -> None:
        self.application._updates.refresh_display()


>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
class DarkModeSetting(SettingFeature):
    """Control the application's dark theme."""

    def _on_changed(self) -> None:
        application = self.application
        application.winfo_toplevel().configure(
            background="#24292f" if self.enabled else "#f3f5f9"
        )
        application.timer_view.refresh_theme()
        application.global_features.set_dark_mode(self.enabled)


class TrackBoostsSetting(SettingFeature):
    """Control tracking and notifications for helper boosts."""

    def _on_changed(self) -> None:
        application = self.application
        if not self.enabled:
            application._updates._unnoticed_boost_ids.clear()
            if not application._updates._has_unnoticed_notifications():
                application._updates._stop_taskbar_flash()
        application._updates.refresh_display()


class ShowPrecalculatedDurationsSetting(SettingFeature):
    """Control whether pre-calculated timer durations are shown in the tree."""

    def _on_changed(self) -> None:
        self.application.timer_view.set_show_precalculated_durations(self.enabled)


class ShowFullDurationsSetting(SettingFeature):
    """Control whether timer durations include all time units."""

    def _on_changed(self) -> None:
        self.application._updates.refresh_display()


<<<<<<< HEAD
class LowPowerModeSetting(SettingFeature):
    """Reduce redraw frequency for long-running timer rows."""

    def _on_changed(self) -> None:
        self.application._updates.refresh_display()


=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
class ApplicationSettings:
    """Own the application's independent setting features."""

    def __init__(
        self,
        values: AppSettings,
        application: Any,
    ) -> None:
<<<<<<< HEAD
=======
        self._low_power_mode = LowPowerModeSetting(
            values.low_power_mode, application
        )
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        self._dark_mode = DarkModeSetting(values.dark_mode, application)
        self._track_boosts = TrackBoostsSetting(
            values.track_boosts, application
        )
        self._show_precalculated_durations = ShowPrecalculatedDurationsSetting(
            values.show_precalculated_durations, application
        )
        self._show_full_durations = ShowFullDurationsSetting(
            values.show_full_durations, application
        )
<<<<<<< HEAD
        self._low_power_mode = LowPowerModeSetting(
            values.low_power_mode, application
        )
=======

    @property
    def low_power_mode(self) -> bool:
        return self._low_power_mode.enabled
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    @property
    def dark_mode(self) -> bool:
        return self._dark_mode.enabled

    @property
    def track_boosts(self) -> bool:
        return self._track_boosts.enabled

    @property
    def show_precalculated_durations(self) -> bool:
        return self._show_precalculated_durations.enabled

    @property
    def show_full_durations(self) -> bool:
        return self._show_full_durations.enabled

<<<<<<< HEAD
    @property
    def low_power_mode(self) -> bool:
        return self._low_power_mode.enabled
=======
    def set_low_power_mode(self, enabled: bool) -> None:
        self._low_power_mode.set_enabled(enabled)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    def set_dark_mode(self, enabled: bool) -> None:
        self._dark_mode.set_enabled(enabled)

    def set_track_boosts(self, enabled: bool) -> None:
        self._track_boosts.set_enabled(enabled)

    def set_show_precalculated_durations(self, enabled: bool) -> None:
        self._show_precalculated_durations.set_enabled(enabled)

    def set_show_full_durations(self, enabled: bool) -> None:
        self._show_full_durations.set_enabled(enabled)

<<<<<<< HEAD
    def set_low_power_mode(self, enabled: bool) -> None:
        self._low_power_mode.set_enabled(enabled)

    def as_data(self) -> AppSettings:
        return AppSettings(
=======
    def as_data(self) -> AppSettings:
        return AppSettings(
            self.low_power_mode,
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            self.dark_mode,
            self.track_boosts,
            self.show_precalculated_durations,
            self.show_full_durations,
<<<<<<< HEAD
            self.low_power_mode,
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        )

    def open_dialog(self, master: tk.Misc) -> None:
        SettingsDialog(
            master,
<<<<<<< HEAD
=======
            low_power_mode=self.low_power_mode,
            on_low_power_mode_changed=self.set_low_power_mode,
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            dark_mode=self.dark_mode,
            on_dark_mode_changed=self.set_dark_mode,
            track_boosts=self.track_boosts,
            on_track_boosts_changed=self.set_track_boosts,
            show_precalculated_durations=self.show_precalculated_durations,
            on_show_precalculated_durations_changed=(
                self.set_show_precalculated_durations
            ),
            show_full_durations=self.show_full_durations,
            on_show_full_durations_changed=self.set_show_full_durations,
<<<<<<< HEAD
            low_power_mode=self.low_power_mode,
            on_low_power_mode_changed=self.set_low_power_mode,
        )
>>>>>>> Stashed changes
=======
        )
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277


class _ToggleSwitch(tk.Canvas):
    def __init__(self, master: tk.Misc, variable: tk.BooleanVar) -> None:
        background = ttk.Style(master).lookup("TFrame", "background")
        super().__init__(
            master,
            width=44,
            height=26,
            background=background or "SystemButtonFace",
            borderwidth=0,
            highlightthickness=0,
            takefocus=True,
            cursor="hand2",
        )
        self.variable = variable
        self.variable.trace_add("write", self._draw)
        self.bind("<Button-1>", self._toggle)
        self.bind("<space>", self._toggle)
        self.bind("<Return>", self._toggle)
        self.bind("<FocusIn>", self._draw)
        self.bind("<FocusOut>", self._draw)
        self._draw()

    def _toggle(self, _event: Optional[tk.Event] = None) -> str:
        self.focus_set()
        self.variable.set(not self.variable.get())
        return "break"

    def _draw(self, *_args: str) -> None:
        self.delete("all")
        enabled = self.variable.get()
        track_color = "#2563eb" if enabled else "#94a3b8"
        self.create_rectangle(
            12, 2, 32, 22, fill=track_color, outline=track_color
        )
        self.create_oval(2, 2, 22, 22, fill=track_color, outline=track_color)
        self.create_oval(22, 2, 42, 22, fill=track_color, outline=track_color)
        knob_x = 24 if enabled else 4
        self.create_oval(knob_x, 4, knob_x + 16, 20, fill="#ffffff", outline="")
        if self.focus_get() is self:
            self.create_rectangle(0, 0, 43, 25, outline="#1d4ed8", width=1)


class SettingsDialog(tk.Toplevel):
    """Dialog for application settings."""

    def __init__(
        self,
        master: tk.Misc,
<<<<<<< Updated upstream
=======
        dark_mode: bool = False,
        on_dark_mode_changed: Optional[Callable[[bool], None]] = None,
        track_boosts: bool = False,
        on_track_boosts_changed: Optional[Callable[[bool], None]] = None,
        show_precalculated_durations: bool = True,
        on_show_precalculated_durations_changed: Optional[
            Callable[[bool], None]
        ] = None,
        show_full_durations: bool = False,
        on_show_full_durations_changed: Optional[Callable[[bool], None]] = None,
>>>>>>> Stashed changes
        low_power_mode: bool = False,
        on_low_power_mode_changed: Optional[Callable[[bool], None]] = None,
        dark_mode: bool = False,
        on_dark_mode_changed: Optional[Callable[[bool], None]] = None,
        track_boosts: bool = False,
        on_track_boosts_changed: Optional[Callable[[bool], None]] = None,
        show_precalculated_durations: bool = True,
        on_show_precalculated_durations_changed: Optional[
            Callable[[bool], None]
        ] = None,
        show_full_durations: bool = False,
        on_show_full_durations_changed: Optional[Callable[[bool], None]] = None,
    ) -> None:
        super().__init__(master)
        self.title("Settings")
        self.transient(master.winfo_toplevel())
        self.resizable(False, False)
        self.bind("<Escape>", lambda _event: self.destroy())

        content = ttk.Frame(self, padding=18, style="Settings.TFrame")
        content.grid(row=0, column=0, sticky="nsew")
<<<<<<< HEAD
<<<<<<< Updated upstream
        ttk.Label(content, text="Low-power Mode").grid(
=======
        ttk.Label(content, text="Low-power Mode", style="Settings.TLabel").grid(
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            row=0, column=0, sticky="w", padx=(0, 16)
=======
        ttk.Label(content, text="Dark Mode", style="Settings.TLabel").grid(
            row=0, column=0, sticky="w", padx=(0, 16), pady=(12, 0)
        )
        self.dark_mode_var = tk.BooleanVar(self, value=dark_mode)
        self._dark_mode_switch = _ToggleSwitch(content, self.dark_mode_var)
        self._dark_mode_switch.grid(row=0, column=1, pady=(12, 0))
        self._on_dark_mode_changed_callback = on_dark_mode_changed
        self.dark_mode_var.trace_add("write", self._on_dark_mode_changed)

        ttk.Label(content, text="Track Boosts", style="Settings.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 16), pady=(12, 0)
        )
        self.track_boosts_var = tk.BooleanVar(self, value=track_boosts)
        if on_track_boosts_changed is not None:
            self.track_boosts_var.trace_add(
                "write",
                lambda *_args: on_track_boosts_changed(
                    self.track_boosts_var.get()
                ),
            )
        self._track_boosts_switch = _ToggleSwitch(content, self.track_boosts_var)
        self._track_boosts_switch.grid(row=1, column=1, pady=(12, 0))

        ttk.Label(
            content,
            text="Show Pre-calculated Durations",
            style="Settings.TLabel",
        ).grid(row=2, column=0, sticky="w", padx=(0, 16), pady=(12, 0))
        self.show_precalculated_durations_var = tk.BooleanVar(
            self, value=show_precalculated_durations
        )
        if on_show_precalculated_durations_changed is not None:
            self.show_precalculated_durations_var.trace_add(
                "write",
                lambda *_args: on_show_precalculated_durations_changed(
                    self.show_precalculated_durations_var.get()
                ),
            )
        self._show_precalculated_durations_switch = _ToggleSwitch(
            content, self.show_precalculated_durations_var
        )
        self._show_precalculated_durations_switch.grid(
            row=2, column=1, pady=(12, 0)
        )

        ttk.Label(
            content, text="Show Full Durations", style="Settings.TLabel"
        ).grid(row=3, column=0, sticky="w", padx=(0, 16), pady=(12, 0))
        self.show_full_durations_var = tk.BooleanVar(
            self, value=show_full_durations
        )
        if on_show_full_durations_changed is not None:
            self.show_full_durations_var.trace_add(
                "write",
                lambda *_args: on_show_full_durations_changed(
                    self.show_full_durations_var.get()
                ),
            )
        self._show_full_durations_switch = _ToggleSwitch(
            content, self.show_full_durations_var
        )
        self._show_full_durations_switch.grid(row=3, column=1, pady=(12, 0))

        ttk.Label(content, text="Low-power Mode", style="Settings.TLabel").grid(
            row=4, column=0, sticky="w", padx=(0, 16), pady=(12, 0)
>>>>>>> Stashed changes
        )
        self.low_power_mode_var = tk.BooleanVar(self, value=low_power_mode)
        if on_low_power_mode_changed is not None:
            self.low_power_mode_var.trace_add(
                "write",
                lambda *_args: on_low_power_mode_changed(
                    self.low_power_mode_var.get()
                ),
            )
<<<<<<< HEAD
<<<<<<< Updated upstream
        _ToggleSwitch(content, self.low_power_mode_var).grid(row=0, column=1)

        self.geometry("320x180")
=======
        self._low_power_mode_switch = _ToggleSwitch(
            content, self.low_power_mode_var
        )
        self._low_power_mode_switch.grid(row=4, column=1, pady=(12, 0))
        self._on_dark_mode_changed()

        self.geometry("360x300")
>>>>>>> Stashed changes
=======
        self._low_power_mode_switch = _ToggleSwitch(
            content, self.low_power_mode_var
        )
        self._low_power_mode_switch.grid(row=0, column=1)

        ttk.Label(content, text="Dark Mode", style="Settings.TLabel").grid(
            row=1, column=0, sticky="w", padx=(0, 16), pady=(12, 0)
        )
        self.dark_mode_var = tk.BooleanVar(self, value=dark_mode)
        self._dark_mode_switch = _ToggleSwitch(content, self.dark_mode_var)
        self._dark_mode_switch.grid(row=1, column=1, pady=(12, 0))
        self._on_dark_mode_changed_callback = on_dark_mode_changed
        self.dark_mode_var.trace_add("write", self._on_dark_mode_changed)

        ttk.Label(content, text="Track Boosts", style="Settings.TLabel").grid(
            row=2, column=0, sticky="w", padx=(0, 16), pady=(12, 0)
        )
        self.track_boosts_var = tk.BooleanVar(self, value=track_boosts)
        if on_track_boosts_changed is not None:
            self.track_boosts_var.trace_add(
                "write",
                lambda *_args: on_track_boosts_changed(
                    self.track_boosts_var.get()
                ),
            )
        self._track_boosts_switch = _ToggleSwitch(content, self.track_boosts_var)
        self._track_boosts_switch.grid(row=2, column=1, pady=(12, 0))

        ttk.Label(
            content,
            text="Show Pre-calculated Durations",
            style="Settings.TLabel",
        ).grid(row=3, column=0, sticky="w", padx=(0, 16), pady=(12, 0))
        self.show_precalculated_durations_var = tk.BooleanVar(
            self, value=show_precalculated_durations
        )
        if on_show_precalculated_durations_changed is not None:
            self.show_precalculated_durations_var.trace_add(
                "write",
                lambda *_args: on_show_precalculated_durations_changed(
                    self.show_precalculated_durations_var.get()
                ),
            )
        self._show_precalculated_durations_switch = _ToggleSwitch(
            content, self.show_precalculated_durations_var
        )
        self._show_precalculated_durations_switch.grid(
            row=3, column=1, pady=(12, 0)
        )

        ttk.Label(
            content, text="Show Full Durations", style="Settings.TLabel"
        ).grid(row=4, column=0, sticky="w", padx=(0, 16), pady=(12, 0))
        self.show_full_durations_var = tk.BooleanVar(
            self, value=show_full_durations
        )
        if on_show_full_durations_changed is not None:
            self.show_full_durations_var.trace_add(
                "write",
                lambda *_args: on_show_full_durations_changed(
                    self.show_full_durations_var.get()
                ),
            )
        self._show_full_durations_switch = _ToggleSwitch(
            content, self.show_full_durations_var
        )
        self._show_full_durations_switch.grid(row=4, column=1, pady=(12, 0))
        self._on_dark_mode_changed()

        self.geometry("360x300")
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        self.update_idletasks()
        x = master.winfo_rootx() + (master.winfo_width() - self.winfo_width()) // 2
        y = master.winfo_rooty() + (master.winfo_height() - self.winfo_height()) // 2
        self.geometry(f"+{x}+{y}")
<<<<<<< HEAD
<<<<<<< Updated upstream
        self.grab_set()
=======
=======
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        self.grab_set()

    def _on_dark_mode_changed(self, *_args: str) -> None:
        enabled = self.dark_mode_var.get()
        background = "#24292f" if enabled else "#f3f5f9"
        self.configure(background=background)
<<<<<<< HEAD
=======
        self._low_power_mode_switch.configure(background=background)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
        self._dark_mode_switch.configure(background=background)
        self._track_boosts_switch.configure(background=background)
        self._show_precalculated_durations_switch.configure(
            background=background
        )
        self._show_full_durations_switch.configure(background=background)
<<<<<<< HEAD
        self._low_power_mode_switch.configure(background=background)
        callback = self._on_dark_mode_changed_callback
        if callback is not None:
            callback(enabled)
>>>>>>> Stashed changes
=======
        callback = self._on_dark_mode_changed_callback
        if callback is not None:
            callback(enabled)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
