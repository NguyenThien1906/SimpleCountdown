from __future__ import annotations

from datetime import datetime
import time
import tkinter as tk
from tkinter import messagebox
from typing import Any, Optional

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
    Timer,
)

from dialogs import (
    AssignTimerDialog,
    AccountListDialog,
    EditAccountNotesDialog,
    EditAssistantDialog,
    JSONInputDialog,
    TimerEditor,
    TimerListDialog,
)

# mouse right-click context menus for the timer overview tree view

class BlankMenu:
    # Initialize the blank-tree context menu and store the overview.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(label="Edit Account List", command=self.edit_account_list)

    # Display the menu at the pointer location.
    def popup(self, event: tk.Event) -> None:
        self.menu.tk_popup(event.x_root, event.y_root)

    # Open the dialog for adding, removing, and configuring accounts.
    def edit_account_list(self) -> None:
        overview = self.overview
        AccountListDialog(
            overview,
            overview.accounts,
            overview.add_account,
            overview.remove_account,
            overview.move_account,
            overview.set_account_group,
        )


class AccountMenu:
    # Initialize account context-menu actions and state.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.account: Optional[Account] = None
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(label="JSON Input", command=self.open_json_input)
        self.menu.add_command(label="Edit Notes", command=self.edit_account_notes)

    # Set the target account and display the menu.
    def popup(self, event: tk.Event, account: Account) -> None:
        self.account = account
        self.menu.tk_popup(event.x_root, event.y_root)

    # Open JSON import for the selected account.
    def open_json_input(self) -> None:
        if self.account is None:
            return
        JSONInputDialog(
            self.overview,
            self.account.name,
            lambda raw_text: self.overview.import_account_json(self.account, raw_text),
        )

    # Open the notes editor and save changes for the selected account.
    def edit_account_notes(self) -> None:
        account = self.account
        if account is None:
            return

        # Apply edited notes to the account and refresh its tree row.
        def save_notes(notes: str) -> None:
            account.notes = notes
            account_id = self.overview._account_rows[id(account)]
            current_values = self.overview.tree.item(account_id, "values")
            self.overview.tree.item(
                account_id, values=(*current_values[:3], account.notes)
            )
            self.overview.persist_accounts()

        EditAccountNotesDialog(
            self.overview,
            account.name,
            account.notes,
            save_notes,
        )


class VillageMenu:
    # Initialize village tracking context-menu actions.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Disable Tracking", command=self.toggle_selected_section_tracking
        )

    # Set the tracking label according to the selected village.
    def configure(self, account: Account, village: str) -> None:
        key = village
        self.menu.entryconfigure(
            "end",
            label=(
                "Disable Tracking"
                if account.section_tracking.get(key, True)
                else "Enable Tracking"
            ),
        )

    # Toggle tracking for the selected village.
    def toggle_selected_section_tracking(self) -> None:
        MouseCtrlUtils.toggle_selected_section_tracking(self.overview)


class BuildingCategoryMenu:
    # Initialize building-category actions and boost controls.
    def __init__(self, overview, potions: "PotionControls") -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Builder Potion", command=potions.activate_builder_potion
        )
        self.menu.add_command(
            label="Builder Bite", command=potions.activate_builder_bite
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Edit Timer List", command=self.edit_selected_timer_list
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Disable Tracking", command=self.toggle_selected_section_tracking
        )

    # Set the tracking label for the building category.
    def configure(self, account: Account) -> None:
        key = "Home Village/Building"
        self.menu.entryconfigure(
            "end",
            label=(
                "Disable Tracking"
                if account.section_tracking.get(key, True)
                else "Enable Tracking"
            ),
        )

    # Open the timer-list editor for the selected building category.
    def edit_selected_timer_list(self) -> None:
        MouseCtrlUtils.edit_selected_timer_list(self.overview)

    # Toggle tracking for the selected building category.
    def toggle_selected_section_tracking(self) -> None:
        MouseCtrlUtils.toggle_selected_section_tracking(self.overview)


