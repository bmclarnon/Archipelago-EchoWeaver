# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Entrance, Region

if TYPE_CHECKING:
    from .world import EchoWeaverWorld


def create_and_connect_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions and region connections to the multiworld."""
    _create_all_regions(world)
    _connect_regions(world)


def _create_all_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions to the multiworld."""
    region_names = [
        "Above Cathedral Entrance 1",
        "Above Cathedral Entrance 2",
        "Above Cathedral Entrance 3",
        "Access Elevator",
        "Advanced Research",
        "Assembly",
        "Cathedral Back",
        "Cathedral Courtyard",
        "Cathedral Depths Loop",
        "Cathedral Depths Loop Exit",
        "Cathedral Secret",
        "Central Lake",
        "Depths Anchor Node",
        "Depths Corpse",
        "Depths Grave",
        "East Lake",
        "East Lake Tunnel",
        "Emergence",
        "Forgotten Annex",
        "Lower Access Elevator Shaft",
        "Lower Chapel",
        "Ocean",
        "Old Quarry Road 1",
        "Old Quarry Road 2",
        "Prison Block",
        "Prison Cell 1",
        "Prison Cell 3",
        "Prison Cell 4",
        "Prototype Node",
        "Refuge",
        "Relic Door",
        "Reservoir",
        "Sky",
        "Sky Corpse",
        "Spillways 1",
        "Spillways 2",
        "Spillways 3",
        "Spillways 4",
        "Spillways Access 1",
        "Spillways Access 2",
        "Spillways Access 3",
        "Spillways Anchor Node",
        "Spillways Corpse",
        "Tutorial",
        "Wash Plinth",
        "West Lake",
        "Upper Cathedral",
        "Upper Cathedral Back",
        "Upper Wash",
        "Vestry",
        "Vivary",
        "Windmill 103",
        "Windmill 103 Access",
    ]
    world.multiworld.regions += [Region(name, world.player, world.multiworld) for name in region_names]


def _connect_regions(world: EchoWeaverWorld) -> None:
    """Updates regions with their connections."""
    connections = {
        "Above Cathedral Entrance 1": [
            "Above Cathedral Entrance 2",
            "Cathedral Courtyard",
        ],
        "Above Cathedral Entrance 2": [
            "Above Cathedral Entrance 1",
            "Above Cathedral Entrance 3",
        ],
        "Above Cathredral Entrance 3": ["Above Cathedral Entrance 2"],
        "Access Elevator": [
            "East Lake",
            "Lower Access Elevator Shaft",
            "Spillways Access 2",
        ],
        "Advanced Research": [
            "Assembly",
            "Assembly Gate",
        ],
        "Assembly": [
            "Advanced Research",
            "Cathedral Back",
            "Lower Chapel",
            "Ocean",
            "Prototype Node",
            "Refuge",
            "Spillways Access 1",
            "Tutorial",
        ],
        "Cathedral Back": [
            "Upper Cathedral Back",
            "Prison Block",
            # TODO: can you get key to get to Cathedral Secret or Cathedral Courtyard?\
        ],
        "Cathedral Courtyard": [
            "Above Cathedral Entrance 1",
            "Cathedral Back",
            "Cathedral Depths Loop",
            "Cathedral Depths Loop Exit",
            "Forgotten Annex",
            # TODO: This is too complicated...
            "Cathedral Secret",
            "Emergence",
            "Lower Chapel",
            "Upper Cathedral",
            # TODO: Need another region in the center of the cathedral?
            # TODO: Need regions for the moving room to simplify region connections? Or not, since there's also jumping between floors...
        ],
        "Cathedral Depths Loop": [

        ],
        "Spillways Access Front": [
            "Assembly",
            "Upper Cathedral",
            "Spillways Access Back",
        ],
    }
    for src, destinations in connections:
        src_region = world.get_region(src)
        for dst in destinations:
            src_region.connect(world.get_region(dst), f"{src} to {dst}")
