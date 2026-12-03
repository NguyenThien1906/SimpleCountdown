from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
import time
from typing import ClassVar, Optional

VILLAGES = ("Home Village", "Builder Base")
SUBCATEGORIES = {
    "Home Village": ("Building", "Lab", "Pet"),
    "Builder Base": ("Building", "Lab"),
}
MILLISECONDS_PER_SECOND = 1000


def seconds_to_milliseconds(seconds: float) -> int:
    return max(0, round(seconds * MILLISECONDS_PER_SECOND))


def milliseconds_to_seconds(milliseconds: int) -> float:
    return milliseconds / MILLISECONDS_PER_SECOND


@dataclass
class Timer:
    name: str
    value: float
    village: str
    category: str
    ongoing_helpers: list[Helper] = field(
        default_factory=list, init=False, repr=False, compare=False
    )
    assigned_assistant: Optional[Assistant] = field(
        default=None, init=False, repr=False, compare=False
    )
<<<<<<< Updated upstream
    actual_time_left: int = field(init=False, compare=False)
<<<<<<< HEAD
=======
    actual_time_left: float = field(init=False, compare=False)
    expected_end_at: float = field(init=False, compare=False)
    actual_end_at: float = field(init=False, compare=False)
>>>>>>> Stashed changes
=======
    end_at: float = field(init=False, compare=False)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    def __post_init__(self) -> None:
        self.value = milliseconds_to_seconds(seconds_to_milliseconds(self.value))
        self.actual_time_left = self.value
<<<<<<< HEAD
<<<<<<< Updated upstream
=======
        self.expected_end_at = time.time() + max(0, self.value)
        self.actual_end_at = self.expected_end_at
>>>>>>> Stashed changes
=======
        self.end_at = time.time() + max(0, self.value)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    @property
    def rate(self) -> int:
        return sum(helper.multiplier for helper in self.ongoing_helpers) + 1

    def advance(self, elapsed_milliseconds: int = MILLISECONDS_PER_SECOND) -> None:
        if self.value > 0:
<<<<<<< HEAD
<<<<<<< Updated upstream
            self.value = max(0, self.value - self.rate)
=======
            rate = self.rate
            self.value = max(0, self.value - rate)
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277
            self.actual_time_left = max(0, self.actual_time_left - 1)
=======
            self.value = milliseconds_to_seconds(
                max(
                    0,
                    seconds_to_milliseconds(self.value)
                    - self.rate * elapsed_milliseconds,
                )
            )
            self.actual_time_left = milliseconds_to_seconds(
                max(
                    0,
                    seconds_to_milliseconds(self.actual_time_left)
                    - elapsed_milliseconds,
                )
            )