class LabMenu:
    # Initialize lab-category actions and boost controls.
    def __init__(self, overview, potions: "PotionControls") -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Lab Potion", command=potions.activate_lab_potion
        )
        self.menu.add_command(
            label="Study Soup", command=potions.activate_study_soup
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Edit Timer List", command=self.edit_selected_timer_list
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Disable Tracking", command=self.toggle_selected_section_tracking
        )

    # Set the tracking label for the selected village lab.
    def configure(self, account: Account, village: str) -> None:
        key = f"{village}/Lab"
        self.menu.entryconfigure(
            "end",
            label=(
                "Disable Tracking"
                if account.section_tracking.get(key, True)
                else "Enable Tracking"
            ),
        )

    # Open the timer-list editor for the selected lab category.
    def edit_selected_timer_list(self) -> None:
        MouseCtrlUtils.edit_selected_timer_list(self.overview)

    # Toggle tracking for the selected lab category.
    def toggle_selected_section_tracking(self) -> None:
        MouseCtrlUtils.toggle_selected_section_tracking(self.overview)


class PetMenu:
    # Initialize pet-category actions and boost controls.
    def __init__(self, overview, potions: "PotionControls") -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Pet Potion", command=potions.activate_pet_potion
        )
        self.menu.add_command(
            label="Study Soup", command=potions.activate_study_soup
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Edit Timer List", command=self.edit_selected_timer_list
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Disable Tracking", command=self.toggle_selected_section_tracking
        )

    # Set the tracking label for the pet category.
    def configure(self, account: Account) -> None:
        key = "Home Village/Pet"
        self.menu.entryconfigure(
            "end",
            label=(
                "Disable Tracking"
                if account.section_tracking.get(key, True)
                else "Enable Tracking"
            ),
        )

    # Open the timer-list editor for the selected pet category.
    def edit_selected_timer_list(self) -> None:
        MouseCtrlUtils.edit_selected_timer_list(self.overview)

    # Toggle tracking for the selected pet category.
    def toggle_selected_section_tracking(self) -> None:
        MouseCtrlUtils.toggle_selected_section_tracking(self.overview)


class BuilderBaseMenu:
    # Initialize Builder Base category context-menu actions.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Edit Timer List", command=self.edit_selected_timer_list
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Disable Tracking", command=self.toggle_selected_section_tracking
        )

    # Set the tracking label for the selected Builder Base category.
    def configure(self, account: Account, village: str, category: str) -> None:
        key = f"{village}/{category}"
        self.menu.entryconfigure(
            "end",
            label=(
                "Disable Tracking"
                if account.section_tracking.get(key, True)
                else "Enable Tracking"
            ),
        )

    # Open the timer-list editor for the selected Builder Base category.
    def edit_selected_timer_list(self) -> None:
        MouseCtrlUtils.edit_selected_timer_list(self.overview)

    # Toggle tracking for the selected Builder Base category.
    def toggle_selected_section_tracking(self) -> None:
        MouseCtrlUtils.toggle_selected_section_tracking(self.overview)


class TimerMenu:
    # Initialize timer-row editing and removal actions.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(label="Edit", command=self.edit_selected_timer)
        self.menu.add_command(label="Remove", command=self.remove_selected_timer)

    # Open the editor for the selected timer.
    def edit_selected_timer(self) -> None:
        MouseCtrlUtils.edit_selected_timer(self.overview)

    # Remove the selected timer after resolving it from the tree.
    def remove_selected_timer(self) -> None:
        MouseCtrlUtils.remove_selected_timer(self.overview)


