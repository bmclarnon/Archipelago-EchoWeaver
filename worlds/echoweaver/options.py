# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from dataclasses import dataclass

from Options import PerGameCommonOptions, OptionSet, Toggle

OPTION_GROUPS = []

OPTIONS_PRESETS = []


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
    glide: Glide
    logic_tricks: LogicTricks
