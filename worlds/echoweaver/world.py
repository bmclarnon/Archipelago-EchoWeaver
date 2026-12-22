# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from collections.abc import Mapping
import json
import os
from typing import Any

from worlds.AutoWorld import World

from . import constants, items, locations, regions, puzzles, rules, web_world
from . import options as echoweaver_options


class EchoWeaverWorld(World):
    """
    World implementation for Echo Weaver.
    """

    game = "Echo Weaver"

    web = web_world.EchoWeaverWebWorld()

    options_dataclass = echoweaver_options.EchoWeaverOptions
    options: echoweaver_options.EchoWeaverOptions

    location_name_to_id = locations.LOCATION_NAME_TO_ID
    location_name_groups = locations.LOCATION_NAME_GROUPS

    item_name_to_id = items.ITEM_NAME_TO_ID
    item_name_groups = items.ITEM_NAME_GROUPS

    def generate_early(self) -> None:
        if "all" in self.options.logic_tricks:
            for trick in echoweaver_options.LogicTrick:
                self.options.logic_tricks.value.add(trick)

        # Seed Hunt seeds should always be local.
        self.options.local_items.value.add(constants.Item.SEED)

    def create_regions(self) -> None:
        regions.create_and_connect_regions(self)
        locations.create_all_locations(self)

    def set_rules(self) -> None:
        rules.set_all_rules(self)

    def create_items(self) -> None:
        items.create_all_items(self)

    def create_item(self, name: str) -> items.EchoWeaverItem:
        return items.create_item(self, name)

    def get_filler_item_name(self) -> str:
        return items.get_random_filler_item_name(self)

    def connect_entrances(self) -> None:
        self._er_slot_data = regions.connect_entrances(self)

    def generate_basic(self) -> None:
        self._keypads = puzzles.get_keypads(self.random)
        self._frequencies = puzzles.get_frequencies(self.random)
        self._pumphouse_code = puzzles.get_pumphouse_code(self.random)

    def fill_slot_data(self) -> Mapping[str, Any]:
        damage_multiplier = self.options.damage_multiplier.value or 0.5
        slot_data = self.options.as_dict("goal") | self._er_slot_data | {
            "damageMultiplier": damage_multiplier,
            "keypads": self._keypads,
            "frequencies": self._frequencies,
            "pumphouse": self._pumphouse_code,
        }
        if self.options.goal.value == echoweaver_options.Goal.option_seed_hunt:
            slot_data["seedHuntGoal"] = self.options.seed_goal.value
        return slot_data

    def generate_output(self, output_directory: str) -> None:
        if self.multiworld.players == 1 and self.options.output_plando:
            data = json.dumps({
                "Seed": self.multiworld.seed_name,
                "SlotData": self.fill_slot_data(),
                "Locations": {
                    loc.address: loc.item.code for loc in self.multiworld.get_filled_locations(self.player)
                    if loc.address is not None and isinstance(loc.item, items.EchoWeaverItem)
                },
                "StarterItems": [i.code for i in self.multiworld.precollected_items[self.player]],
            })
            filename = self.multiworld.get_out_file_name_base(self.player) + "_plando.json"
            with open(os.path.join(output_directory, filename), 'w') as f:
                f.write(data)
