# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from BaseClasses import Location as APLocation

from . import items
from .constants import EventItem, EventLocation, Location, Region
from .options import Goal

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

_LOCATION_NAME_TO_ID = {
    # Calcified Enth locations
    Location.DRAINED_RESERVOIR: 0x100,
    Location.WEST_LAKE_CAVE: 0x101,
    Location.WEST_COMMS_PLINTH: 0x102,
    Location.ABOVE_PUMPHOUSE: 0x103,
    Location.NOVA_AT_LAKE: 0x104,
    Location.CENTRAL_LAKEBED: 0x105,
    Location.CENTRAL_COMMS_PLINTH: 0x106,
    Location.EAST_SHORE_SECRET: 0x107,
    Location.EAST_LAKE_TUNNEL: 0x108,
    Location.EAST_COMMS_PLINTH: 0x109,
    Location.BELOW_EAST_COMMS: 0x10a,
    Location.FLOODED_ARBORETUM: 0x10b,
    Location.VESTRY_SUPPLY_CRATE: 0x10c,
    Location.WASH_PLATEAU: 0x10d,
    Location.WASH_PLINTH: 0x10e,
    Location.ABOVE_CATHEDRAL_GATE: 0x10f,
    Location.CATHEDRAL_BALCONY: 0x110,
    Location.GREAT_LOOM_CONTROL_PLINTH: 0x111,
    Location.CATHEDRAL_GEAR_ROOM: 0x112,
    Location.LOWER_CHAPEL_SECRET: 0x113,
    Location.FORGOTTEN_ANNEX_PLINTH: 0x114,
    Location.FORGOTTEN_ANNEX_SECRET: 0x115,
    Location.CATHEDRAL_DEPTHS_DARK_ROOM: 0x116,
    Location.CATHEDRAL_DEPTHS_SARCOPHAGI: 0x117,
    Location.CATHEDRAL_DEPTHS_PLINTH: 0x118,
    Location.PRISON_BLOCK_PLINTH: 0x119,
    Location.ACCESS_ELEVATOR_PLINTH: 0x11a,
    Location.SPILLWAYS_PLINTH: 0x11b,
    Location.SPILLWAYS_UNLIT_TORCH_ROOM: 0x11c,
    Location.ACCESS_ELEVATOR_SHAFT: 0x11d,
    Location.CENTRAL_SPILLWAYS_SPIKE_ROOM: 0x11e,
    Location.ANCHOR_NODE_VERA_LEDGE: 0x11f,
    Location.SPILLWAYS_LAKEBED_LEFT: 0x120,
    Location.SPILLWAYS_LAKEBED_CENTER: 0x121,
    Location.SPILLWAYS_LAKEBED_RIGHT: 0x122,
    Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL: 0x123,
    Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL: 0x124,
    Location.END_OF_TUTORIAL_SECRET: 0x125,
    Location.ASSEMBLY_PLINTH: 0x126,
    Location.ASSEMBLY_PIT_LEFT: 0x127,
    Location.ASSEMBLY_GATE_CONTROL_PLINTH: 0x128,
    Location.PROTOTYPE_NODE_PLINTH: 0x129,
    Location.LOWER_CHAPEL_SKYBRIDGE: 0x12a,
    Location.OLD_QUARRY_ROAD_PLINTH: 0x12b,
    Location.NEAR_OLD_QUARRY_ROAD_PLINTH: 0x12c,
    Location.WINDMILL_101_CLIMB: 0x12d,
    Location.EARLY_INITIATION_SITE_CLIMB: 0x12e,
    Location.DRIFTING_QUARRY_PLINTH: 0x12f,
    Location.BELOW_DRIFTING_QUARRY_PLINTH: 0x130,
    Location.INITIATION_SITE_PLINTH: 0x131,
    Location.PROTOTYPE_NODE: 0x132,
    Location.TOMB_OF_THE_TRAITOR: 0x133,

    # Remnant of a Weaver locations
    Location.RESERVOIR_ENTRANCE: 0x200,
    Location.EAST_LAKE_DRAINABLE_CAVE: 0x201,
    Location.EAST_COMMS_ALCOVE: 0x202,
    Location.VESTRY_SECRET: 0x203,
    Location.RUPTURE_TUTORIAL: 0x204,
    Location.WASH_CAVE: 0x205,
    Location.ABOVE_CATHEDRAL_ENTRANCE: 0x206,
    Location.CENTRAL_CATHEDRAL_SECRET: 0x207,
    Location.NEAR_ANCHOR_NODE_MERCY: 0x208,
    Location.UPPER_RIGHT_PRISON_CELL: 0x209,
    Location.SPILLWAYS_REMNANT_ROOM: 0x20a,
    Location.SPILLWAYS_CLOSET: 0x20b,
    Location.MID_TUTORIAL_SECRET: 0x20c,
    Location.MONITORING_AND_OBSERVATION: 0x20d,
    Location.ADVANCED_RESEARCH_SECRET: 0x20e,
    Location.PROTOTYPE_NODE_CRATES: 0x20f,
    Location.OLD_QUARRY_ROAD_BASECAMP: 0x210,
    Location.INITIATION_SITE_CLIMB_THORNY_SECRET: 0x211,
    Location.WINDMILL_103_UNDERGROUND_SECRET: 0x212,
    Location.BELOW_INITIATION_SITE: 0x213,

    # Vestige of an Orator locations
    Location.BELOW_WEST_COMMS: 0x300,
    Location.EAST_LAKE_FLOODABLE_CAVE: 0x301,
    Location.WAY_ABOVE_CATHEDRAL_ENTRANCE: 0x302,
    Location.CATHEDRAL_DEPTHS_GRAVE: 0x303,
    Location.CATHEDRAL_DEPTHS_LOCKED_ROOM: 0x304,
    Location.LOWER_RIGHT_PRISON_CELL: 0x305,
    Location.OUTSIDE_RED_ROOM: 0x306,
    Location.LOWER_SPILLWAYS_SECRET: 0x307,
    Location.LOCKER_6: 0x308,
    Location.ASSEMBLY_PIT_RIGHT: 0x309,
    Location.WINDMILL_103_THORNY_SECRET: 0x30a,
    Location.INITIATION_SITE_CLIMB_MIDPOINT: 0x30b,

    # Dewdrop of Enessa locations
    Location.TOWN_HERMIT: 0x400,
    Location.VOS: 0x401,
    Location.NOVA_AT_Z: 0x402,
    Location.TETSA: 0x403,

    # Z's shop
    Location.Z_ASSEMBLY_SHOP_1: 0x500,
    Location.Z_ASSEMBLY_SHOP_2: 0x501,
    Location.Z_SURFACE_SHOP_1: 0x502,
    Location.Z_SURFACE_SHOP_2: 0x503,
    Location.Z_LAKE_SHOP_1: 0x504,
    Location.Z_LAKE_SHOP_2: 0x505,
    Location.Z_CATHEDRAL_SHOP_1: 0x506,
    Location.Z_CATHEDRAL_SHOP_2: 0x507,
    Location.Z_CATHEDRAL_DEPTHS_SHOP_1: 0x508,
    Location.Z_CATHEDRAL_DEPTHS_SHOP_2: 0x509,
    Location.Z_SKY_SHOP_1: 0x50a,
    Location.Z_SKY_SHOP_2: 0x50b,
    Location.Z_SPILLWAYS_SHOP_1: 0x50c,
    Location.Z_SPILLWAYS_SHOP_2: 0x50d,

    # Randomizer-specific locations
    Location.START_ROOM: 0x600,
    Location.SLIDE_TUTORIAL: 0x601,
    Location.ADVANCED_RESEARCH_LOOP: 0x602,
}
LOCATION_NAME_TO_ID = {k.value: v for k, v in _LOCATION_NAME_TO_ID.items()}

