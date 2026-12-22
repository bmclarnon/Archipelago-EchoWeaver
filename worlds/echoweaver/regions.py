# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING, Any, override

from BaseClasses import Entrance, Region as APRegion, EntranceType
from entrance_rando import (
    ERPlacementState, bake_target_group_lookup, disconnect_entrance_for_randomization, randomize_entrances
)
from rule_builder.rules import CanReachRegion, Has, HasAll

from .constants import GetEntranceName, Item, Region, Shortcut, WarpDestination

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

# Subset of regions that are used for bloom carrying calculations. The Forgotten Annex and Windmill 103 books are
# excluded because they require glaive warping to reach.
_BLOOM_REGIONS = [
    Region.ACCESS_ELEVATOR,
    Region.ASSEMBLY,
    Region.ASSEMBLY_BOOK,
    Region.CATHEDRAL_BACK,
    Region.CATHEDRAL_UPPER,
    Region.INITIATION_SITE,
    Region.LAKE_WEST,
    Region.PATERNOST,
    Region.REFUGE,
    Region.PRISON_CELL_1,
    Region.PRISON_CELL_3,
    Region.SKY,
    Region.SPILLWAYS_1,
    Region.SPILLWAYS_ACCESS_1,
    Region.SPILLWAYS_ACCESS_2,
    Region.SPILLWAYS_ACCESS_3,
    Region.WINDMILL_101,
    Region.WINDMILL_102,
]


class EchoWeaverEntrance(Entrance):
    # The oceanless version of this entrance, or None if this is the oceanless variant.
    oceanless_variant: Entrance | None = None

    @override
    def is_valid_source_transition(self, er_state: ERPlacementState) -> bool:
        # Oceanless entrances should not be placed by the entrance randomizer.
        return super().is_valid_source_transition(er_state) and self.oceanless_variant is not None


class EchoWeaverRegion(APRegion):
    entrance_type = EchoWeaverEntrance


