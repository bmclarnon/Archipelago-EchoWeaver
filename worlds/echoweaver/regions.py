# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Region as APRegion
from rule_builder.rules import CanReachRegion, Has, HasAll

from .constants import GetEntranceName, Item, Region
from .options import LogicTrick

if TYPE_CHECKING:
    from .world import EchoWeaverWorld


def create_and_connect_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions and region connections to the multiworld."""
    _create_all_regions(world)
    _connect_regions(world)


def _create_all_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions to the multiworld."""
    world.multiworld.regions.append(APRegion(world.origin_region_name, world.player, world.multiworld))
    world.multiworld.regions += [APRegion(r, world.player, world.multiworld) for r in Region]
    world.multiworld.regions += [APRegion(r.oceanless(), world.player, world.multiworld) for r in Region]


def _connect_regions(world: EchoWeaverWorld) -> None:
    """Updates regions with their connections."""
    for src, destinations in {
        Region.ACCESS_ELEVATOR: [
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM,
            Region.ACCESS_ELEVATOR_TOP,
            Region.SPILLWAYS_ACCESS_2,
        ],
        Region.ACCESS_ELEVATOR_SHAFT_BOTTOM: [
            Region.ACCESS_ELEVATOR,
            Region.SPILLWAYS_1,
        ],
        Region.ACCESS_ELEVATOR_TOP: [
            Region.ACCESS_ELEVATOR,
            Region.LAKE_EAST,
        ],
        Region.ADVANCED_RESEARCH: [
            Region.ASSEMBLY,
            Region.ASSEMBLY_GATE,
        ],
        Region.ASSEMBLY: [
            Region.ADVANCED_RESEARCH,
            Region.ASSEMBLY_GATE,
            Region.CATHEDRAL_BACK,
            Region.LAKE_WEST,
            Region.OCEAN,
            Region.PROTOTYPE_NODE_LOWER,
            Region.REFUGE,
            Region.SPILLWAYS_ACCESS_1,
        ],
        Region.ASSEMBLY_GATE: [
            Region.ASSEMBLY,
            Region.LOWER_CHAPEL,
            Region.PROTOTYPE_NODE_UPPER,
        ],
        Region.CATHEDRAL_BACK: [
            Region.CATHEDRAL_MAIN,
            Region.CATHEDRAL_MAIN_SECRET,
            Region.CATHEDRAL_UPPER_BACK,
            Region.PRISON_BLOCK,
        ],
        Region.CATHEDRAL_COURTYARD: [
            Region.CATHEDRAL_ENTRANCE_1,
            Region.CATHEDRAL_MAIN,
            Region.PATERNOST,
            Region.PRISON_CELL_1,
            Region.WASH_EAST,
        ],
        Region.CATHEDRAL_DEPTHS_ANCHOR_NODE: [
            Region.CATHEDRAL_DEPTHS_CORPSE,
            Region.PATERNOST_BOTTOM,
        ],
        Region.CATHEDRAL_DEPTHS_CORPSE: [
            Region.PATERNOST_BOTTOM,
        ],
        Region.CATHEDRAL_DEPTHS_GRAVE: [
            Region.PATERNOST_BOTTOM,
        ],
        Region.CATHEDRAL_DEPTHS_LOOP: [
            Region.PATERNOST,
            Region.CATHEDRAL_DEPTHS_LOOP_EXIT,
        ],
        Region.CATHEDRAL_DEPTHS_LOOP_EXIT: [
            # NOTE: We exclude PATERNOST since the LOOP_EXIT is accessible from
            # below. If this becomes a problem, we'll need a better way to
            # represent the Paternost movement.
            Region.PATERNOST_BOTTOM,
        ],
        Region.CATHEDRAL_ENTRANCE_1: [
            Region.CATHEDRAL_COURTYARD,
            Region.CATHEDRAL_ENTRANCE_2,
            Region.WASH_EAST,
        ],
        Region.CATHEDRAL_ENTRANCE_2: [
            Region.CATHEDRAL_ENTRANCE_1,
            Region.CATHEDRAL_ENTRANCE_3,
        ],
        Region.CATHEDRAL_ENTRANCE_3: [
            Region.CATHEDRAL_ENTRANCE_2,
        ],
        Region.CATHEDRAL_MAIN: [
            Region.CATHEDRAL_BACK,
            Region.CATHEDRAL_COURTYARD,
            Region.CATHEDRAL_MAIN_SECRET,
            Region.PATERNOST,
            Region.PRISON_BLOCK,
            Region.PRISON_CELL_1,
            Region.PRISON_CELL_4,
        ],
        Region.CATHEDRAL_MAIN_SECRET: [
            Region.CATHEDRAL_MAIN,
        ],
        Region.CATHEDRAL_UPPER: [
            Region.CATHEDRAL_UPPER_BACK,
            Region.PATERNOST,
        ],
        Region.CATHEDRAL_UPPER_BACK: [
            Region.CATHEDRAL_UPPER,
            Region.CATHEDRAL_BACK,
        ],
        Region.FORGOTTEN_ANNEX: [
            Region.PATERNOST_BOTTOM,
        ],
        Region.LAKE_CENTRAL: [
            Region.ACCESS_ELEVATOR_TOP,
            Region.LAKE_EAST_TUNNEL,
            Region.LAKE_WEST,
        ],
        Region.LAKE_EAST: [
            Region.ACCESS_ELEVATOR_TOP,
            Region.REFUGE,
            Region.LAKE_EAST_TUNNEL,
            Region.VESTRY,
        ],
        Region.LAKE_EAST_TUNNEL: [
            Region.LAKE_CENTRAL,
            Region.LAKE_EAST,
        ],
        Region.LAKE_WEST: [
            Region.LAKE_CENTRAL,
            Region.RESERVOIR,
        ],
        Region.LOWER_CHAPEL: [
            Region.ASSEMBLY_GATE,
            Region.CATHEDRAL_DEPTHS_ANCHOR_NODE,
            Region.CATHEDRAL_DEPTHS_LOOP,
            Region.FORGOTTEN_ANNEX,
            Region.PATERNOST_BOTTOM,
            Region.WASH_EAST,
        ],
        Region.OCEAN: [
            # Corpse warping can be ignored since it only provides access to an
            # already-accessible location.
            Region.ASSEMBLY,
            Region.CATHEDRAL_DEPTHS_CORPSE,
            Region.LAKE_CENTRAL,
            Region.LOWER_CHAPEL,
            Region.SKY_CORPSE,
            Region.SPILLWAYS_CORPSE,
            Region.VIVARY,
        ],
        Region.OLD_QUARRY_ROAD_LOWER: [
            Region.OLD_QUARRY_ROAD_UPPER,
            Region.REFUGE,
            Region.WASH_PLATEAU,
        ],
        Region.OLD_QUARRY_ROAD_UPPER: [
            Region.SKY_CORPSE,
        ],
        Region.PATERNOST: [
            Region.CATHEDRAL_COURTYARD,
            Region.CATHEDRAL_DEPTHS_GRAVE,
            Region.CATHEDRAL_DEPTHS_LOOP,
            Region.CATHEDRAL_DEPTHS_LOOP_EXIT,
            Region.CATHEDRAL_ENTRANCE_3,
            Region.CATHEDRAL_MAIN,
            Region.CATHEDRAL_UPPER,
            Region.FORGOTTEN_ANNEX,
            Region.LOWER_CHAPEL,
            Region.PATERNOST_BOTTOM,
            Region.PRISON_CELL_1,
        ],
        Region.PATERNOST_BOTTOM: [
            Region.CATHEDRAL_DEPTHS_ANCHOR_NODE,
            Region.CATHEDRAL_DEPTHS_CORPSE,
            Region.CATHEDRAL_DEPTHS_GRAVE,
            Region.CATHEDRAL_DEPTHS_LOOP_EXIT,
            Region.FORGOTTEN_ANNEX,
        ],
        Region.PRISON_BLOCK: [
            Region.PRISON_CELL_1,
            Region.PRISON_CELL_4,
        ],
        Region.PRISON_CELL_1: [
            Region.PRISON_BLOCK,
            Region.PRISON_CELL_3,
        ],
        Region.PRISON_CELL_3: [
            Region.PRISON_BLOCK,
        ],
        Region.PRISON_CELL_4: [
            # NOT PRISON_BLOCK since the path is blocked if brought by Verrik.
            Region.CATHEDRAL_MAIN_SECRET,
        ],
        Region.PROTOTYPE_NODE_LOWER: [
            Region.PROTOTYPE_NODE_UPPER,
        ],
        Region.PROTOTYPE_NODE_UPPER: [
            Region.ASSEMBLY_GATE,
            Region.PROTOTYPE_NODE_LOWER,
        ],
        Region.REFUGE: [
            Region.ASSEMBLY,
            Region.LAKE_EAST,
            Region.OLD_QUARRY_ROAD_LOWER,
            Region.WASH_WEST,
            Region.VESTRY,
        ],
        Region.RESERVOIR: [
            Region.LAKE_WEST,
        ],
        Region.SKY: [
            Region.OLD_QUARRY_ROAD_UPPER,
            Region.SKY_CORPSE,
            Region.WINDMILL_103,
        ],
        Region.SKY_CORPSE: [
            Region.OLD_QUARRY_ROAD_UPPER,
            Region.SKY,
        ],
        Region.SPILLWAYS_1: [
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM,
            Region.SPILLWAYS_2,
            Region.SPILLWAYS_ACCESS_3,
            Region.SPILLWAYS_Z,
        ],
        Region.SPILLWAYS_2: [
            Region.SPILLWAYS_3,
        ],
        Region.SPILLWAYS_3: [
            Region.SPILLWAYS_4,
            Region.SPILLWAYS_Z,
        ],
        Region.SPILLWAYS_4: [
            Region.SPILLWAYS_1,
            Region.SPILLWAYS_3,
            Region.SPILLWAYS_ANCHOR_NODE,
        ],
        Region.SPILLWAYS_Z: [
            Region.SPILLWAYS_1,
            Region.SPILLWAYS_3,
        ],
        Region.SPILLWAYS_ACCESS_1: [
            Region.ASSEMBLY,
            Region.CATHEDRAL_UPPER,
            Region.SPILLWAYS_ACCESS_2,
        ],
        Region.SPILLWAYS_ACCESS_2: [
            Region.ACCESS_ELEVATOR,
            Region.SPILLWAYS_ACCESS_1,
            Region.SPILLWAYS_ACCESS_3,
        ],
        Region.SPILLWAYS_ACCESS_3: [
            Region.SPILLWAYS_1,
            Region.SPILLWAYS_ACCESS_2,
        ],
        Region.SPILLWAYS_ANCHOR_NODE: [
            Region.SPILLWAYS_4,
            Region.SPILLWAYS_CORPSE,
        ],
        Region.SPILLWAYS_CORPSE: [
            Region.SPILLWAYS_ANCHOR_NODE,
        ],
        Region.VESTRY: [
            Region.LAKE_EAST,
            Region.REFUGE,
        ],
        Region.WASH_EAST: [
            Region.CATHEDRAL_COURTYARD,
            Region.WASH_PLATEAU,
        ],
        Region.WASH_PLATEAU: [
            Region.REFUGE,
            Region.WASH_EAST,
            Region.WASH_WEST,
            Region.WINDMILL_103,
        ],
        Region.WASH_WEST: [
            Region.REFUGE,
            Region.WASH_PLATEAU,
        ],
        Region.WINDMILL_103: [
            Region.SKY,
            Region.WASH_EAST,
        ],
    }.items():
        src_region = world.get_region(src)
        for dst in destinations:
            src_region.connect(world.get_region(dst), GetEntranceName(src, dst))

        src_region = world.get_region(src.oceanless())
        for dst in destinations:
            if dst != Region.OCEAN:
                src_region.connect(world.get_region(dst.oceanless()), GetEntranceName(src, dst, oceanless=True))

    # All oceanless regions connect to the normal variant.
    for r in Region:
        world.get_region(r.oceanless()).connect(world.get_region(r), f"{r} oceanless downgrade")

    # Sync points allow moving back to the oceanless region since the player can start a new cycle and warp.
    for r in (
        Region.ADVANCED_RESEARCH,
        Region.CATHEDRAL_MAIN,
        Region.CATHEDRAL_UPPER,
        Region.LAKE_EAST,
        Region.LOWER_CHAPEL,
        Region.PRISON_BLOCK,
        Region.SPILLWAYS_1,
        Region.SKY,
        Region.WASH_EAST,
    ):
        world.get_region(r).connect(
            world.get_region(r.oceanless()),
            f"{r} sync point",
            HasAll(Item.GLAIVE, Item.REVELATION_OF_FOLDING) | Has(Item.PROGRESSIVE_GLAIVE, 2),
        )

    # Ivo's shortcuts also allow moving back to the oceanless region, but it only really matters for Central Comms.
    world.get_region(Region.LAKE_CENTRAL).connect(
        world.get_region(Region.LAKE_CENTRAL.oceanless()),
        f"{Region.LAKE_CENTRAL} ivo warp",
        CanReachRegion(Region.RESERVOIR) & (
            HasAll(Item.GLAIVE, Item.REVELATION_OF_FOLDING) |
            Has(Item.PROGRESSIVE_GLAIVE, 2)
        )
    )

    # The origin region connects to the Assembly.
    world.get_region(world.origin_region_name).connect(world.get_region(Region.ASSEMBLY.oceanless()), "start game")

    if LogicTrick.FERRY_BLOOMS in world.options.logic_tricks.value:
        for src, destinations in {
            Region.ASSEMBLY: [
                Region.FB_LOCKER_5,
                Region.FB_PATERNOST,
                Region.FB_START_ROOM_BOOK,
            ],
            Region.FB_CATHEDRAL_BACK: [
                Region.FB_CATHEDRAL_UPPER,
                Region.FB_PRISON_CELL_2,
            ],
            Region.FB_CATHEDRAL_UPPER: [
                Region.FB_CATHEDRAL_BACK,
                Region.FB_PATERNOST,
            ],
            Region.FB_LOCKER_5: [
                Region.FB_CATHEDRAL_UPPER,
            ],
            Region.FB_PATERNOST: [
                Region.FB_CATHEDRAL_BACK,
                Region.FB_CATHEDRAL_UPPER,
                Region.FB_PRISON_CELL_2,
                Region.FB_REFUGE,
            ],
            Region.FB_START_ROOM_BOOK: [
                Region.FB_CATHEDRAL_BACK,
            ],
        }.items():
            src_region = world.get_region(src)
            for dst in destinations:
                src_region.connect(world.get_region(dst), GetEntranceName(src, dst))