_LOCATION_NAME_GROUPS = {
    # Location-based groups
    "Arboretum": {
        Location.FLOODED_ARBORETUM,
        Location.RUPTURE_TUTORIAL,
        Location.VESTRY_SECRET,
        Location.VESTRY_SUPPLY_CRATE,
    },
    "Assembly": {
        Location.ADVANCED_RESEARCH_LOOP,
        Location.ADVANCED_RESEARCH_SECRET,
        Location.ASSEMBLY_GATE_CONTROL_PLINTH,
        Location.ASSEMBLY_PIT_LEFT,
        Location.ASSEMBLY_PIT_RIGHT,
        Location.ASSEMBLY_PLINTH,
        Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL,
        Location.END_OF_TUTORIAL_SECRET,
        Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL,
        Location.LOCKER_6,
        Location.MID_TUTORIAL_SECRET,
        Location.MONITORING_AND_OBSERVATION,
        Location.PROTOTYPE_NODE,
        Location.PROTOTYPE_NODE_CRATES,
        Location.PROTOTYPE_NODE_PLINTH,
        Location.SLIDE_TUTORIAL,
        Location.START_ROOM,
    },
    "Cathedral Courtyard": {
        Location.ABOVE_CATHEDRAL_ENTRANCE,
        Location.ABOVE_CATHEDRAL_GATE,
        Location.WAY_ABOVE_CATHEDRAL_ENTRANCE,
    },
    "Cathedral Depths": {
        Location.CATHEDRAL_DEPTHS_DARK_ROOM,
        Location.CATHEDRAL_DEPTHS_GRAVE,
        Location.CATHEDRAL_DEPTHS_LOCKED_ROOM,
        Location.CATHEDRAL_DEPTHS_PLINTH,
        Location.CATHEDRAL_DEPTHS_SARCOPHAGI,
        Location.FORGOTTEN_ANNEX_PLINTH,
        Location.FORGOTTEN_ANNEX_SECRET,
        Location.NEAR_ANCHOR_NODE_MERCY,
        Location.NOVA_AT_Z,
        Location.TOMB_OF_THE_TRAITOR,
    },
    "Cathedral of the Loom": {
        Location.CATHEDRAL_BALCONY,
        Location.CATHEDRAL_GEAR_ROOM,
        Location.CENTRAL_CATHEDRAL_SECRET,
        Location.GREAT_LOOM_CONTROL_PLINTH,
    },
    "The Drifting Quarry": {
        Location.BELOW_DRIFTING_QUARRY_PLINTH,
        Location.BELOW_INITIATION_SITE,
        Location.DRIFTING_QUARRY_PLINTH,
        Location.EARLY_INITIATION_SITE_CLIMB,
        Location.INITIATION_SITE_CLIMB_MIDPOINT,
        Location.INITIATION_SITE_CLIMB_THORNY_SECRET,
        Location.INITIATION_SITE_PLINTH,
        Location.NEAR_OLD_QUARRY_ROAD_PLINTH,
        Location.OLD_QUARRY_ROAD_BASECAMP,
        Location.OLD_QUARRY_ROAD_PLINTH,
        Location.TETSA,
        Location.WINDMILL_101_CLIMB,
        Location.WINDMILL_103_THORNY_SECRET,
        Location.WINDMILL_103_UNDERGROUND_SECRET,
    },
    "Lake Elymere": {
        Location.ABOVE_PUMPHOUSE,
        Location.BELOW_EAST_COMMS,
        Location.BELOW_WEST_COMMS,
        Location.CENTRAL_COMMS_PLINTH,
        Location.CENTRAL_LAKEBED,
        Location.DRAINED_RESERVOIR,
        Location.EAST_COMMS_ALCOVE,
        Location.EAST_COMMS_PLINTH,
        Location.EAST_LAKE_DRAINABLE_CAVE,
        Location.EAST_LAKE_FLOODABLE_CAVE,
        Location.EAST_LAKE_TUNNEL,
        Location.EAST_SHORE_SECRET,
        Location.NOVA_AT_LAKE,
        Location.RESERVOIR_ENTRANCE,
        Location.WEST_COMMS_PLINTH,
        Location.WEST_LAKE_CAVE,
    },
    "Lower Chapel": {
        Location.LOWER_CHAPEL_SECRET,
        Location.LOWER_CHAPEL_SKYBRIDGE,
    },
    "Prison Block": {
        Location.LOWER_RIGHT_PRISON_CELL,
        Location.PRISON_BLOCK_PLINTH,
        Location.UPPER_RIGHT_PRISON_CELL,
    },
    "Spillways": {
        Location.ACCESS_ELEVATOR_PLINTH,
        Location.ACCESS_ELEVATOR_SHAFT,
        Location.ANCHOR_NODE_VERA_LEDGE,
        Location.CENTRAL_SPILLWAYS_SPIKE_ROOM,
        Location.LOWER_SPILLWAYS_SECRET,
        Location.OUTSIDE_RED_ROOM,
        Location.SPILLWAYS_CLOSET,
        Location.SPILLWAYS_LAKEBED_CENTER,
        Location.SPILLWAYS_LAKEBED_LEFT,
        Location.SPILLWAYS_LAKEBED_RIGHT,
        Location.SPILLWAYS_PLINTH,
        Location.SPILLWAYS_REMNANT_ROOM,
        Location.SPILLWAYS_UNLIT_TORCH_ROOM,
    },
    "The Wash": {
        Location.WASH_CAVE,
        Location.WASH_PLATEAU,
        Location.WASH_PLINTH,
    },

    # Activity-based groups
    "Plinths": {
        Location.ACCESS_ELEVATOR_PLINTH,
        Location.ASSEMBLY_GATE_CONTROL_PLINTH,
        Location.ASSEMBLY_PLINTH,
        Location.CATHEDRAL_DEPTHS_PLINTH,
        Location.CENTRAL_COMMS_PLINTH,
        Location.DRIFTING_QUARRY_PLINTH,
        Location.EAST_COMMS_PLINTH,
        Location.FORGOTTEN_ANNEX_PLINTH,
        Location.GREAT_LOOM_CONTROL_PLINTH,
        Location.INITIATION_SITE_PLINTH,
        Location.OLD_QUARRY_ROAD_PLINTH,
        Location.PRISON_BLOCK_PLINTH,
        Location.PROTOTYPE_NODE_PLINTH,
        Location.SPILLWAYS_PLINTH,
        Location.WASH_PLINTH,
        Location.WEST_COMMS_PLINTH,
    },
    "Quest Rewards": {
        Location.NOVA_AT_LAKE,
        Location.NOVA_AT_Z,
        Location.TETSA,
        Location.TOWN_HERMIT,
        Location.VOS,
    },
    "Z's Shop": {
        Location.Z_ASSEMBLY_SHOP_1,
        Location.Z_ASSEMBLY_SHOP_2,
        Location.Z_SURFACE_SHOP_1,
        Location.Z_SURFACE_SHOP_2,
        Location.Z_LAKE_SHOP_1,
        Location.Z_LAKE_SHOP_2,
        Location.Z_CATHEDRAL_SHOP_1,
        Location.Z_CATHEDRAL_SHOP_2,
        Location.Z_CATHEDRAL_DEPTHS_SHOP_1,
        Location.Z_CATHEDRAL_DEPTHS_SHOP_2,
        Location.Z_SKY_SHOP_1,
        Location.Z_SKY_SHOP_2,
        Location.Z_SPILLWAYS_SHOP_1,
        Location.Z_SPILLWAYS_SHOP_2,
    }
}
LOCATION_NAME_GROUPS = {k: {loc.value for loc in v} for k, v in _LOCATION_NAME_GROUPS.items()}