def create_and_connect_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions and region connections to the multiworld."""
    _create_all_regions(world)
    _connect_regions(world)


def connect_entrances(world: EchoWeaverWorld) -> dict[str, Any]:
    """Connects any randomized entrances."""
    er_state = None
    if world.options.shuffle_shortcuts.value:
        er_state = _randomize_entrances(world)
        _update_spoiler_log(world, er_state)

    # Add shortcut connections for the bloom regions to match the normal connections. This needs to happen after
    # entrance randomization since the shortcuts may have been moved.
    for shortcut in Shortcut:
        entrance = world.get_entrance(shortcut)
        if (
            entrance.parent_region is not None and entrance.parent_region.name in _BLOOM_REGIONS and
            entrance.connected_region is not None and entrance.connected_region.name in _BLOOM_REGIONS
        ):
            world.get_region(Region(entrance.parent_region.name).bloom()).connect(
                world.get_region(Region(entrance.connected_region.name).bloom()),
                shortcut.bloom(),
                entrance.access_rule,
            )

    return _get_er_slot_data(er_state) if er_state is not None else {}


def _create_all_regions(world: EchoWeaverWorld) -> None:
    """Adds all regions to the multiworld."""
    world.multiworld.regions.append(EchoWeaverRegion(world.origin_region_name, world.player, world.multiworld))
    world.multiworld.regions += [EchoWeaverRegion(r, world.player, world.multiworld) for r in Region]
    world.multiworld.regions += [EchoWeaverRegion(r.oceanless(), world.player, world.multiworld) for r in Region]
    world.multiworld.regions += [EchoWeaverRegion(r.bloom(), world.player, world.multiworld) for r in _BLOOM_REGIONS]


def _connect_regions(world: EchoWeaverWorld) -> None:
    """Updates regions with their connections."""
    # Add non-shortcut connections between regions. Shortcut/warp connections are added separately below.
    for src, destinations in {
        Region.ACCESS_ELEVATOR: [
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM,
            Region.ACCESS_ELEVATOR_TOP,
        ],
        Region.ACCESS_ELEVATOR_SHAFT_BOTTOM: [
            Region.ACCESS_ELEVATOR,
            Region.ACCESS_ELEVATOR_TOP,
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
            Region.ASSEMBLY_BOOK,
            Region.ASSEMBLY_GATE,
            Region.OCEAN,
            Region.PROTOTYPE_NODE_LOWER,
            Region.REFUGE,
            Region.SPILLWAYS_ACCESS_1,
        ],
        Region.ASSEMBLY_BOOK: [
            Region.ASSEMBLY,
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
            Region.FORGOTTEN_ANNEX_BOOK,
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
            Region.INITIATION_SITE,
            Region.OLD_QUARRY_ROAD_UPPER,
            Region.SKY_CORPSE,
            Region.WINDMILL_101,
            Region.WINDMILL_102,
            Region.WINDMILL_103,
        ],
        Region.SKY_CORPSE: [
            Region.OLD_QUARRY_ROAD_UPPER,
            Region.SKY,
        ],
        Region.SPILLWAYS_1: [
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM,
            Region.SPILLWAYS_2,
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
            Region.SPILLWAYS_ACCESS_2,
        ],
        Region.SPILLWAYS_ACCESS_2: [
            Region.SPILLWAYS_ACCESS_1,
            Region.SPILLWAYS_ACCESS_3,
        ],
        Region.SPILLWAYS_ACCESS_3: [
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
            Region.WASH_EAST,
        ],
    }.items():
        src_region = world.get_region(src)
        for dst in destinations:
            src_region.connect(world.get_region(dst), GetEntranceName(src, dst))

        src_region = world.get_region(src.oceanless())
        for dst in destinations:
            if dst != Region.OCEAN:
                src_region.connect(world.get_region(dst.oceanless()), GetEntranceName(src, dst, Region.oceanless))

    # Add shortcut/warp connections between regions. These connections may be shuffled later.
    for src, dst, shortcut in [
        # Two-way shortcuts.
        (Region.ASSEMBLY, Region.LAKE_WEST, Shortcut.START_ROOM_PIPE),
        (Region.LAKE_WEST, Region.ASSEMBLY, Shortcut.LAKE_PIPE),
        (Region.SPILLWAYS_ACCESS_2, Region.ACCESS_ELEVATOR, Shortcut.WEST_OF_START_PIPE),
        (Region.ACCESS_ELEVATOR, Region.SPILLWAYS_ACCESS_2, Shortcut.ACCESS_ELEVATOR_PIPE),
        (Region.SPILLWAYS_ACCESS_3, Region.SPILLWAYS_1, Shortcut.FAR_WEST_OF_START_PIPE),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_ACCESS_3, Shortcut.SPILLWAYS_PIPE),

        # One-way shortcuts.
        (Region.ASSEMBLY_BOOK, Region.CATHEDRAL_BACK, Shortcut.START_ROOM_BOOK),
        (Region.SPILLWAYS_ACCESS_1, Region.CATHEDRAL_UPPER, Shortcut.LOCKER_5_BOOK),
        (Region.CATHEDRAL_BACK, Region.ASSEMBLY_BOOK, Shortcut.CATHEDRAL_BACK_BOOK),
        (Region.PRISON_CELL_1, Region.PRISON_CELL_3, Shortcut.UPPER_RIGHT_PRISON_CELL_BOOK),
        (Region.WINDMILL_101, Region.SKY, Shortcut.WINDMILL_101_BOOK),
        (Region.WINDMILL_102, Region.SKY, Shortcut.WINDMILL_102_BOOK),
        (Region.WINDMILL_103, Region.SKY, Shortcut.WINDMILL_103_BOOK),
        (Region.INITIATION_SITE, Region.ASSEMBLY_BOOK, Shortcut.INITIATION_SITE_BOOK),
        (Region.FORGOTTEN_ANNEX_BOOK, Region.FORGOTTEN_ANNEX, Shortcut.FORGOTTEN_ANNEX_BOOK),
    ]:
        e1 = world.get_region(src).connect(world.get_region(dst), shortcut)
        assert isinstance(e1, EchoWeaverEntrance)
        e1.oceanless_variant = (
            world.get_region(src.oceanless()).connect(world.get_region(dst.oceanless()), shortcut.oceanless())
        )
        # Shortcuts for the bloom regions are added during connect_entrances() since they cause ER issues: it's quite
        # possible to end up with ophaned ER sky regions based on book placement, and that's okay since they're only
        # used for calculating reachability, not for actual progression.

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

    # Add regions for tracking where a bloom can be carried. Without the FERRY_BLOOMS trick, some more convoluted
    # entrances will be disabled in rules.py.
    world.get_region(Region.ASSEMBLY).connect(world.get_region(Region.ASSEMBLY.bloom()), "bloom start")
    for src, destinations in {
        Region.ACCESS_ELEVATOR: [
            Region.LAKE_WEST,
            Region.SPILLWAYS_1,
        ],
        Region.ASSEMBLY: [
            Region.ASSEMBLY_BOOK,
            Region.PATERNOST,
            Region.SPILLWAYS_ACCESS_1,
        ],
        Region.CATHEDRAL_BACK: [
            Region.CATHEDRAL_UPPER,
            Region.PRISON_CELL_1,
        ],
        Region.CATHEDRAL_UPPER: [
            Region.CATHEDRAL_BACK,
            Region.PATERNOST,
        ],
        Region.LAKE_WEST: [
            Region.ACCESS_ELEVATOR,
        ],
        Region.PATERNOST: [
            Region.CATHEDRAL_BACK,
            Region.CATHEDRAL_UPPER,
            Region.PRISON_CELL_1,
            Region.REFUGE,
        ],
        Region.SKY: [
            Region.INITIATION_SITE,
            Region.WINDMILL_101,
            Region.WINDMILL_102,
        ],
        Region.SPILLWAYS_1: [
            Region.ACCESS_ELEVATOR,
            Region.LAKE_WEST,
        ],
        Region.SPILLWAYS_ACCESS_1: [
            Region.ASSEMBLY,
            Region.SPILLWAYS_ACCESS_2,
        ],
        Region.SPILLWAYS_ACCESS_2: [
            Region.SPILLWAYS_ACCESS_1,
            Region.SPILLWAYS_ACCESS_3,
        ],
        Region.SPILLWAYS_ACCESS_3: [
            Region.SPILLWAYS_ACCESS_2,
        ],
    }.items():
        src_region = world.get_region(src.bloom())
        for dst in destinations:
            src_region.connect(world.get_region(dst.bloom()), GetEntranceName(src, dst, Region.bloom))


def _randomize_entrances(world: EchoWeaverWorld) -> ERPlacementState:
    """Disconnects, randomizes, and reconnects entrances."""
    for shortcut in [
        Shortcut.START_ROOM_PIPE,
        Shortcut.LAKE_PIPE,
        Shortcut.WEST_OF_START_PIPE,
        Shortcut.ACCESS_ELEVATOR_PIPE,
        Shortcut.FAR_WEST_OF_START_PIPE,
        Shortcut.SPILLWAYS_PIPE,
    ]:
        for name, group in [(shortcut, 1), (shortcut.oceanless(), 0)]:
            entrance = world.get_entrance(name)
            entrance.randomization_type = EntranceType.TWO_WAY
            entrance.randomization_group = group
            disconnect_entrance_for_randomization(entrance)

    for shortcut, destination in [
        (Shortcut.START_ROOM_BOOK, WarpDestination.CATHEDRAL_BACK),
        (Shortcut.LOCKER_5_BOOK, WarpDestination.CATHEDRAL_UPPER),
        (Shortcut.CATHEDRAL_BACK_BOOK, WarpDestination.START_ROOM),
        (Shortcut.UPPER_RIGHT_PRISON_CELL_BOOK, WarpDestination.PRISON_CELL3),
        (Shortcut.WINDMILL_101_BOOK, WarpDestination.SKY_LAB),
        (Shortcut.WINDMILL_102_BOOK, WarpDestination.SKY_LAB),
        (Shortcut.WINDMILL_103_BOOK, WarpDestination.SKY_LAB),
        (Shortcut.INITIATION_SITE_BOOK, WarpDestination.START_ROOM),
        (Shortcut.FORGOTTEN_ANNEX_BOOK, WarpDestination.FORGOTTEN_ANNEX),
    ]:
        for shortcut_name, target_name, group in [
            (shortcut, destination, 2),
            (shortcut.oceanless(), destination.oceanless(), 0),
        ]:
            entrance = world.get_entrance(shortcut_name)
            entrance.randomization_type = EntranceType.ONE_WAY
            entrance.randomization_group = group
            disconnect_entrance_for_randomization(entrance, one_way_target_name=target_name)

    def on_connect(state: ERPlacementState, exits: list[Entrance], entrances: list[Entrance]) -> bool:
        """Connects oceanless entrances to match the normal entrances."""
        modified = False
        for exit, entrance in zip(exits, entrances):
            assert isinstance(exit, EchoWeaverEntrance)
            if exit.oceanless_variant:
                if exit.randomization_type == EntranceType.ONE_WAY:
                    target_name = WarpDestination(entrance.name).oceanless()
                else:
                    target_name = Shortcut(entrance.name).oceanless()
                target = state.entrance_lookup.find_target(target_name, group=0)
                # state.connect() handles paired entrances, so the connection may have already been made.
                if target is None and exit.randomization_type == EntranceType.TWO_WAY:
                    continue
                assert target is not None, f"Failed to find paired entrance for {exit.name} ({target_name})"
                state.connect(exit.oceanless_variant, target)
                modified = True
        return modified

    target_group_lookup = bake_target_group_lookup(world, lambda g: [g])
    return randomize_entrances(world, True, target_group_lookup, on_connect=on_connect)


def _update_spoiler_log(world: EchoWeaverWorld, er_state: ERPlacementState) -> None:
    """Records randomized entrances in the spoiler log."""
    recorded = set()
    for (source_name, target_name), entrance in zip(er_state.pairings, er_state.placements):
        # Skip variant entrances and already-recorded paired entrances.
        assert isinstance(entrance, EchoWeaverEntrance)
        if entrance.oceanless_variant is None or target_name in recorded:
            continue

        recorded.add(source_name)
        world.multiworld.spoiler.set_entrance(
            source_name,
            target_name,
            "both" if entrance.randomization_type == EntranceType.TWO_WAY else "entrance",
            world.player,
        )


def _get_er_slot_data(er_state: ERPlacementState) -> dict[str, Any]:
    warp_pipe_values: dict[str, int] = {
        Shortcut.START_ROOM_PIPE: 1,
        Shortcut.LAKE_PIPE: 2,
        Shortcut.WEST_OF_START_PIPE: 3,
        Shortcut.ACCESS_ELEVATOR_PIPE: 4,
        Shortcut.FAR_WEST_OF_START_PIPE: 5,
        Shortcut.SPILLWAYS_PIPE: 6,
    }
    warp_book_values: dict[str, int] = {
        Shortcut.START_ROOM_BOOK: 1,
        Shortcut.LOCKER_5_BOOK: 2,
        Shortcut.CATHEDRAL_BACK_BOOK: 3,
        Shortcut.UPPER_RIGHT_PRISON_CELL_BOOK: 4,
        Shortcut.WINDMILL_101_BOOK: 5,
        Shortcut.WINDMILL_102_BOOK: 6,
        Shortcut.WINDMILL_103_BOOK: 7,
        Shortcut.INITIATION_SITE_BOOK: 8,
        Shortcut.FORGOTTEN_ANNEX_BOOK: 9,
    }
    warp_destination_values: dict[str, int] = {
        WarpDestination.START_ROOM: 1,
        WarpDestination.CATHEDRAL_UPPER: 2,
        WarpDestination.CATHEDRAL_BACK: 3,
        WarpDestination.PRISON_CELL3: 4,
        WarpDestination.SKY_LAB: 5,
        WarpDestination.FORGOTTEN_ANNEX: 6,
    }

    pipes: list[int] = []
    books: list[list[int]] = []
    recorded = set()
    for (source_name, target_name), entrance in zip(er_state.pairings, er_state.placements):
        assert entrance.name == source_name
        # Skip variant entrances.
        assert isinstance(entrance, EchoWeaverEntrance)
        if entrance.oceanless_variant is None:
            continue

        if entrance.randomization_type == EntranceType.TWO_WAY:
            # Skip already-recorded paired connections.
            if target_name in recorded:
                continue
            recorded.add(source_name)
            pipes.append(warp_pipe_values[source_name])
            pipes.append(warp_pipe_values[target_name])
        else:
            books.append([warp_book_values[source_name], warp_destination_values[target_name]])
    return {"glaivePipes": pipes, "warpBooks": books}