>>>>>>> Stashed changes

    def sync_helper(
        self,
        helper: Helper,
        assigned: bool = False,
        active: bool = False,
        recalculate: bool = False,
    ) -> None:
        if isinstance(helper, BuilderPotion):
            active = (
                active
                and self.village == "Home Village"
                and self.category == "Building"
            )
        elif isinstance(helper, BuilderBite):
            active = (
                active
                and self.village == "Home Village"
                and self.category == "Building"
            )
        elif isinstance(helper, LabPotion):
            active = (
                active
                and self.village == "Home Village"
                and self.category == "Lab"
            )
        elif isinstance(helper, StudySoup):
            active = (
                active
                and self.village == "Home Village"
                and self.category == "Lab"
            )
        elif isinstance(helper, PetPotion):
            active = (
                active
                and self.village == "Home Village"
                and self.category == "Pet"
            )
        elif isinstance(helper, ClockTower):
            active = active and self.village == "Builder Base"

        is_ongoing = any(existing is helper for existing in self.ongoing_helpers)
        assigned_assistant = (
            helper if isinstance(helper, Assistant) and assigned else None
        )
        if (
            is_ongoing == active
            and (
                not isinstance(helper, Assistant)
                or self.assigned_assistant is assigned_assistant
            )
            and not recalculate
        ):
            return

        if active and not is_ongoing:
            self.ongoing_helpers.append(helper)
        elif not active and is_ongoing:
            self.ongoing_helpers = [
                existing
                for existing in self.ongoing_helpers
                if existing is not helper
            ]
        if isinstance(helper, Assistant):
            if self.assigned_assistant is helper or assigned_assistant is not None:
                self.assigned_assistant = assigned_assistant
        self.recalculate_actual_time_left(update_actual_end_at=True)

    def recalculate_actual_time_left(
        self, update_actual_end_at: bool = False
    ) -> None:
        if self.value <= 0:
            self.actual_time_left = 0
        elif self.assigned_assistant is not None:
            assistant = self.assigned_assistant
            self.actual_time_left = self._seconds_with_assistant(assistant)
        else:
            timed_boosts = [
                helper
                for helper in self.ongoing_helpers
                if isinstance(helper, TimedBoost) and helper.active_duration > 0
            ]
            if timed_boosts:
                self.actual_time_left = self._seconds_with_timed_boosts(
                    timed_boosts
                )
            else:
                self.actual_time_left = self.value

        if update_actual_end_at and self.value > 0:
            self.actual_end_at = time.time() + max(
                0, self.actual_time_left
            )

    def _seconds_with_timed_boosts(self, helpers: list[TimedBoost]) -> float:
        remaining = seconds_to_milliseconds(self.value)
        elapsed = 0
        active_helpers = [
            (helper, seconds_to_milliseconds(helper.active_duration))
            for helper in helpers
        ]
        while active_helpers and remaining > 0:
            rate = 1 + sum(helper.multiplier for helper, _ in active_helpers)
            milliseconds_to_expiry = min(
                cooldown for _, cooldown in active_helpers
            )
            milliseconds_to_finish = (remaining + rate - 1) // rate
            if milliseconds_to_finish <= milliseconds_to_expiry:
                return milliseconds_to_seconds(elapsed + milliseconds_to_finish)

            remaining -= milliseconds_to_expiry * rate
            elapsed += milliseconds_to_expiry
            active_helpers = [
                (helper, cooldown - milliseconds_to_expiry)
                for helper, cooldown in active_helpers
                if cooldown > milliseconds_to_expiry
            ]
        return milliseconds_to_seconds(elapsed + remaining)

    def _seconds_with_assistant(self, assistant: Assistant) -> float:
        active = assistant.active_status
        phase_milliseconds = seconds_to_milliseconds(assistant.active_duration)
        remaining = seconds_to_milliseconds(self.value)
        elapsed = 0
        active_rate = assistant.multiplier + 1
        active_milliseconds = seconds_to_milliseconds(assistant.active_cooldown)
        inactive_milliseconds = seconds_to_milliseconds(assistant.cooldown)
        cycle_milliseconds = active_milliseconds + inactive_milliseconds
        timed_boosts = [
            (helper, seconds_to_milliseconds(helper.active_duration))
            for helper in self.ongoing_helpers
            if isinstance(helper, TimedBoost) and helper.active_duration > 0
        ]

        while timed_boosts and remaining > 0:
            rate = (active_rate if active else 1) + sum(
                helper.multiplier for helper, _ in timed_boosts
            )
            boost_milliseconds = min(
                cooldown for _, cooldown in timed_boosts
            )
            milliseconds_to_phase_end = (
                phase_milliseconds
                if phase_milliseconds > 0
                else boost_milliseconds
            )
            phase_length = min(boost_milliseconds, milliseconds_to_phase_end)
            milliseconds_to_finish = (remaining + rate - 1) // rate
            if milliseconds_to_finish <= phase_length:
                return milliseconds_to_seconds(elapsed + milliseconds_to_finish)

            remaining -= phase_length * rate
            elapsed += phase_length
            timed_boosts = [
                (helper, cooldown - phase_length)
                for helper, cooldown in timed_boosts
                if cooldown > phase_length
            ]
            if phase_milliseconds > 0:
                phase_milliseconds -= phase_length
                if phase_milliseconds == 0:
                    active = not active
                    phase_milliseconds = (
                        active_milliseconds if active else inactive_milliseconds
                    )

        if phase_milliseconds <= 0:
            rate = active_rate if active else 1
            return milliseconds_to_seconds(
                elapsed + (remaining + rate - 1) // rate
            )

        cycle_progress = (
            active_milliseconds * active_rate + inactive_milliseconds
        )

        while remaining > 0:
            rate = active_rate if active else 1
            milliseconds_to_finish = (remaining + rate - 1) // rate
            if milliseconds_to_finish <= phase_milliseconds:
                return milliseconds_to_seconds(elapsed + milliseconds_to_finish)

            remaining -= phase_milliseconds * rate
            elapsed += phase_milliseconds
            active = not active
            phase_milliseconds = (
                active_milliseconds if active else inactive_milliseconds
            )

            if cycle_progress <= 0:
                return milliseconds_to_seconds(elapsed + remaining)
            full_cycles = (remaining - 1) // cycle_progress
            elapsed += full_cycles * cycle_milliseconds
            remaining -= full_cycles * cycle_progress

        return milliseconds_to_seconds(elapsed)


