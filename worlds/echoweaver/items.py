# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Item, ItemClassification

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

ITEM_NAME_TO_ID = {
    # Glaive abilities, optionally progressive in this order.
    "Glaive": 10,
    "Glaive Recall": 11,
    "Rupture": 12,

    # Revelations.
    "Revelation of Folding": 20,
    "Revelation of Nexus": 21,
    "Revelation of Amplification": 22,
    "Revelation of Twin Sight": 23,
    "Revelation of Unbinding": 24,

    # Minor abilities.
    "Double Jump": 30,  # TODO: rename Anti-Grav Boost
    "The Path": 31,
    "Grapple": 32,
    "Glide": 33,
    "Wall Jump": 34, # TODO: rename Mag Suit

    # Collectables.
    "Remnant of a Weaver": 40,
    "Vestige of an Orator": 41,
    "Dewdrop of Enessa": 42,
    "Calcified Enth": 43,
}

_DEFAULT_ITEM_CLASSIFICATIONS = {
    "Glaive": ItemClassification.progression,
    "Glaive Recall": ItemClassification.progression,
    "Rupture": ItemClassification.progression,
    "Revelation of Folding": ItemClassification.progression,
    "Revelation of Nexus": ItemClassification.progression,
    "Revelation of Amplification": ItemClassification.progression,
    "Revelation of Twin Sight": ItemClassification.progression,
    "Revelation of Unbinding": ItemClassification.progression,
    "Double Jump": ItemClassification.progression,
    "The Path": ItemClassification.progression,
    "Grapple": ItemClassification.progression,
    "Glide": ItemClassification.progression,
    "Wall Jump": ItemClassification.progression,
    "Remnant of a Weaver": ItemClassification.useful,
    "Vestige of an Orator": ItemClassification.useful,
    "Dewdrop of Enessa": ItemClassification.useful,
    "Calcified Enth": ItemClassification.filler,
}


class EchoWeaverItem(Item):
    """Item subclass for Echo Weaver."""
    game = "Echo Weaver"


def get_random_filler_item_name(world: EchoWeaverWorld) -> str:
    """Returns the name of a filler item."""
    return "Calcified Enth"


def create_item(world: EchoWeaverWorld, name: str) -> EchoWeaverItem:
    """Creates a new EchoWeaverItem and sets its classification."""
    classification = _DEFAULT_ITEM_CLASSIFICATIONS[name]
    # TODO: change Twin Sight if dark rooms aren't required?
    return EchoWeaverItem(name, classification, ITEM_NAME_TO_ID[name], world.player)


def create_all_items(world: EchoWeaverWorld) -> None:
    """Adds all Echo Weaver items to the multiworld's itempool."""
    itempool: list[Item] = [
        world.create_item("Glaive"),
        world.create_item("Glaive Recall"),
        world.create_item("Rupture"),
        world.create_item("Revelation of Folding"),
        world.create_item("Revelation of Nexus"),
        world.create_item("Revelation of Amplification"),
        world.create_item("Revelation of Twin Sight"),
        world.create_item("Revelation of Unbinding"),
        world.create_item("Double Jump"),
        world.create_item("The Path"),
        world.create_item("Grapple"),
        world.create_item("Wall Jump"),
    ] + [
        world.create_item("Remnant of a Weaver")
        for _ in range(20)
    ] + [
        world.create_item("Vestige of an Orator")
        for _ in range(12)
    ] + [
        world.create_item("Dewdrop of Enessa")
        for _ in range(4)
    ]

    if world.options.glide:
        itempool.append(world.create_item("Glide"))

    unfilled_locations = len(world.multiworld.get_unfilled_locations(world.player))
    itempool += [world.create_filler() for _ in range(unfilled_locations - len(itempool))]

    world.multiworld.itempool += itempool