class ClockTowerMenu:
    # Initialize Clock Tower activation and editing actions.
    def __init__(self, overview, assistants: "TimerMouseControls") -> None:
        self.overview = overview
        self.assistants = assistants
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Activate", command=self.activate_selected_clock_tower
        )
        self.menu.add_command(
            label="Clock Tower Potion",
            command=self.use_clock_tower_potion,
        )
        self.menu.add_separator()
        self.menu.add_command(
            label="Edit",
            command=lambda: MouseCtrlUtils.edit_selected_assistant(overview),
        )

    # Activate the Clock Tower represented by the selected row.
    def activate_selected_clock_tower(self) -> None:
        overview = self.overview
        selection = overview.tree.selection()
        if not selection:
            return
        assistant_row = next(
            (
                row
                for row in overview._assistant_items
                if row[0] == selection[0] and isinstance(row[1], ClockTower)
            ),
            None,
        )
        if assistant_row is not None:
            item_id, clock_tower, account, _name, _eligible = assistant_row
            self.assistants.assistants._activate_clock_tower(
                item_id, clock_tower, account
            )

    # Apply a 30-minute Clock Tower potion boost.
    def use_clock_tower_potion(self) -> None:
        overview = self.overview
        selection = overview.tree.selection()
        if not selection:
            return
        assistant_row = next(
            (
                row
                for row in overview._assistant_items
                if row[0] == selection[0] and isinstance(row[1], ClockTower)
            ),
            None,
        )
        if assistant_row is None:
            return
        _item_id, clock_tower, account, _name, _eligible = assistant_row
        if not clock_tower.available:
            return
        if clock_tower.active_status:
            clock_tower.active_duration += 30 * 60
        else:
            clock_tower.active_status = True
            clock_tower.active_duration = 30 * 60
        overview._updates.sync_helper_timers(account, clock_tower, recalculate=True)
        overview.timer_view.refresh_assistant_row(clock_tower)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()


class AssistantMenu:
    # Initialize regular-assistant editing actions.
    def __init__(self, overview, assistants: "TimerMouseControls") -> None:
        self.overview = overview
        self.menu = tk.Menu(overview, tearoff=False)
        self.menu.add_command(
            label="Edit",
            command=lambda: MouseCtrlUtils.edit_selected_assistant(overview),
        )
        self.menu.add_command(label="Remove")
        self.menu.entryconfigure(1, state="disabled")


class AssistantControls:
    """Handle assistant activation, assignment, and editing."""

    # Store the overview and parent mouse-control coordinator.
    def __init__(self, overview, controls: "TimerMouseControls") -> None:
        self.overview = overview
        self.controls = controls

    # Activate a Clock Tower or assign a timer to a clicked assistant.
    def on_left_click(self, event: tk.Event) -> None:
        overview = self.overview
        item_id = overview.tree.identify_row(event.y)
        assistant_row = next(
            (
                (assistant, account, eligible)
                for row_id, assistant, account, _name, eligible
                in overview._assistant_items
                if row_id == item_id
            ),
            None,
        )
        if assistant_row is None:
            return
        assistant, account, eligible = assistant_row
        if isinstance(assistant, ClockTower):
            if assistant.active_status or assistant.active_duration != 0 or assistant.recharge_cooldown != 0:
                return
            confirmed = messagebox.askyesno(
                "Activate Clock Tower",
                f"Activate Clock Tower for {account.name}?\n"
                f"It will boost all Builder Base timers for "
                f"{assistant.active_cooldown_minutes} minutes.",
                parent=overview.winfo_toplevel(),
            )
            if confirmed:
                self._activate_clock_tower(item_id, assistant, account)
            return
        if assistant.active_status or assistant.active_duration != 0 or assistant.assigned:
            return
        AssignTimerDialog(
            overview,
            eligible,
            lambda timer: self.assign_assistant(assistant, timer),
            assignment_scope=self._assignment_scope(assistant),
        )

    @staticmethod
    # Return the timer-category scope accepted by an assistant.
    def _assignment_scope(assistant: Helper) -> str:
        if isinstance(assistant, ClockTower):
            return "Builder Base / Building or Lab"
        if isinstance(assistant, LabAssistant):
            return "Home Village / Lab"
        return "Home Village / Building"

    # Assign an available assistant to a timer and activate it.
    def assign_assistant(self, assistant: Helper, timer: Timer) -> None:
        overview = self.overview
        if assistant.active_status or assistant.active_duration != 0 or assistant.assigned:
            return
        assistant.assigned_timer = timer
        assistant.assigned = True
        assistant.active_status = True
        assistant.active_duration = assistant.active_cooldown
        assistant_row = next(
            (
                (account, helper)
                for _item_id, helper, account, _name, _eligible
                in overview._assistant_items
                if helper is assistant
            ),
            None,
        )
        if assistant_row is not None:
            overview._updates.sync_helper_timers(*assistant_row)
        overview.timer_view.refresh_assistant_row(assistant)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()

    # Activate a Clock Tower and synchronize affected timers and rows.
    def _activate_clock_tower(
        self, item_id: str, clock_tower: ClockTower, account: Account
    ) -> None:
        if clock_tower.active_status or clock_tower.active_duration != 0 or clock_tower.recharge_cooldown != 0:
            return
        overview = self.overview
        clock_tower.active_status = True
        clock_tower.active_duration = clock_tower.active_cooldown
        clock_tower.recharge_cooldown = (
            clock_tower.cooldown + clock_tower.active_cooldown
        )
        overview.timer_view.show_clock_tower_cooldown_row(
            overview.tree.parent(item_id), clock_tower
        )
        overview._updates.sync_helper_timers(account, clock_tower, recalculate=True)
        overview.timer_view.refresh_assistant_row(clock_tower)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()


