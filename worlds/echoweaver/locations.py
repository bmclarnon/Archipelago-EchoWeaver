# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import ItemClassification, Location

from . import items

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

LOCATION_NAME_TO_ID = {
    # Calcified Enth locations
    "Drained Reservoir": 0x100,
    "C01": 0x101,
    "West Comms Plinth": 0x102,
    "Above Pumphouse": 0x103,
    "Nova at Lake": 0x104,
    "C05": 0x105,
    "Central Comms Plinth": 0x106,
    "C07": 0x107,
    "C08": 0x108,
    "C09": 0x109,
    "C0a": 0x10a,
    "C0b": 0x10b,
    "C0c": 0x10c,
    "C0d": 0x10d,
    "C0e": 0x10e,
    "C0f": 0x10f,
    "C10": 0x110,
    "C11": 0x111,
    "C12": 0x112,
    "C13": 0x113,
    "C14": 0x114,
    "C15": 0x115,
    "C16": 0x116,
    "C17": 0x117,
    "C18": 0x118,
    "Prison Block Plinth": 0x119,
    "C1a": 0x11a,
    "C1b": 0x11b,
    "C1c": 0x11c,
    "C1d": 0x11d,
    "C1e": 0x11e,
    "C1f": 0x11f,
    "C20": 0x120,
    "C21": 0x121,
    "C22": 0x122,
    "C23": 0x123,
    "C24": 0x124,
    "C25": 0x125,
    "C26": 0x126,
    "C27": 0x127,
    "C28": 0x128,
    "C29": 0x129,
    "C2a": 0x12a,
    "C2b": 0x12b,
    "C2c": 0x12c,
    "C2d": 0x12d,
    "C2e": 0x12e,
    "C2f": 0x12f,
    "C30": 0x130,
    "C31": 0x131,
    "C32": 0x132,

    # Remnant of a Weaver locations
    "Reservoir Entrance": 0x200,
    "R01": 0x201,
    "R02": 0x202,
    "R03": 0x203,
    "R04": 0x204,
    "R05": 0x205,
    "R06": 0x206,
    "R07": 0x207,
    "R08": 0x208,
    "R09": 0x209,
    "R0a": 0x20a,
    "R0b": 0x20b,
    "R0c": 0x20c,
    "R0d": 0x20d,
    "R0e": 0x20e,
    "R0f": 0x20f,
    "R10": 0x210,
    "R11": 0x211,
    "R12": 0x212,
    "R13": 0x213,

    # Vestige of an Orator locations
    "V00": 0x300,
    "V01": 0x301,
    "V02": 0x302,
    "V03": 0x303,
    "V04": 0x304,
    "V05": 0x305,
    "V06": 0x306,
    "V07": 0x307,
    "V08": 0x308,
    "V09": 0x309,
    "V0a": 0x30a,
    "V0b": 0x30b,

    # Dewdrop of Enessa locations
    "D00": 0x400,
    "D01": 0x401,
    "D02": 0x402,
    "D03": 0x403,
}


class EchoWeaverLocation(Location):
    """Location subclass for Echo Weaver."""
    game = "Echo Weaver"


def create_all_locations(world: EchoWeaverWorld) -> None:
    """Adds all Echo Weaver locations to the multiworld."""
    _create_regular_locations(world)
    _create_events(world)


def _create_regular_locations(world: EchoWeaverWorld) -> None:
    """Adds all regular Echo Weaver locations to the multiworld."""
    def get_location_names_with_ids(location_names: list[str]) -> dict[str, int | None]:
        return {name: LOCATION_NAME_TO_ID[name] for name in location_names}

    #world.get_region("Reservoir").add_locations(
    #    get_location_names_with_ids(
    #        ["???"]
    #    ),
    #    EchoWeaverLocation
    #)
    world.get_region("Assembly").add_locations(LOCATION_NAME_TO_ID, EchoWeaverLocation)


def _create_events(world: EchoWeaverWorld) -> None:
    """Adds all event locations and items to the multiworld."""
    #world.get_region("???").add_event(
    #    "Pumphouse", "Pumphouse Fixed", location_type=EchoWeaverLocation, item_type=items.EchoWeaverItem
    #)

    # TODO: Add victory condition.
    world.get_region("Assembly").add_event(
        "Relic Door", "Victory", location_type=EchoWeaverLocation, item_type=items.EchoWeaverItem
    )