@dataclass
class Helper(ABC):
    active_status: bool = False
    active_duration: float = 0.0
    multiplier: int = 1

    ACTIVE_COOLDOWN_SECONDS: ClassVar[int] = 60 * 60
    INACTIVE_COOLDOWN_SECONDS: ClassVar[int] = 22 * 60 * 60

    @property
    def active_cooldown(self) -> int:
        return self.ACTIVE_COOLDOWN_SECONDS

    @property
    def cooldown(self) -> int:
        return self.INACTIVE_COOLDOWN_SECONDS

    @property
    @abstractmethod
    def supports_multiple_timers(self) -> bool:
        """Whether the helper boosts its whole eligible timer group."""


@dataclass
class TimedBoost(Helper):
    """A temporary helper that boosts its eligible timer group."""


@dataclass
class Assistant(Helper):
    assigned: bool = False
    assigned_timer: Optional[Timer] = None


@dataclass
class BuilderApprentice(Assistant):
    @property
    def supports_multiple_timers(self) -> bool:
        return False


@dataclass
class LabAssistant(Assistant):
    @property
    def supports_multiple_timers(self) -> bool:
        return False


@dataclass
class ClockTower(TimedBoost):
    active_cooldown_minutes: int = 30
<<<<<<< HEAD
<<<<<<< Updated upstream
=======
    recharge_cooldown: float = 0.0
    available: bool = True
>>>>>>> Stashed changes
=======
    recharge_cooldown: int = 0
    available: bool = True
>>>>>>> efe6a706f3ba25d28c0ed3d160e3d43e020f3277

    multiplier: int = field(default=9, init=False)

    @property
    def active_cooldown(self) -> int:
        return self.active_cooldown_minutes * 60

    @property
    def cooldown(self) -> int:
        return 22 * 60 * 60

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class BuilderPotion(TimedBoost):
    multiplier: int = field(default=9, init=False)

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class LabPotion(TimedBoost):
    multiplier: int = field(default=23, init=False)

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class PetPotion(TimedBoost):
    multiplier: int = field(default=23, init=False)

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class BuilderBite(TimedBoost):
    multiplier: int = field(default=1, init=False)

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class StudySoup(TimedBoost):
    multiplier: int = field(default=3, init=False)

    @property
    def supports_multiple_timers(self) -> bool:
        return True


@dataclass
class Account:
    name: str
    timers: list[Timer] = field(default_factory=list)
    builder_apprentice: Optional[BuilderApprentice] = field(
        default_factory=BuilderApprentice
    )
    lab_assistant: LabAssistant = field(default_factory=LabAssistant)
    clock_tower: ClockTower = field(default_factory=ClockTower)
    builder_potion: BuilderPotion = field(default_factory=BuilderPotion)
    builder_bite: BuilderBite = field(default_factory=BuilderBite)
    lab_potion: LabPotion = field(default_factory=LabPotion)
    study_soup: StudySoup = field(default_factory=StudySoup)
    pet_potion: PetPotion = field(default_factory=PetPotion)
    tag: Optional[str] = None
    group: Optional[str] = None
    notes: str = ""
    section_tracking: dict[str, bool] = field(default_factory=dict)