class PotionControls:
    """Handle temporary category boosts and their tree rows."""

    # Initialize potion controls with the application overview.
    def __init__(self, overview) -> None:
        self.overview = overview

    # Activate the Builder Potion for the selected building category.
    def activate_builder_potion(self) -> None:
        self._activate_boost(
            "_building_category_accounts", "builder_potion", "Builder Potion"
        )

    # Activate the Builder Bite for the selected building category.
    def activate_builder_bite(self) -> None:
        self._activate_boost(
            "_building_category_accounts", "builder_bite", "Builder Bite"
        )

    # Activate the Lab Potion for the selected lab category.
    def activate_lab_potion(self) -> None:
        self._activate_boost("_lab_category_accounts", "lab_potion", "Lab Potion")

    # Activate Study Soup for the selected lab category.
    def activate_study_soup(self) -> None:
        overview = self.overview
        selection = overview.tree.selection()
        if not selection:
            return
        account = overview._lab_category_accounts.get(selection[0])
        if account is None:
            account = overview._pet_category_accounts.get(selection[0])
        if account is None:
            return
        soup = account.study_soup
        soup.active_status = True
        soup.active_duration += soup.active_cooldown
        for category_accounts in (
            overview._lab_category_accounts,
            overview._pet_category_accounts,
        ):
            for category_id, category_account in category_accounts.items():
                if category_account is account:
                    self.show_potion_row(soup, category_id, "Study Soup")
        overview._updates.sync_helper_timers(account, soup, recalculate=True)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()

    # Activate a category boost and refresh helper and timer state.
    def _activate_boost(
        self, category_map_name: str, helper_attribute: str, helper_name: str
    ) -> None:
        overview = self.overview
        selection = overview.tree.selection()
        if not selection:
            return
        account = getattr(overview, category_map_name).get(selection[0])
        if account is None:
            return
        boost = getattr(account, helper_attribute)
        boost.active_status = True
        boost.active_duration += boost.active_cooldown
        self.show_potion_row(boost, selection[0], helper_name)
        overview._updates.sync_helper_timers(account, boost, recalculate=True)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()

    # Activate the Pet Potion for the selected pet category.
    def activate_pet_potion(self) -> None:
        overview = self.overview
        selection = overview.tree.selection()
        if not selection:
            return
        account = overview._pet_category_accounts.get(selection[0])
        if account is None:
            return
        potion = account.pet_potion
        potion.active_status = True
        potion.active_duration += potion.active_cooldown
        self.show_potion_row(potion, selection[0], "Pet Potion")
        overview._updates.sync_helper_timers(account, potion, recalculate=True)
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()

    # Add or refresh the selected potion's tree row.
    def show_potion_row(
        self, potion: Helper, category_id: str, potion_name: str
    ) -> None:
        overview = self.overview
        potion_key = id(potion)
        potion_rows = overview._potion_rows.setdefault(potion_key, [])
        potion_row = next(
            (
                row_id
                for row_id in potion_rows
                if overview.tree.parent(row_id) == category_id
            ),
            None,
        )
        if potion_row is None:
            potion_row = overview.timer_view.add_potion_row(
                category_id, potion, potion_name
            )
            potion_rows.append(potion_row)
        else:
            overview.timer_view.refresh_potion_row(potion, potion_name)


