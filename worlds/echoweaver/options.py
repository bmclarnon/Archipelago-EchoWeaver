# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from dataclasses import dataclass

from Options import Choice, PerGameCommonOptions, OptionSet, Toggle

OPTION_GROUPS = []

OPTIONS_PRESETS = []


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


class LogicTricks(OptionSet):
    """Set various tricks for logic in Echo Weaver.
    Format as a comma-separated list of "nice" names: ["??? Without True Sight", "???"].
    """
    display_name = "Logic Tricks"
    valid_keys = ["??? Without True Sight", "???"]
    valid_keys_casefold = True


@dataclass
class EchoWeaverOptions(PerGameCommonOptions):
    goal: Goal
    glide: Glide
    logic_tricks: LogicTricks
