# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from BaseClasses import Tutorial
from world.AutoWorld import WebWorld

from .options import OPTION_GROUPS, OPTIONS_PRESETS


class EchoWeaverWebWorld(WebWorld):
    game = "Echo Weaver"

    tutorials = [
        Tutorial(
            "Multiworld Setup Guide",
            "A guide to setting up Echo Weaver for MultiWorld.",
            "English",
            "setup_en.md",
            "setup/en",
            ["bmclarnon"],
        ),
    ]

    option_groups = OPTION_GROUPS
    options_presets = OPTIONS_PRESETS