class MouseCtrlUtils:
    """Shared utility operations for mouse-controlled tree actions."""

    @staticmethod
    # Toggle tracking for the selected village or timer category.
    def toggle_selected_section_tracking(overview) -> None:
        selection = overview.tree.selection()
        if not selection:
            return
        item_id = selection[0]
        village = next(
            (
                village_name
                for (_account_id, village_name), village_id
                in overview._village_rows.items()
                if village_id == item_id
            ),
            None,
        )
        category = overview._timer_list_categories.get(item_id)
        if village is not None:
            account = next(
                account
                for account in overview.accounts
                if overview._village_rows.get((id(account), village)) == item_id
            )
            category_name = None
        elif category is not None:
            account, village, category_name = category
        else:
            return
        key = village if category_name is None else f"{village}/{category_name}"
        tracked = not account.section_tracking.get(key, True)
        overview.set_section_tracking(account, village, category_name, tracked)
        overview.tree.item(
            item_id,
            tags=overview.section_tags(account, village, category_name),
        )
        if not tracked:
            disabled_timer_ids = {
                timer_id
                for timer_id, timer in overview._timer_items
                if any(account_timer is timer for account_timer in account.timers)
                and timer.village == village
                and (category_name is None or timer.category == category_name)
            }
            overview._updates._unnoticed_timer_ids.difference_update(disabled_timer_ids)
            disabled_boost_ids = {
                row_id
                for row_id, _assistant, *_ in overview._assistant_items
                if not overview.is_tree_item_section_tracked(row_id)
            }
            overview._updates._unnoticed_boost_ids.difference_update(disabled_boost_ids)
            if not overview._updates._has_unnoticed_notifications():
                overview._updates._stop_taskbar_flash()
        overview._updates.refresh_display()
        overview.persist_accounts()


    @staticmethod
    # Open a dialog that manages timers in the selected category.
    def edit_selected_timer_list(overview) -> None:
        selection = overview.tree.selection()
        if not selection:
            return
        category_id = selection[0]
        category = overview._timer_list_categories.get(category_id)
        if category is None:
            return
        account, village, category_name = category
        timers = [
            timer
            for timer in account.timers
            if timer.village == village and timer.category == category_name
        ]

        # Add a timer to the account and synchronize category displays.
        def add_timer(timer: Timer) -> None:
            account.timers.append(timer)
            if village == "Home Village":
                helpers = {
                    "Building": (account.builder_potion, account.builder_bite),
                    "Lab": (account.lab_potion, account.study_soup),
                    "Pet": (account.pet_potion, account.study_soup),
                }[category_name]
            else:
                helpers = (account.clock_tower,)
            for helper in helpers:
                if helper.active_status:
                    overview._updates.sync_helper_timers(account, helper, recalculate=True)
            overview.timer_view.add_timer_row(category_id, timer)
            parent_id = overview.tree.parent(category_id)
            summary_parent_ids = {category_id, parent_id}
            while parent_id:
                parent_id = overview.tree.parent(parent_id)
                if parent_id:
                    summary_parent_ids.add(parent_id)
            for item_id, _label, summary_timers in overview._summary_items:
                if item_id in summary_parent_ids:
                    summary_timers.append(timer)
            overview._updates.refresh_timer_end_times()
            overview._updates.refresh_collapsed_summaries()
            overview._updates.update_summary()

        TimerListDialog(
            overview,
            timers,
            village,
            category_name,
            add_timer,
            lambda timer, name, remaining: MouseCtrlUtils.edit_timer(
                overview, timer, name, remaining
            ),
            lambda timer: MouseCtrlUtils.delete_timer(overview, timer),
        )

    @staticmethod
    # Locate a timer and apply edits from the timer-list dialog.
    def edit_timer(
        overview, timer: Timer, name: str, remaining: int
    ) -> None:
        timer_id = next(
            item_id
            for item_id, row_timer in overview._timer_items
            if row_timer is timer
        )
        MouseCtrlUtils.apply_timer_edit(overview, timer_id, timer, name, remaining)

    @staticmethod
    # Remove a timer selected in the timer-list dialog.
    def delete_timer(overview, timer: Timer) -> None:
        MouseCtrlUtils.remove_timer(overview, timer)

    @staticmethod
    # Open the editor for the currently selected timer.
    def edit_selected_timer(overview) -> None:
        selection = overview.tree.selection()
        if not selection:
            return
        timer_id = selection[0]
        timer = next(
            (timer for item_id, timer in overview._timer_items if item_id == timer_id),
            None,
        )
        if timer is None:
            return
        TimerEditor(
            overview,
            timer,
            lambda name, remaining: MouseCtrlUtils.apply_timer_edit(
                overview, timer_id, timer, name, remaining
            ),
        )


    @staticmethod
    # Remove the timer corresponding to the selected tree row.
    def remove_selected_timer(overview) -> None:
        selection = overview.tree.selection()
        if not selection:
            return
        timer = next(
            (
                timer
                for item_id, timer in overview._timer_items
                if item_id == selection[0]
            ),
            None,
        )
        if timer is not None:
            MouseCtrlUtils.remove_timer(overview, timer)


    @staticmethod
    # Remove a timer, clear helper assignments, and refresh affected views.
    def remove_timer(overview, timer: Timer) -> None:
        timer_row = next(
            (
                item_id
                for item_id, row_timer in overview._timer_items
                if row_timer is timer
            ),
            None,
        )
        account = next(
            (account for account in overview.accounts if timer in account.timers),
            None,
        )
        if timer_row is None or account is None:
            return
        assigned_helper = next(
            (
                helper
                for helper in filter(
                    None, (account.builder_apprentice, account.lab_assistant)
                )
                if helper.assigned_timer is timer
            ),
            None,
        )
        if assigned_helper is not None:
            assigned_helper.assigned = False
            assigned_helper.assigned_timer = None
            if assigned_helper.active_status:
                assigned_helper.active_status = False
                assigned_helper.active_duration = assigned_helper.cooldown
            timer.sync_helper(
                assigned_helper,
                assigned=False,
                active=False,
                recalculate=True,
            )
            overview._updates.sync_helper_timers(
                account, assigned_helper, recalculate=True
            )
            overview.timer_view.refresh_assistant_row(assigned_helper)
        account.timers.remove(timer)
        overview.tree.delete(timer_row)
        overview._timer_items = [
            (item_id, row_timer)
            for item_id, row_timer in overview._timer_items
            if row_timer is not timer
        ]
        overview._updates._unnoticed_timer_ids.discard(timer_row)
        overview._end_times.pop(timer_row, None)
        for _item_id, _label, summary_timers in overview._summary_items:
            summary_timers[:] = [
                summary_timer
                for summary_timer in summary_timers
                if summary_timer is not timer
            ]
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()
        overview._updates.update_summary()


    @staticmethod
    # Apply edited timer values and refresh the timer's displays.
    def apply_timer_edit(
        overview, timer_id: str, timer: Timer, name: str, remaining: int
    ) -> None:
        timer.name = name
        timer.value = remaining
        timer.end_at = time.time() + max(0, remaining)
        timer.recalculate_actual_time_left()
        overview._end_times[timer_id] = datetime.fromtimestamp(
            time.time() + timer.actual_time_left
        )
        overview.tree.item(
            timer_id,
            text=timer.name,
            image=overview.timer_view.timer_image(timer),
            values=overview.timer_view.timer_values(
                timer, overview._end_times[timer_id]
            ),
        )
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()
        overview._updates.update_summary()
        overview.persist_accounts()


    @staticmethod
    # Open the editor for the assistant represented by the selection.
    def edit_selected_assistant(overview) -> None:
        selection = overview.tree.selection()
        if not selection:
            return
        selected_id = selection[0]
        assistant_row = next(
            (
                (assistant, account, name, eligible)
                for item_id, assistant, account, name, eligible
                in overview._assistant_items
                if item_id == selected_id
            ),
            None,
        )
        if assistant_row is None:
            return
        assistant, account, assistant_name, eligible = assistant_row
        EditAssistantDialog(
            overview,
            account,
            assistant,
            assistant_name,
            eligible,
            lambda active_duration, active, multiplier, assigned, timer, active_minutes:
            MouseCtrlUtils.apply_assistant_edit(
                overview,
                selected_id,
                assistant,
                assistant_name,
                active_duration,
                active,
                multiplier,
                assigned,
                timer,
                active_minutes,
            ),
        )

    @staticmethod
    # Apply assistant edits and refresh helper timer synchronization.
    def apply_assistant_edit(
        overview,
        item_id: str,
        assistant: Any,
        assistant_name: str,
        active_duration: int,
        active: bool,
        multiplier: int,
        assigned: bool,
        timer: Optional[Timer],
        active_cooldown_minutes: Optional[int],
    ) -> None:
        assistant.active_duration = active_duration
        assistant.active_status = active
        if isinstance(assistant, ClockTower):
            if active_cooldown_minutes is not None:
                assistant.active_cooldown_minutes = active_cooldown_minutes
            if assistant.active_status and active_cooldown_minutes is not None:
                assistant.active_duration = assistant.active_cooldown
                assistant.recharge_cooldown = (
                    assistant.cooldown + assistant.active_cooldown
                )
            elif not assistant.active_status:
                assistant.active_duration = 0
            overview.timer_view.show_clock_tower_cooldown_row(
                overview.tree.parent(item_id), assistant
            )
        else:
            assistant.multiplier = multiplier
            assistant.assigned = assigned
            assistant.assigned_timer = timer if assigned else None
        assistant_row = next(
            (
                (account, row_assistant)
                for _row_id, row_assistant, account, _name, _eligible
                in overview._assistant_items
                if row_assistant is assistant
            ),
            None,
        )
        if assistant_row is not None:
            overview._updates.sync_helper_timers(*assistant_row, recalculate=True)
        overview.tree.item(
            item_id,
            text=overview.timer_view.assistant_label(assistant_name, assistant),
            values=overview.timer_view.assistant_values(assistant),
        )
        overview._updates.refresh_timer_end_times()
        overview._updates.refresh_collapsed_summaries()


