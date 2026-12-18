# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from BaseClasses import Item as APItem, ItemClassification

from .constants import Item
from .options import Goal

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

_ITEM_NAME_TO_ID = {
    # Glaive abilities.
    Item.GLAIVE: 10,
    Item.RUPTURE: 11,
    Item.PROGRESSIVE_GLAIVE: 12,

    # Revelations.
    Item.REVELATION_OF_FOLDING: 20,
    Item.REVELATION_OF_NEXUS: 21,
    Item.REVELATION_OF_AMPLIFICATION: 22,
    Item.REVELATION_OF_TWIN_SIGHT: 23,
    Item.REVELATION_OF_UNBINDING: 24,

    # Minor abilities.
    Item.DOUBLE_JUMP: 30,
    Item.WALL_JUMP: 31,
    Item.GRAPPLE: 32,
    Item.GLIDE: 33,
    Item.THE_PATH: 34,

    # Collectables.
    Item.REMNANT: 40,
    Item.VESTIGE: 41,
    Item.DEWDROP: 42,
    Item.CALCIFIED_ENTH: 43,

    # Maps.
    Item.ASSEMBLY_MAP: 50,
    Item.SURFACE_MAP: 51,
    Item.LAKE_MAP: 52,
    Item.CATHEDRAL_MAP: 53,
    Item.CATHEDRAL_DEPTHS_MAP: 54,
    Item.SKY_MAP: 55,
    Item.SPILLWAYS_MAP: 56,
    Item.MERGED_MAP: 57,

    # Randomizer-specific items.
    Item.SEED: 60,
}
ITEM_NAME_TO_ID: dict[str, int] = {k.value: v for k, v in _ITEM_NAME_TO_ID.items()}

_ITEM_NAME_GROUPS = {
    "Glaive Abilities": {
        Item.GLAIVE,
        Item.RUPTURE,
        Item.REVELATION_OF_FOLDING,
        Item.PROGRESSIVE_GLAIVE,
    },
    "Revelations": {
        Item.REVELATION_OF_FOLDING,
        Item.REVELATION_OF_NEXUS,
        Item.REVELATION_OF_AMPLIFICATION,
        Item.REVELATION_OF_TWIN_SIGHT,
        Item.REVELATION_OF_UNBINDING,
    },
    "Movement Abilities": {
        Item.DOUBLE_JUMP,
        Item.WALL_JUMP,
        Item.GRAPPLE,
    },
    "Maps": {
        Item.ASSEMBLY_MAP,
        Item.SURFACE_MAP,
        Item.LAKE_MAP,
        Item.CATHEDRAL_MAP,
        Item.CATHEDRAL_DEPTHS_MAP,
        Item.SKY_MAP,
        Item.SPILLWAYS_MAP,
        Item.MERGED_MAP,
    },
}
ITEM_NAME_GROUPS: dict[str, set[str]] = {k: {i.value for i in v} for k, v in _ITEM_NAME_GROUPS.items()}

_DEFAULT_ITEM_CLASSIFICATIONS: dict[str, ItemClassification] = {
    Item.GLAIVE: ItemClassification.progression,
    Item.RUPTURE: ItemClassification.progression,
    Item.PROGRESSIVE_GLAIVE: ItemClassification.progression,
    Item.REVELATION_OF_FOLDING: ItemClassification.progression,
    Item.REVELATION_OF_NEXUS: ItemClassification.progression,
    Item.REVELATION_OF_AMPLIFICATION: ItemClassification.progression,
    Item.REVELATION_OF_TWIN_SIGHT: ItemClassification.progression,
    Item.REVELATION_OF_UNBINDING: ItemClassification.progression,
    Item.DOUBLE_JUMP: ItemClassification.progression,
    Item.WALL_JUMP: ItemClassification.progression,
    Item.GRAPPLE: ItemClassification.progression,
    Item.GLIDE: ItemClassification.progression,
    Item.THE_PATH: ItemClassification.progression,
    Item.REMNANT: ItemClassification.useful,
    Item.VESTIGE: ItemClassification.useful,
    Item.DEWDROP: ItemClassification.useful,
    Item.CALCIFIED_ENTH: ItemClassification.filler,
    Item.ASSEMBLY_MAP: ItemClassification.useful,
    Item.SURFACE_MAP: ItemClassification.useful,
    Item.LAKE_MAP: ItemClassification.useful,
    Item.CATHEDRAL_MAP: ItemClassification.useful,
    Item.CATHEDRAL_DEPTHS_MAP: ItemClassification.useful,
    Item.SKY_MAP: ItemClassification.useful,
    Item.SPILLWAYS_MAP: ItemClassification.useful,
    Item.MERGED_MAP: ItemClassification.useful,
    Item.SEED: ItemClassification.progression,
}


class EchoWeaverItem(APItem):
    """Item subclass for Echo Weaver."""
    game = "Echo Weaver"


def get_random_filler_item_name(world: EchoWeaverWorld) -> str:
    """Returns the name of a filler item."""
    return Item.CALCIFIED_ENTH


def create_item(world: EchoWeaverWorld, name: str) -> EchoWeaverItem:
    """Creates a new EchoWeaverItem and sets its classification."""
    classification = _DEFAULT_ITEM_CLASSIFICATIONS[name]
    return EchoWeaverItem(name, classification, ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: EchoWeaverWorld) -> None:
    """Adds all Echo Weaver items to the multiworld's itempool."""
    itempool: list[APItem] = [
        world.create_item(Item.REVELATION_OF_NEXUS),
        world.create_item(Item.REVELATION_OF_AMPLIFICATION),
        world.create_item(Item.REVELATION_OF_TWIN_SIGHT),
        world.create_item(Item.REVELATION_OF_UNBINDING),
        world.create_item(Item.DOUBLE_JUMP),
        world.create_item(Item.WALL_JUMP),
        world.create_item(Item.GRAPPLE),
        world.create_item(Item.THE_PATH),
    ]
    itempool += [world.create_item(Item.REMNANT) for _ in range(20)]
    itempool += [world.create_item(Item.VESTIGE) for _ in range(12)]
    itempool += [world.create_item(Item.DEWDROP) for _ in range(4)]
    if world.options.progressive_glaive.value:
        itempool += [world.create_item(Item.PROGRESSIVE_GLAIVE) for _ in range(3)]
    else:
        itempool += [
            world.create_item(Item.GLAIVE),
            world.create_item(Item.RUPTURE),
            world.create_item(Item.REVELATION_OF_FOLDING),
        ]

    if world.options.shuffle_shop.value:
        count = 2 if world.options.secrets_maps.value else 1
        if world.options.merged_maps.value:
            itempool += [world.create_item(Item.MERGED_MAP) for _ in range(count)]
        else:
            itempool += [world.create_item(Item.ASSEMBLY_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.SURFACE_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.LAKE_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.CATHEDRAL_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.CATHEDRAL_DEPTHS_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.SKY_MAP) for _ in range(count)]
            itempool += [world.create_item(Item.SPILLWAYS_MAP) for _ in range(count)]

    if world.options.glide:
        itempool.append(world.create_item(Item.GLIDE))

    if world.options.goal.value == Goal.option_seed_hunt:
        seeds = math.ceil(world.options.seed_goal.value * (1 + world.options.extra_seeds.value / 100))
        itempool += [world.create_item(Item.SEED) for _ in range(seeds)]

    unfilled_locations = len(world.multiworld.get_unfilled_locations(world.player))
    itempool += [world.create_filler() for _ in range(unfilled_locations - len(itempool))]

    world.multiworld.itempool += itempool