class EchoWeaverLocation(APLocation):
    """Location subclass for Echo Weaver."""
    game = "Echo Weaver"


def create_all_locations(world: EchoWeaverWorld) -> None:
    """Adds all Echo Weaver locations to the multiworld."""
    _create_regular_locations(world)
    _create_events(world)


def _create_regular_locations(world: EchoWeaverWorld) -> None:
    """Adds all regular Echo Weaver locations to the multiworld."""
    mapping = {
        Region.ACCESS_ELEVATOR.oceanless(): [
            Location.ACCESS_ELEVATOR_PLINTH,
        ],
        Region.ACCESS_ELEVATOR_SHAFT_BOTTOM: [
            Location.ACCESS_ELEVATOR_SHAFT,
        ],
        Region.ADVANCED_RESEARCH: [
            Location.ADVANCED_RESEARCH_SECRET,
        ],
        Region.ASSEMBLY: [
            Location.ASSEMBLY_PIT_LEFT,
            Location.ASSEMBLY_PIT_RIGHT,
            Location.END_OF_TUTORIAL_SECRET,
            Location.MID_TUTORIAL_SECRET,
            Location.MONITORING_AND_OBSERVATION,
        ],
        Region.ASSEMBLY.oceanless(): [
            Location.ASSEMBLY_PLINTH,
        ],
        Region.CATHEDRAL_DEPTHS_ANCHOR_NODE: [
            Location.NEAR_ANCHOR_NODE_MERCY,
        ],
        Region.CATHEDRAL_DEPTHS_GRAVE: [
            Location.CATHEDRAL_DEPTHS_GRAVE,
            Location.TOMB_OF_THE_TRAITOR,
        ],
        Region.CATHEDRAL_DEPTHS_LOOP: [
            Location.CATHEDRAL_DEPTHS_DARK_ROOM,
            Location.CATHEDRAL_DEPTHS_LOCKED_ROOM,
            Location.CATHEDRAL_DEPTHS_SARCOPHAGI,
        ],
        Region.CATHEDRAL_DEPTHS_LOOP.oceanless(): [
            Location.CATHEDRAL_DEPTHS_PLINTH,
        ],
        Region.CATHEDRAL_ENTRANCE_1: [
            Location.ABOVE_CATHEDRAL_ENTRANCE,
            Location.ABOVE_CATHEDRAL_GATE,
        ],
        Region.CATHEDRAL_ENTRANCE_2: [
            Location.WAY_ABOVE_CATHEDRAL_ENTRANCE,
        ],
        Region.CATHEDRAL_ENTRANCE_3: [
            Location.CATHEDRAL_BALCONY,
        ],
        Region.CATHEDRAL_MAIN_SECRET: [
            Location.CENTRAL_CATHEDRAL_SECRET,
        ],
        Region.CATHEDRAL_UPPER: [
            Location.CATHEDRAL_GEAR_ROOM,
        ],
        Region.CATHEDRAL_UPPER.oceanless(): [
            Location.GREAT_LOOM_CONTROL_PLINTH,
        ],
        Region.FORGOTTEN_ANNEX: [
            Location.FORGOTTEN_ANNEX_SECRET,
            Location.NOVA_AT_Z,
        ],
        Region.FORGOTTEN_ANNEX.oceanless(): [
            Location.FORGOTTEN_ANNEX_PLINTH,
        ],
        Region.INITIATION_SITE: [
            Location.BELOW_INITIATION_SITE,
        ],
        Region.INITIATION_SITE.oceanless(): [
            Location.INITIATION_SITE_PLINTH,
        ],
        Region.LAKE_CENTRAL: [
            Location.EAST_LAKE_DRAINABLE_CAVE,
            Location.EAST_LAKE_FLOODABLE_CAVE,
            Location.EAST_SHORE_SECRET,
        ],
        Region.LAKE_CENTRAL.oceanless(): [
            Location.CENTRAL_COMMS_PLINTH,
        ],
        Region.LAKE_EAST: [
            Location.BELOW_EAST_COMMS,
            Location.EAST_COMMS_ALCOVE,
            Location.RUPTURE_TUTORIAL,
        ],
        Region.LAKE_EAST.oceanless(): [
            Location.EAST_COMMS_PLINTH,
        ],
        Region.LAKE_EAST_TUNNEL: [
            Location.EAST_LAKE_TUNNEL,
        ],
        Region.LAKE_WEST: [
            Location.ABOVE_PUMPHOUSE,
            Location.BELOW_WEST_COMMS,
            Location.CENTRAL_LAKEBED,
            Location.NOVA_AT_LAKE,
            Location.WEST_LAKE_CAVE,
        ],
        Region.LAKE_WEST.oceanless(): [
            Location.WEST_COMMS_PLINTH,
        ],
        Region.LOWER_CHAPEL: [
            Location.LOWER_CHAPEL_SECRET,
            Location.LOWER_CHAPEL_SKYBRIDGE,
        ],
        Region.LOWER_CHAPEL.oceanless(): [
            Location.ASSEMBLY_GATE_CONTROL_PLINTH,
        ],
        Region.OLD_QUARRY_ROAD_LOWER: [
            Location.OLD_QUARRY_ROAD_BASECAMP,
        ],
        Region.OLD_QUARRY_ROAD_UPPER: [
            Location.NEAR_OLD_QUARRY_ROAD_PLINTH,
        ],
        Region.OLD_QUARRY_ROAD_UPPER.oceanless(): [
            Location.OLD_QUARRY_ROAD_PLINTH,
        ],
        Region.PRISON_BLOCK.oceanless(): [
            Location.PRISON_BLOCK_PLINTH,
        ],
        Region.PRISON_CELL_1: [
            Location.UPPER_RIGHT_PRISON_CELL,
        ],
        Region.PRISON_CELL_3: [
            Location.LOWER_RIGHT_PRISON_CELL,
        ],
        Region.PROTOTYPE_NODE_LOWER: [
            Location.PROTOTYPE_NODE,
        ],
        Region.PROTOTYPE_NODE_LOWER.oceanless(): [
            Location.PROTOTYPE_NODE_PLINTH,
        ],
        Region.PROTOTYPE_NODE_UPPER: [
            Location.PROTOTYPE_NODE_CRATES,
        ],
        Region.REFUGE: [
            Location.TOWN_HERMIT,
            Location.VOS,
        ],
        Region.RESERVOIR: [
            Location.DRAINED_RESERVOIR,
            Location.RESERVOIR_ENTRANCE,
        ],
        Region.SKY: [
            Location.EARLY_INITIATION_SITE_CLIMB,
            Location.INITIATION_SITE_CLIMB_MIDPOINT,
            Location.INITIATION_SITE_CLIMB_THORNY_SECRET,
            Location.TETSA,
            Location.WINDMILL_101_CLIMB,
            Location.WINDMILL_103_THORNY_SECRET,
            Location.WINDMILL_103_UNDERGROUND_SECRET,
        ],
        Region.SPILLWAYS_1: [
            Location.OUTSIDE_RED_ROOM,
            Location.SPILLWAYS_UNLIT_TORCH_ROOM,
        ],
        Region.SPILLWAYS_1.oceanless(): [
            Location.SPILLWAYS_PLINTH,
        ],
        Region.SPILLWAYS_2: [
            Location.SPILLWAYS_REMNANT_ROOM,
        ],
        Region.SPILLWAYS_3: [
            Location.CENTRAL_SPILLWAYS_SPIKE_ROOM,
        ],
        Region.SPILLWAYS_4: [
            Location.LOWER_SPILLWAYS_SECRET,
            Location.SPILLWAYS_CLOSET,
        ],
        Region.SPILLWAYS_ACCESS_1: [
            Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL,
            Location.LOCKER_6,
        ],
        Region.SPILLWAYS_ACCESS_3: [
            Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL,
        ],
        Region.SPILLWAYS_ANCHOR_NODE: [
            Location.SPILLWAYS_LAKEBED_CENTER,
            Location.SPILLWAYS_LAKEBED_LEFT,
            Location.SPILLWAYS_LAKEBED_RIGHT,
        ],
        Region.SPILLWAYS_CORPSE: [
            Location.ANCHOR_NODE_VERA_LEDGE,
        ],
        Region.VESTRY: [
            Location.FLOODED_ARBORETUM,
            Location.VESTRY_SECRET,
            Location.VESTRY_SUPPLY_CRATE,
        ],
        Region.WASH_EAST: [
            Location.WASH_CAVE,
        ],
        Region.WASH_PLATEAU: [
            Location.WASH_PLATEAU,
        ],
        Region.WASH_WEST.oceanless(): [
            Location.WASH_PLINTH,
        ],
        Region.WINDMILL_103: [
            Location.BELOW_DRIFTING_QUARRY_PLINTH,
        ],
        Region.WINDMILL_103.oceanless(): [
            Location.DRIFTING_QUARRY_PLINTH,
        ],
    }
    if world.options.shuffle_shop.value:
        mapping[Region.ASSEMBLY].extend([
            Location.Z_ASSEMBLY_SHOP_1,
            Location.Z_ASSEMBLY_SHOP_2,
        ])
        mapping[Region.REFUGE].extend([
            Location.Z_SURFACE_SHOP_1,
            Location.Z_SURFACE_SHOP_2,
        ])
        mapping[Region.LAKE_WEST].extend([
            Location.Z_LAKE_SHOP_1,
            Location.Z_LAKE_SHOP_2,
        ])
        mapping.setdefault(Region.CATHEDRAL_BACK, []).extend([
            Location.Z_CATHEDRAL_SHOP_1,
            Location.Z_CATHEDRAL_SHOP_2,
        ])
        mapping[Region.FORGOTTEN_ANNEX].extend([
            Location.Z_CATHEDRAL_DEPTHS_SHOP_1,
            Location.Z_CATHEDRAL_DEPTHS_SHOP_2,
        ])
        mapping[Region.SKY].extend([
            Location.Z_SKY_SHOP_1,
            Location.Z_SKY_SHOP_2,
        ])
        mapping.setdefault(Region.SPILLWAYS_Z, []).extend([
            Location.Z_SPILLWAYS_SHOP_1,
            Location.Z_SPILLWAYS_SHOP_2,
        ])
    if world.options.additional_early_locations.value:
        mapping[Region.ASSEMBLY].extend([
            Location.START_ROOM,
            Location.SLIDE_TUTORIAL,
            Location.ADVANCED_RESEARCH_LOOP
        ])
    for region, locations in mapping.items():
        world.get_region(region).add_locations({loc: LOCATION_NAME_TO_ID[loc] for loc in locations})