class TimerMouseControls:
    """Route tree mouse actions to dedicated menu and control classes."""

    # Initialize assistant, potion, and context-menu controllers.
    def __init__(self, overview) -> None:
        self.overview = overview
        self.assistants = AssistantControls(overview, self)
        self.potions = PotionControls(overview)
        self.blank_menu = BlankMenu(overview)
        self.account_menu = AccountMenu(overview)
        self.village_menu = VillageMenu(overview)
        self.building_category_menu = BuildingCategoryMenu(
            overview, self.potions
        )
        self.lab_menu = LabMenu(overview, self.potions)
        self.pet_menu = PetMenu(overview, self.potions)
        self.builder_base_menu = BuilderBaseMenu(overview)
        self.clock_tower_menu = ClockTowerMenu(overview, self)
        self.timer_menu = TimerMenu(overview)
        self.assistant_menu = AssistantMenu(overview, self)

    # Left click feature on the tree view
    def on_left_click(self, event: tk.Event) -> None:
        # blank space to de-select any selected item
        if not self.overview.tree.identify_row(event.y):
            selection = self.overview.tree.selection()
            if selection:
                self.overview.tree.selection_remove(*selection)
            return

        # left-click to activate asssistant
        self.assistants.on_left_click(event)

    # Right click feature on the tree view
    def show_context_menu(self, event: tk.Event) -> None:
        overview = self.overview
        item_id = overview.tree.identify_row(event.y)
        if not item_id:
            self.blank_menu.popup(event)
            return

        # Right-click on an account
        account = next(
            (
                account
                for account in overview.accounts
                if overview._account_rows.get(id(account)) == item_id
            ),
            None,
        )
        if account is not None:
            overview.tree.selection_set(item_id)
            self.account_menu.popup(event, account)
            return

        # Right-click on a village
        village = next(
            (
                village_name
                for (_account_id, village_name), village_id
                in overview._village_rows.items()
                if village_id == item_id
            ),
            None,
        )
        if village is not None:
            account = next(
                account
                for account in overview.accounts
                if overview._village_rows.get((id(account), village)) == item_id
            )
            overview.tree.selection_set(item_id)
            self.village_menu.configure(account, village)
            self.village_menu.menu.tk_popup(event.x_root, event.y_root)
            return

        # Right-click on a category
        if item_id in overview._building_category_accounts:
            overview.tree.selection_set(item_id)
            account = overview._building_category_accounts[item_id]
            self.building_category_menu.configure(account)
            self.building_category_menu.menu.tk_popup(
                event.x_root, event.y_root
            )
            return
        if item_id in overview._lab_category_accounts:
            overview.tree.selection_set(item_id)
            account = overview._lab_category_accounts[item_id]
            village_name = "Home Village"
            if item_id in overview._timer_list_categories:
                village_name = overview._timer_list_categories[item_id][1]
            self.lab_menu.configure(account, village_name)
            self.lab_menu.menu.tk_popup(event.x_root, event.y_root)
            return
        if item_id in overview._pet_category_accounts:
            overview.tree.selection_set(item_id)
            account = overview._pet_category_accounts[item_id]
            self.pet_menu.configure(account)
            self.pet_menu.menu.tk_popup(event.x_root, event.y_root)
            return

        category = overview._timer_list_categories.get(item_id)
        if category is not None and category[1] == "Builder Base":
            overview.tree.selection_set(item_id)
            self.builder_base_menu.configure(category[0], category[1], category[2])
            self.builder_base_menu.menu.tk_popup(event.x_root, event.y_root)
            return

        # Right-click on an assistant or Clock Tower
        assistant_row = next(
            (
                row
                for row in overview._assistant_items
                if row[0] == item_id
            ),
            None,
        )
        helper_type = assistant_row[1] if assistant_row is not None else None
        if isinstance(helper_type, ClockTower):
            overview.tree.selection_set(item_id)
            clock_tower = helper_type

            # Disable the "Activate" option if the Clock Tower is active or on cooldown
            self.clock_tower_menu.menu.entryconfigure(
                0,
                state=(
                    "disabled"
                    if clock_tower.active_status
                    or clock_tower.active_duration > 0
                    or clock_tower.recharge_cooldown > 0
                    else "normal"
                ),
            )
            self.clock_tower_menu.menu.tk_popup(event.x_root, event.y_root)
            return
        if assistant_row is not None:
            overview.tree.selection_set(item_id)
            self.assistant_menu.menu.tk_popup(event.x_root, event.y_root)
            return
        if any(timer_id == item_id for timer_id, _ in overview._timer_items):
            overview.tree.selection_set(item_id)
            self.timer_menu.menu.tk_popup(event.x_root, event.y_root)
