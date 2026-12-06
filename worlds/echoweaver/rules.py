# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from rule_builder.options import OptionFilter
from rule_builder.rules import And, Has, HasAll, Rule, True_

from .constants import EventItem, EventLocation, Item, Location
from . import options

if TYPE_CHECKING:
    from .world import EchoWeaverWorld


_HAS_GLAIVE = Has(Item.GLAIVE)
_HAS_RUPTURE = Has(Item.RUPTURE)
_HAS_FOLD = Has(Item.REVELATION_OF_FOLDING)
_HAS_OCEAN = Has(Item.REVELATION_OF_NEXUS)

_CAN_GLAIVE_GRAPPLE = HasAll(Item.GLAIVE, Item.GRAPPLE)
_CAN_GLAIVE_WARP = HasAll(Item.GLAIVE, Item.REVELATION_OF_FOLDING)
# _CAN_RUPTURE = HasAll(Item.GLAIVE, Item.RUPTURE)
_CAN_BREAK_TIME = Has(Item.REVELATION_OF_UNBINDING)

_CAN_BURST = Has(Item.REVELATION_OF_AMPLIFICATION)
_CAN_DOUBLE_JUMP = Has(Item.DOUBLE_JUMP)
_CAN_WALL_JUMP = Has(Item.WALL_JUMP)
_CAN_GRAPPLE = Has(Item.GRAPPLE)
_CAN_LIGHT_GLAIVE = _HAS_GLAIVE & Has(Item.REVELATION_OF_TWIN_SIGHT) & (_CAN_GRAPPLE | _CAN_BREAK_TIME)


def _Trick(name: str) -> OptionFilter:
    """Helper to create a logic trick OptionFilter."""
    return OptionFilter(options.LogicTricks, name, operator="contains")


def set_all_rules(world: EchoWeaverWorld) -> None:
    _set_all_entrance_rules(world)
    _set_all_location_rules(world)
    _set_completion_condition(world)


def _set_all_entrance_rules(world: EchoWeaverWorld) -> None:
    # All location rules are currently relative to the origin. Eventually
    # we'll migrate most of the logic to entrance rules to reduce duplication.
    rules: list[tuple[str, str, Rule]] = []
    for src, dst, rule in rules:
        world.set_rule(world.get_entrance(f"{src} to {dst}"), rule)

    # NOTE: When adding location rules, it's possible -- but very difficult -- to escape the upper or back of Cathedral
    # without The Path.
    # Should be a trick to only need: Double Jump, Rupture, Glaive, and Grapple.
    # Adding Folding should put it back in logic.