def _create_events(world: EchoWeaverWorld) -> None:
    """Adds all event locations and items to the multiworld."""
    events = [
        (Region.ASSEMBLY, EventLocation.MONITORING_AND_OBSERVATION_CONSOLE, EventItem.ASSEMBLY_ELEVATOR_CODE),
        (Region.LAKE_WEST, EventLocation.PUMPHOUSE, EventItem.PUMPHOUSE_FIXED),
        (Region.LAKE_WEST, EventLocation.WEST_COMMS_RECORDING, EventItem.SPILLWAYS_ELEVATOR_CODE),
        (Region.LAKE_WEST, EventLocation.PUMPHOUSE_YELLOW_LORE, EventItem.PUMPHOUSE_PIPE1_CODE),
        (Region.LAKE_WEST, EventLocation.PUMPHOUSE_RED_LORE, EventItem.PUMPHOUSE_PIPE2_CODE),
        (Region.LAKE_WEST, EventLocation.PUMPHOUSE_GREEN_LORE, EventItem.PUMPHOUSE_PIPE3_CODE),
        (Region.LAKE_WEST, EventLocation.PUMPHOUSE_BLUE_LORE, EventItem.PUMPHOUSE_PIPE4_CODE),
    ]
    if world.options.goal.value in [Goal.option_break_the_cycle, Goal.option_better_with_friends]:
        events.extend([
            (
                Region.CATHEDRAL_DEPTHS_ANCHOR_NODE,
                EventLocation.ANCHOR_NODE_MERCY,
                EventItem.ANCHOR_NODE_MERCY_BRIDGED,
            ),
            (Region.SKY, EventLocation.ANCHOR_NODE_JURAT, EventItem.ANCHOR_NODE_JURAT_BRIDGED),
            (Region.SPILLWAYS_ANCHOR_NODE, EventLocation.ANCHOR_NODE_VERA, EventItem.ANCHOR_NODE_VERA_BRIDGED),
            (Region.VIVARY, EventLocation.RELIC_DOOR, EventItem.VICTORY),
        ])
    elif world.options.goal.value == Goal.option_seed_hunt:
        events.extend([
            (Region.RESERVOIR, EventLocation.IVO, EventItem.VICTORY),
        ])
    for region, location, name in events:
        world.get_region(region).add_event(
            location, name, location_type=EchoWeaverLocation, item_type=items.EchoWeaverItem
        )
