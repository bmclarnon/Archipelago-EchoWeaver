# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

import dataclasses
import enum
from typing import Any

from Options import Choice, PerGameCommonOptions, OptionGroup, OptionSet, Toggle, Visibility

OPTION_GROUPS: list[OptionGroup] = []

OPTIONS_PRESETS: dict[str, dict[str, Any]] = {}


class Goal(Choice):
    """Sets the goal for the game.

    - **Break the Cycle**: Reach the Relic Door and end the time loop.
    - **Better with Friends**: Reach the Relic Door *and* complete all NPC quests.
    """
    display_name = "Goal"
    rich_text_doc = True
    default = 1
    option_break_the_cycle = 1
    option_better_with_friends = 2


class Glide(Toggle):
    """Adds the Glide ability to the itempool."""
    display_name = "Glide"


class LogicTrick(enum.StrEnum):
    # Twin Sight isn't required to open the 6 lockers if their positions and
    # order is known.
    LOCKER_6_WITHOUT_TWIN_SIGHT = "Locker 6 Without Twin Sight"

    # A precise glaive throw allows warping directly up to the plinth.
    WEST_COMMS_PLINTH_GLAIVE_WARP = "West Comms Plinth Glaive Warp"


class LogicTricks(OptionSet):
    """Set various tricks for logic in Echo Weaver.
    Format as a comma-separated list of LogicTrick names.
    """
    display_name = "Logic Tricks"
    valid_keys = list(LogicTrick)
    valid_keys_casefold = True


class _OutputPlando(Toggle):
    """Enables outputing a plando.json file for building stand-alone mods."""
    visibility = Visibility.none


@dataclasses.dataclass
class EchoWeaverOptions(PerGameCommonOptions):
    goal: Goal
    glide: Glide
    logic_tricks: LogicTricks
    output_plando: _OutputPlando