def _set_all_location_rules(world: EchoWeaverWorld) -> None:
    for location, rule in [
        (
            Location.DRAINED_RESERVOIR,
            # You need to get up the thing, plus rupture the wall. Any combination works
            # But you need wall jump if you don't have glaive
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # With Folding, you need to get up to the piece, which requires only burst or grapple
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.WEST_LAKE_CAVE,
            # Little puzzle, need to jump glaiveless, so no just Grapple
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.WEST_COMMS_PLINTH,
            # Either Fold in and jump
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # Or come via the top
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Only glaive warping is required with a trick.
            And(_CAN_GLAIVE_WARP, options=[_Trick(options.LogicTrick.WEST_COMMS_PLINTH_GLAIVE_WARP)])
        ),
        (
            Location.ABOVE_PUMPHOUSE,
            # Fold in, move on
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Two moves to access the area plus break
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Two moves plus burst
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Ocean to Central Comms, then wait for the lake to drain.
            (_HAS_OCEAN & _CAN_DOUBLE_JUMP & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            (_HAS_OCEAN & _CAN_BURST & _CAN_GLAIVE_GRAPPLE)
        ),
        (
            Location.NOVA_AT_LAKE,
            # Glaive up to town, Banish Nova, Drop down the hole, open the dark room, throw the glaive back to refuge,
            # Go to top of cathedral, , walk down to courtyard, Banish Nova, warp back to refuge, banish nova again,
            # warp to pipe, walk off the pier
            (_HAS_GLAIVE & _HAS_FOLD) |
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Glaiveless to Courtyard, Wait for nova to come, banish her, path to town, banish her, path to lake, find
            # her.
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake via Ocean, find
            # her
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake via Ocean, find
            # her
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE) |
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake via Ocean, find
            # her
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE)
        ),
        (
            Location.CENTRAL_LAKEBED,
            # Fold plus any move
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Two moves to access the area plus break
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Take Ocean to Central Comms, then wait for the lake to drain
            (_HAS_OCEAN & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE))
        ),
        (
            Location.CENTRAL_COMMS_PLINTH,
            # Methods to get Ivo seed there, then fold in
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            # If not folding in, you have to bring a bloom
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.EAST_SHORE_SECRET,
            # Minimum requirements
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.EAST_LAKE_TUNNEL,
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Normal pathing + Rupture
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Add Glaive to glaiveless, remove double jump
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.EAST_COMMS_PLINTH,
            # Fold in and Break through
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Everything else is just complete it like normal
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),
        (
            Location.BELOW_EAST_COMMS,
            # You can just do it, throw the glaive when at the bottom
            (_HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Either Burst or Grapple can be used, just have to get here
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),
        (
            Location.FLOODED_ARBORETUM,
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Work Backwards using death warps from Central Comms
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Coming From Spawn, beat the gate, escort the bloom
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.VESTRY_SUPPLY_CRATE,
            # Get to Vestry, use a movement to get to the roll
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless, plus glaive
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Work Backwards using death warps from Central Comms
            (_CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.WASH_PLATEAU,
            # From Refuge, just do the normal path
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Or From top of cathedral
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # From top of Cathedral
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_GLAIVE)
        ),
        (
            Location.WASH_PLINTH,
            # Just do it
            (_HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),
        (
            Location.ABOVE_CATHEDRAL_GATE,
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Top of Cathedral, on balcony, land on balcony, jump towards courtyard, land on a thing, parkour
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE) |
            # Top of Cathedral, just to courtyard, pull yourself up, parkour, double jump to win
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.CATHEDRAL_BALCONY,
            # Go to top of Cathedral. On balcony, land ON the balcony
            (_CAN_BURST & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.GREAT_LOOM_CONTROL_PLINTH,
            # Top of Cathedral, go down a floor, grab the key, warp up, Do the room.
            (_HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME) |
            # Top of Cathedral, ferrying bloom. Use Bloom, Go up middle shaft
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.CATHEDRAL_GEAR_ROOM,
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Go to the top, do the jump puzzle
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            # If you have Folding, you literally just throw right after the book
            (_HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.LOWER_CHAPEL_SECRET,
            # Glaiveless pathing
            (_CAN_BURST & _CAN_BREAK_TIME) |
            # Ocean Pathing
            (_CAN_BURST & _HAS_OCEAN) |
            # Dying in front of Verrik Spawns your corpse up, so you don't need wall jump
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN) |
            # Ocean Pathing with Glaive
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            # With the sync, just normal pathing to the secret
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.FORGOTTEN_ANNEX_PLINTH,
            # Only option for In Bounds
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.FORGOTTEN_ANNEX_SECRET,
            # Only Option
            (_CAN_BURST & _CAN_BREAK_TIME),
        ),
        (
            Location.CATHEDRAL_DEPTHS_DARK_ROOM,
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # With folding, you can use either ability, keep moving, and throw the glaive above the warp
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # To use grapple, you'd need break time for the first room to get past the jump from below
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # If starting with the Glaive, you'll need either two abilities
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            # Or Break Time
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # And you need wall Jump if you have double jump
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.CATHEDRAL_DEPTHS_SARCOPHAGI,
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # With folding, you can use either ability, keep moving, and throw the glaive above the warp
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # To use grapple, you'd need break time for the first room to get past the jump from below
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # If starting with the Glaive, you'll need either two abilities
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            # Or Break Time
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # And you need wall Jump if you have double jump
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.CATHEDRAL_DEPTHS_PLINTH,
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # With folding, you can use either ability, keep moving, and throw the glaive above the warp
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # To use grapple, you'd need break time for the first room to get past the jump from below
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # If starting with the Glaive, you'll need either two abilities
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            # Or Break Time
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # And you need wall Jump if you have double jump
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.PRISON_BLOCK_PLINTH,
            # Glaive gets you to the top of the cathedral. With Folding, you just go to the right. With Recall, you
            # take the paternost down. Solving the jumping puzzle can be done with any basic movement, double jump
            # requires wall jump to clear the jump above the key. Prison itself is solvable with any basic movement.
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless, Pathing to elevator, clear the gap, go down grab a bloom, go to the top, cross the long
            # line, go down, burst your way through
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.ACCESS_ELEVATOR_PLINTH,
            # Using routing from the book, go the LONG way to spillways, jump the gap
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Basics + way across spike pit
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.SPILLWAYS_PLINTH,
            # Don't believe there is any way to get a Bloom here using less abilites
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.SPILLWAYS_UNLIT_TORCH_ROOM,
            # Only one method in
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.ACCESS_ELEVATOR_SHAFT,
            # Either long way without folding, or just fold in
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.CENTRAL_SPILLWAYS_SPIKE_ROOM,
            # Long way, or Fold in, plus a method to get the water lowered
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.ANCHOR_NODE_VERA_LEDGE,
            # Either Corpse Warp plus height to make it up
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            # Long Way
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Fold In
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.SPILLWAYS_LAKEBED_LEFT,
            # Corpse Warp, Churn, Warp to your corpse
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            # Fold In, grab the bloom from the corpse in spillways
            (_CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Long Way, grab the bloom from the corpse in spillways
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.SPILLWAYS_LAKEBED_CENTER,
            # Corpse Warp, Churn, Warp to your corpse
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            # Fold In, grab the bloom from the corpse in spillways
            (_CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Long Way, grab the bloom from the corpse in spillways
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.SPILLWAYS_LAKEBED_RIGHT,
            # Corpse Warp, Churn, Warp to your corpse
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _CAN_LIGHT_GLAIVE) |
            # Fold In, grab the bloom from the corpse in spillways
            (_CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Long Way, grab the bloom from the corpse in spillways
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL,
            # Glaive open the left, you have to rupture the left wall. Then just make it over a small bump with your
            # own flavour
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL,
            # Enter the room to the left by breaking it. Enter top area with break + burst or folding.
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.END_OF_TUTORIAL_SECRET,
            # Double and Burst let you do tutorial area,
            (_CAN_DOUBLE_JUMP) |
            (_CAN_BURST) |
            # Glaive Grapple lets you do the tutorial
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            # Wall Jump lets you get to the room with the switch, Ocean lets you corpse warp and get height
            (_CAN_WALL_JUMP & _HAS_OCEAN) |
            # Folding lets you go to Refuge, fall down, use the platform, roll in, hurl your glaive into the platform,
            # roll back to the prior room, fall down, then warp with height
            (_HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.ASSEMBLY_PLINTH,
            # Folding or Rupture needed to trigger removing the red wall. Wall Jump needed to get up column,
            # Burst/Double Jump needed to make the last jump at the end
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # Break time + Burst gets you into the area. Glaive Grapple or Wall Jump makes it up the column
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.ASSEMBLY_GATE_CONTROL_PLINTH,
            # Burst from first room, use elevator, Break through gate.
            (_CAN_BURST & _CAN_BREAK_TIME) |
            # Break Time or Sync needed to beat the gate. Double Jump or Grapple needed to get height. Burst can be
            # used if using Sync
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.PROTOTYPE_NODE_PLINTH,
            # Recall needed if using the normal path. Double Jump+Wall Jump or Burst needed to make it up in the maze
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE) |
            (_CAN_BURST & _HAS_GLAIVE) |
            # Go to initial sync, drop glaive to second sync, warp right, open, throw right, warp right, roll left,
            # throw left, warp to glaive, drop glaive, roll right, warp to glaive, do the plinth as normal
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.LOWER_CHAPEL_SKYBRIDGE,
            # Make it past the Door, then go down, either rupture or break burst
            (_HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_BREAK_TIME) |
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.OLD_QUARRY_ROAD_PLINTH,
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME) |
            # Ocean up, use the sync point
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.NEAR_OLD_QUARRY_ROAD_PLINTH,
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME) |
            (_CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME)
        ),
        (
            Location.WINDMILL_101_CLIMB,
            # Ocean up, grab the bloom, Go up a bit, throw the glaive to the left, grab the bloom, warp to the glaive,
            # break midair
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Ocean up, Sync, churn, grab a bloom, warp to sync, Go up a bit, throw the glaive to the left, grab the
            # bloom, warp to the glaive, break midair
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Ocean up, you can jump the trees, till the grapple, Chain grapple, glaive grapple to the left
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            # Ocean up, grabbing a bloom on the way. Jump the trees till you can grapple. Grapple onto the jellyfish,
            # break, walk
            (_CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME) |
            # Ferry Bloom from top of cathedral, bloom into lower quarry. Parkour up to the corpse, bloom to the main
            # area, you have enough time to burst up a bit and make it to the Enth
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.EARLY_INITIATION_SITE_CLIMB,
            # Warp up, Jump your way over, double jump and burst up, throw right, lodge it in the jellyfish
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            # Warp up, jump over doing a long jump to make the grapple
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME) |
            # Ocean and climb up.
            (_HAS_OCEAN & _CAN_BURST & _CAN_GRAPPLE & _CAN_DOUBLE_JUMP)
        ),
        (
            Location.DRIFTING_QUARRY_PLINTH,
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.BELOW_DRIFTING_QUARRY_PLINTH,
            # You can chuck from on top of the balcony left and get right there
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # Get Below the target, Double Jump or Wall jump, Burst up, Grapple, repeat
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),
        (
            Location.INITIATION_SITE_PLINTH,
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.PROTOTYPE_NODE,
            # Same as the plinth, you just get to ferry a bloom
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),

        # Remnant of a Weaver locations
        (
            Location.RESERVOIR_ENTRANCE,
            # You need to get up the thing, plus rupture the wall. Any combination works
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # But you need wall jump if you don't have glaive
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Ladder up the wall, ladder up towards the right bug, facetank and just jump over his next charge, then
            # either grapple or burst up, or fold up and cancel with double jump
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.EAST_LAKE_DRAINABLE_CAVE,
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # Letting you ferry a Bloom
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_OCEAN & _CAN_BREAK_TIME) |
            # Need recall since you can't ferry both bloom and glaive
            (_CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Folding plus a single move and break to beat the water
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Single move plus folding and rupture
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Or you can just get down there with Rupture from above
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.EAST_COMMS_ALCOVE,
            # Folding Plus Rupture
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Glaiveless, plus glaive
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.VESTRY_SECRET,
            # From Spawn, just go up to it
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Work Backwards using death warps from Central Comms
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.RUPTURE_TUTORIAL,
            # Doing the Rupture tutorial
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.WASH_CAVE,
            # From Cathedral Top
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Note: This thin wall in NOT Breakable, so this is the only path
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.ABOVE_CATHEDRAL_ENTRANCE,
            # Cathedral top, stand on balcony, hit it on the way down
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.CENTRAL_CATHEDRAL_SECRET,
            # Here's a fun one. Warp to the top of the cathedral. Go down, drop the boxes, go towards Z's room, book
            # warp and return
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE) |
            # That will force the map to reset, but the Cathedral box despawns the top box, so you now have access.]
            # Just jump back, rupture it open, Profit
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            # If flinging is considered “glitch”, the path is open the door to the right, go back to the paternost, do
            # the jump puzzle up there, book and back
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Can be done via the prison trap. If you come while he is in the prison, you can pre-set the glaive, and
            # not require recall
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.NEAR_ANCHOR_NODE_MERCY,
            # Minimum requirements, just fall from above, grabbing a spare from the nexus if needed
            (_CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.UPPER_RIGHT_PRISON_CELL,
            # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and burst
            # right. You can then burst under that big gear, and then fall down, and burst into the cell itself
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You can
            # burst, and jump to get up to the top
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            # Just bring a bloom to the room.
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.SPILLWAYS_REMNANT_ROOM,
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.SPILLWAYS_CLOSET,
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.MID_TUTORIAL_SECRET,
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.MONITORING_AND_OBSERVATION,
            # Go to M&O, wall jump to the end, use height to get in
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) |
            (_CAN_WALL_JUMP & _CAN_BURST) |
            # Use the grapple Points, and since you still can't get in via just the grapple point, extra height
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE) |
            (_CAN_BURST & _CAN_GRAPPLE) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            # Be immune to damage, walk over the spikes, the jump in
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME) |
            (_CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.ADVANCED_RESEARCH,
            # Go up elevator, drop down, get on the other side of the box
            (_CAN_DOUBLE_JUMP) |
            (_CAN_WALL_JUMP) |
            (_CAN_BURST) |
            (_HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE) |
            (_HAS_OCEAN)
        ),
        (
            Location.PROTOTYPE_NODE_CRATES,
            # Make it to the secret area, beat the secret area
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.OLD_QUARRY_ROAD_BASECAMP,
            # Glaive and Grapple your way in. Leave your Glaive in the room. Jump across the pit, up the pillar, and
            # fold back down.
            (_CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME)
        ),
        (
            Location.INITIATION_SITE_CLIMB_THORNY_SECRET,
            (_CAN_GRAPPLE & _CAN_BURST & _HAS_GLAIVE & _CAN_BREAK_TIME) |
            (_HAS_OCEAN & _CAN_BURST & _CAN_GRAPPLE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME)
        ),
        (
            Location.WINDMILL_103_UNDERGROUND_SECRET,
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.BELOW_INITIATION_SITE,
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _CAN_LIGHT_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),

        # Vestige of an Orator locations
        (
            Location.BELOW_WEST_COMMS,
            # Folding And breaking through
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # Ocean can also be used to break through
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME) |
            # With the ocean, you only need grapple
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE) |
            # But any other normal non-glaiveless path works
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.EAST_LAKE_FLOODABLE_CAVE,
            # Ocean and breaking in
            (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME) |
            # Ocean and getting in
            (_CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE) |
            # Folding and getting in
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME) |
            # And just normal ways in
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Just rush to the basement
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.WAY_ABOVE_CATHEDRAL_ENTRANCE,
            # Cathedral top, go over the top, Throw below the vestige, hit the brambles. Fold, throw higher than last
            # time
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Cathedral top, go over top with broken time
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Glaiveless
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.CATHEDRAL_DEPTHS_GRAVE,
            # Glaiveless pathing
            (_CAN_BURST & _CAN_BREAK_TIME) |
            # Go up and over the balcony, jump to the bottom of the pit, open the statue, grab a bloom, grab the thing
            (_CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Do the Chapel Escape, go to the courtyard, DIE. Go to your corpse with the glaive, go to the top floor,
            # go back to the corpse, jump to the bottom, proceed as normal
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.CATHEDRAL_DEPTHS_LOCKED_ROOM,
            # With folding, you can use either ability, keep moving. In second room, throw across, and fold to it. If
            # burst, just burst out and proceed
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_FOLD) |
            # If Double jumping, use either grapple or wall jump, get to the top, break the thing to the left, hurl
            # right, fold and proceed
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            # Alt to use grapple, you'd need break time for the first room to get past the jump from below
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            # If starting with the Glaive, you'll need either two abilities
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE) |
            # Or Break Time
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # And you need wall Jump if you have double jump
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE)
        ),
        (
            Location.LOWER_RIGHT_PRISON_CELL,
            # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and burst
            # right. You can then burst under that big gear, and then fall down, and burst into the cell itself
            (_CAN_BURST & _HAS_GLAIVE & _HAS_FOLD) |
            # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You can
            # burst, and jump to get up to the top
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_GLAIVE) |
            # Just bring a bloom to the room.
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _CAN_BREAK_TIME & _HAS_GLAIVE) |
            # Glaiveless pathing
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME)
        ),
        (
            Location.OUTSIDE_RED_ROOM,
            # Get in the expected way
            (_HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD & _CAN_LIGHT_GLAIVE) |
            # Get in through the floor
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            # Ferry the bloom from spawn
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.LOWER_SPILLWAYS_SECRET,
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _HAS_OCEAN & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.LOCKER_6,
            # Require Twin Sight unless the trick is enabled.
            (True_(options=[_Trick(options.LogicTrick.LOCKER_6_WITHOUT_TWIN_SIGHT)]) | _CAN_LIGHT_GLAIVE) & (
                # The basic method
                (_HAS_GLAIVE & _HAS_FOLD) |
                # As you need to get up twice, you'd need ocean to get a second bloom
                (_CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME & _HAS_GLAIVE)
            )
        ),
        (
            Location.ASSEMBLY_PIT_RIGHT,
            # This is the only method
            (_HAS_GLAIVE & _HAS_RUPTURE)
        ),
        (
            Location.WINDMILL_103_THORNY_SECRET,
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.INITIATION_SITE_CLIMB_MIDPOINT,
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_FOLD) |
            (_CAN_WALL_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE) |
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE)
        ),

        # Dewdrop of Enessa locations
        (
            Location.TOWN_HERMIT,
            # Pure skill
            (_HAS_GLAIVE & _HAS_FOLD) |
            # Setup the Death Warp for next round
            (_HAS_OCEAN & _HAS_GLAIVE & _HAS_FOLD) |
            # Setup the Death Warp for next round, starting at cathedral top
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE) |
            # Setup the Death Warp for next round, starting at cathedral top
            (_CAN_WALL_JUMP & _CAN_BURST & _HAS_OCEAN & _HAS_GLAIVE) |
            # Setup the Death Warp for next round
            (_CAN_GRAPPLE & _HAS_OCEAN & _HAS_GLAIVE) |
            # Glaiveless ocean setup
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME)
        ),
        (
            Location.VOS,
            # Starting from Upper Cathedral. Just do all the tasks, go to pump, do that, then come back.
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_BURST & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE) |
            # Do Pump, return, do Vos's tasks
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_BURST & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD) |
            (_CAN_GRAPPLE & _HAS_GLAIVE & _HAS_RUPTURE & _HAS_FOLD)
        ),
        (
            Location.NOVA_AT_Z,
            # Minimum requirements, just remember to do the quiz first
            (_CAN_BURST & _CAN_BREAK_TIME & _HAS_GLAIVE & _HAS_FOLD)
        ),
        (
            Location.TETSA,
            # Via the standard climb.
            (_CAN_GRAPPLE & _CAN_BURST & _CAN_GLAIVE_WARP & _CAN_BREAK_TIME) |
            # Via the Ocean
            (_HAS_GLAIVE & _HAS_OCEAN)
        ),

        # Event Locations
        (
            EventLocation.ANCHOR_NODE_JURAT,  # TODO: Review this logic.
            _CAN_BURST & _HAS_OCEAN & _CAN_BREAK_TIME
        ),
        (
            EventLocation.ANCHOR_NODE_MERCY,  # TODO: Review this logic.
            _CAN_BURST & _CAN_GRAPPLE & _HAS_OCEAN & _CAN_BREAK_TIME & _CAN_LIGHT_GLAIVE
        ),
        (
            EventLocation.ANCHOR_NODE_VERA,  # TODO: Review this logic.
            _HAS_OCEAN & _CAN_BREAK_TIME & _CAN_LIGHT_GLAIVE & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)
        ),
        (
            EventLocation.PUMPHOUSE,  # TODO: Review this logic.
            # TODO: Consider lore access as an alternative to Twin Sight.
            _CAN_LIGHT_GLAIVE & (_CAN_DOUBLE_JUMP | _CAN_GRAPPLE | _CAN_BURST | _HAS_GLAIVE)
        ),
        (
            EventLocation.RELIC_DOOR,
            HasAll(
                EventItem.PUMPHOUSE_FIXED,
                EventItem.ANCHOR_NODE_JURAT_BRIDGED,
                EventItem.ANCHOR_NODE_MERCY_BRIDGED,
                EventItem.ANCHOR_NODE_VERA_BRIDGED,
            ) & _CAN_GRAPPLE & _CAN_BREAK_TIME & _CAN_BURST & _CAN_GLAIVE_WARP &
            And(
                _HAS_RUPTURE,  # Needed for Vos
                _HAS_OCEAN,  # For reaching Tetsa and the Hermit quickly.
                options=[OptionFilter(options.Goal, options.Goal.option_better_with_friends)],
                filtered_resolution=True,
            )
        ),
    ]:
        world.set_rule(world.get_location(location), rule)


def _set_completion_condition(world: EchoWeaverWorld) -> None:
    world.set_completion_rule(Has(EventItem.VICTORY))
