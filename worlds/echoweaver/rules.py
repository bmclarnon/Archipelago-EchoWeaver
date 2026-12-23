# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING, Callable, Iterable, cast, override

from BaseClasses import CollectionState
from rule_builder.options import OptionFilter
from rule_builder.rules import (
    And, AtLeast, CanReachEntrance, CanReachLocation, CanReachRegion, False_, Filtered, Has, HasAll, Rule, True_
)

from .constants import EventItem, EventLocation, GetEntranceName, Item, Location, Region, Shortcut
from . import options

if TYPE_CHECKING:
    from .world import EchoWeaverWorld


LogicTrick = options.LogicTrick


def _Trick(name: str) -> OptionFilter:
    """Helper to create a logic trick OptionFilter."""
    return OptionFilter(options.LogicTricks, name, operator="contains")


def _TrickOr(name: str, rule: Rule) -> Rule:
    """Helper to require a rule unless a LogicTrick is enabled."""
    return True_(options=[_Trick(name)]) | rule


def _CanFollowPath(
    region1: Region,
    region2: Region,
    *regions: Region,
    oceanless: bool = False,
    options: Iterable[OptionFilter] = (),
) -> Rule:
    """Returns a rule for traversing a sequence of entrances."""
    first = CanReachEntrance(GetEntranceName(region1, region2, Region.oceanless))
    return And(
        first,
        *(
            CanReachEntrance(GetEntranceName(region2 if i == 0 else regions[i - 1], regions[i], Region.oceanless))
            for i in range(len(regions))
        ),
        options=options,
    )


_HAS_GLAIVE = Has(Item.GLAIVE) | Has(Item.PROGRESSIVE_GLAIVE)
_HAS_OCEAN = Has(Item.REVELATION_OF_NEXUS)
_HAS_THE_PATH = Has(Item.THE_PATH)
_HAS_ASSEMBLY_ELEVATOR_CODE = Has(EventItem.ASSEMBLY_ELEVATOR_CODE)
_HAS_SPILLWAYS_ELEVATOR_CODE = Has(EventItem.SPILLWAYS_ELEVATOR_CODE)

_CAN_GLAIVE_GRAPPLE = _HAS_GLAIVE & Has(Item.GRAPPLE)
_CAN_GLAIVE_WARP = HasAll(Item.GLAIVE, Item.REVELATION_OF_FOLDING) | Has(Item.PROGRESSIVE_GLAIVE, 2)
_CAN_RUPTURE = HasAll(Item.GLAIVE, Item.RUPTURE) | Has(Item.PROGRESSIVE_GLAIVE, 3)
_CAN_BREAK_TIME = Has(Item.REVELATION_OF_UNBINDING)

_CAN_BURST = Has(Item.REVELATION_OF_AMPLIFICATION)
_CAN_DOUBLE_JUMP = Has(Item.DOUBLE_JUMP)
_CAN_WALL_JUMP = Has(Item.WALL_JUMP)
_CAN_GRAPPLE = Has(Item.GRAPPLE)
_CAN_LIGHT_GLAIVE = _HAS_GLAIVE & Has(Item.REVELATION_OF_TWIN_SIGHT) & (_CAN_GRAPPLE | _CAN_BREAK_TIME)

# Prefer _CanJumpHigher() unless the jump is from a location where a corpse cannot be left.
_CAN_JUMP_HIGHER = _CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE
_CAN_JUMP_HIGHER_OR_OCEAN = _CAN_JUMP_HIGHER | Filtered(_HAS_OCEAN, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])


def _HasOcean(oceanless: bool) -> Rule:
    """Helper to return _HAS_OCEAN or False_()."""
    return False_() if oceanless else _HAS_OCEAN


def _CanJumpHigher(oceanless: bool) -> Rule:
    """Helper to return _CAN_JUMP_HIGHER or _CAN_JUMP_HIGHER_OR_OCEAN."""
    return _CAN_JUMP_HIGHER if oceanless else _CAN_JUMP_HIGHER_OR_OCEAN


@dataclasses.dataclass
class CanTakeDamage(Rule["EchoWeaverWorld"], game="Echo Weaver"):
    """Ensures the player has enough health to take at least N half-hearts of damage.

    Damage should be measured after the player has touched the glaive.
    """
    damage: int

    @override
    def _instantiate(self, world: EchoWeaverWorld) -> Rule.Resolved:
        return self.Resolved(
            self.damage * (world.options.damage_multiplier.value or 0.5),
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    class Resolved(Rule.Resolved):
        damage: float

        @override
        def _evaluate(self, state: CollectionState) -> bool:
            actual_damage = self.damage
            if not state.has(Item.GLAIVE, self.player) and not state.has(Item.PROGRESSIVE_GLAIVE, self.player):
                actual_damage *= 2
            max_health = 6 + state.count(Item.REMNANT, self.player) / 4
            if state.has(Item.REVELATION_OF_AMPLIFICATION, self.player):
                max_health += 8
            return actual_damage < max_health

        @override
        def item_dependencies(self) -> dict[str, set[int]]:
            return {
                Item.GLAIVE: {id(self)},
                Item.PROGRESSIVE_GLAIVE: {id(self)},
                Item.REMNANT: {id(self)},
                Item.REVELATION_OF_AMPLIFICATION: {id(self)},
            }


def set_all_rules(world: EchoWeaverWorld) -> None:
    _set_all_entrance_rules(world)
    _set_all_location_rules(world)
    _set_all_item_rules(world)
    _set_completion_condition(world)


def _set_all_entrance_rules(world: EchoWeaverWorld) -> None:
    # Add rules for non-shortcut connections between regions. Shortcut/warp rules are added separately below.
    for src, dst, rule in [
        (Region.ACCESS_ELEVATOR, Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH),
        (
            Region.ACCESS_ELEVATOR, Region.ACCESS_ELEVATOR_TOP,
            lambda oceanless:
                # An extra jump is needed to get out at the top of the shaft.
                _CanJumpHigher(oceanless) &
                (_HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | _CAN_GLAIVE_WARP | _CAN_WALL_JUMP)
        ),
        (
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, Region.ACCESS_ELEVATOR,
            _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | (_CAN_JUMP_HIGHER & _CAN_WALL_JUMP)
        ),
        (
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, Region.ACCESS_ELEVATOR_TOP,
            lambda oceanless: _CAN_GLAIVE_WARP & _CanJumpHigher(oceanless)),
        (Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, Region.SPILLWAYS_1, _HAS_THE_PATH),
        (
            Region.ACCESS_ELEVATOR_TOP, Region.ACCESS_ELEVATOR,
            lambda oceanless:
                _HAS_SPILLWAYS_ELEVATOR_CODE |
                _HAS_THE_PATH |
                (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_GLAIVE_WARP | _HasOcean(oceanless)))
        ),
        (Region.ACCESS_ELEVATOR_TOP, Region.LAKE_EAST, _CAN_RUPTURE),
        (Region.ADVANCED_RESEARCH, Region.ASSEMBLY, True_()),
        (Region.ADVANCED_RESEARCH, Region.ASSEMBLY_GATE, _CAN_JUMP_HIGHER | CanTakeDamage(1)),
        (
            Region.ASSEMBLY, Region.ADVANCED_RESEARCH,
            lambda oceanless:
                (
                    (_HAS_ASSEMBLY_ELEVATOR_CODE | _HAS_THE_PATH) &
                    (_CanJumpHigher(oceanless) | _CAN_WALL_JUMP | _CAN_GLAIVE_WARP)
                ) |
                (_CAN_BREAK_TIME & _CAN_BURST & _CAN_WALL_JUMP)
        ),
        (
            Region.ASSEMBLY, Region.ASSEMBLY_BOOK,
            _CAN_RUPTURE & (_CAN_BURST | _CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & (_CAN_WALL_JUMP | _CAN_GLAIVE_WARP)))
        ),
        (
            Region.ASSEMBLY, Region.ASSEMBLY_GATE,
            lambda oceanless: _HAS_GLAIVE & (_CanJumpHigher(oceanless) | _CAN_GLAIVE_WARP)
        ),
        (Region.ASSEMBLY, Region.OCEAN, _HasOcean),
        (Region.ASSEMBLY, Region.PROTOTYPE_NODE_LOWER, _HAS_GLAIVE),
        (Region.ASSEMBLY, Region.REFUGE, _CAN_GLAIVE_WARP),
        (Region.ASSEMBLY, Region.SPILLWAYS_ACCESS_1, _HAS_GLAIVE),
        (Region.ASSEMBLY_BOOK, Region.ASSEMBLY, _CAN_RUPTURE),
        (Region.ASSEMBLY_GATE, Region.ASSEMBLY, lambda oceanless: _HAS_GLAIVE & _CanJumpHigher(oceanless)),
        (
            Region.ASSEMBLY_GATE, Region.LOWER_CHAPEL,
            _CAN_GLAIVE_WARP | (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_ASSEMBLY_ELEVATOR_CODE | _HAS_THE_PATH))
        ),
        (Region.ASSEMBLY_GATE, Region.PROTOTYPE_NODE_UPPER, _CAN_GLAIVE_WARP),
        (
            Region.CATHEDRAL_BACK, Region.CATHEDRAL_MAIN,
            _HAS_GLAIVE & (  # For the secret passage in the main room.
                # Break time & burst through the locked door.
                (_CAN_BREAK_TIME & _CAN_BURST) |
                # Steal a key from the top of the cathedral.
                Filtered(
                    _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_BURST,
                    options=[_Trick(LogicTrick.ESCAPE_CATHEDRAL_WITHOUT_THE_PATH)]
                ) |
                Filtered(
                    _CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                    options=[_Trick(LogicTrick.ESCAPE_CATHEDRAL_WITHOUT_THE_PATH_EXPERT)]
                )
            )
        ),
        (
            Region.CATHEDRAL_BACK, Region.CATHEDRAL_MAIN_SECRET,
            _CAN_RUPTURE & (  # For the secret passage in the main room.
                # Break time & burst through the locked door.
                (_CAN_BREAK_TIME & _CAN_BURST) |
                # Steal a key from the top of the cathedral.
                Filtered(
                    _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_BURST,
                    options=[_Trick(LogicTrick.ESCAPE_CATHEDRAL_WITHOUT_THE_PATH)]
                ) |
                Filtered(
                    _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_BURST,
                    options=[_Trick(LogicTrick.ESCAPE_CATHEDRAL_WITHOUT_THE_PATH_EXPERT)]
                )
            )
        ),
        (
            Region.CATHEDRAL_BACK, Region.CATHEDRAL_UPPER_BACK,
            _CAN_GLAIVE_GRAPPLE | (_CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP))
        ),
        (Region.CATHEDRAL_BACK, Region.PRISON_BLOCK, _HAS_GLAIVE),
        (
            Region.CATHEDRAL_COURTYARD, Region.CATHEDRAL_ENTRANCE_1,
            (_CAN_GRAPPLE & _CAN_JUMP_HIGHER) |
            (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST))
        ),
        (Region.CATHEDRAL_COURTYARD, Region.CATHEDRAL_MAIN, True_()),
        (Region.CATHEDRAL_COURTYARD, Region.PATERNOST, _HAS_THE_PATH),
        (Region.CATHEDRAL_COURTYARD, Region.PRISON_CELL_1, True_()),  # Fail Paternost
        (Region.CATHEDRAL_COURTYARD, Region.WASH_EAST, _CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST)),
        (Region.CATHEDRAL_DEPTHS_ANCHOR_NODE, Region.CATHEDRAL_DEPTHS_CORPSE, _CAN_BREAK_TIME & _CAN_BURST),
        (Region.CATHEDRAL_DEPTHS_ANCHOR_NODE, Region.PATERNOST_BOTTOM, _CAN_BREAK_TIME & _CAN_GLAIVE_GRAPPLE),
        (Region.CATHEDRAL_DEPTHS_CORPSE, Region.PATERNOST_BOTTOM, _CAN_BREAK_TIME & _CAN_BURST),
        (Region.CATHEDRAL_DEPTHS_GRAVE, Region.PATERNOST_BOTTOM, True_()),
        (Region.CATHEDRAL_DEPTHS_LOOP, Region.PATERNOST, _HAS_THE_PATH),
        (
            Region.CATHEDRAL_DEPTHS_LOOP, Region.CATHEDRAL_DEPTHS_LOOP_EXIT,
            _CAN_RUPTURE & (
                (_CAN_GRAPPLE & _CAN_BURST) |
                (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) |
                (_CAN_BREAK_TIME & _CAN_BURST & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)
            )
        ),
        (Region.CATHEDRAL_DEPTHS_LOOP_EXIT, Region.PATERNOST_BOTTOM, True_()),
        (Region.CATHEDRAL_ENTRANCE_1, Region.CATHEDRAL_COURTYARD, True_()),
        (
            Region.CATHEDRAL_ENTRANCE_1, Region.CATHEDRAL_ENTRANCE_2,
            lambda oceanless:
                (_CAN_GRAPPLE & (_HAS_GLAIVE | _CAN_BURST)) |
                # Double jump + burst is just high enough to land on the thorns.
                (
                    _CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME &
                    (
                        _HasOcean(oceanless) |
                        (_CAN_GLAIVE_WARP & _HAS_THE_PATH) |
                        CanReachRegion(Region.PATERNOST.bloom())
                    )
                )
        ),
        (Region.CATHEDRAL_ENTRANCE_1, Region.WASH_EAST, _CAN_JUMP_HIGHER),
        (Region.CATHEDRAL_ENTRANCE_2, Region.CATHEDRAL_ENTRANCE_1, True_()),
        (
            Region.CATHEDRAL_ENTRANCE_2, Region.CATHEDRAL_ENTRANCE_3,
            _CAN_GLAIVE_GRAPPLE & _CAN_BURST &
            _TrickOr(LogicTrick.ABOVE_CATHEDRAL_ENTRANCE_WITHOUT_DOUBLE_JUMP, _CAN_DOUBLE_JUMP)
        ),
        (Region.CATHEDRAL_ENTRANCE_3, Region.CATHEDRAL_ENTRANCE_2, True_()),
        (
            Region.CATHEDRAL_MAIN, Region.CATHEDRAL_BACK,
            _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)
        ),
        (Region.CATHEDRAL_MAIN, Region.CATHEDRAL_COURTYARD, True_()),
        (
            Region.CATHEDRAL_MAIN, Region.CATHEDRAL_MAIN_SECRET,
            _CAN_RUPTURE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GRAPPLE)
        ),
        (Region.CATHEDRAL_MAIN, Region.PATERNOST, _HAS_THE_PATH),
        (
            Region.CATHEDRAL_MAIN, Region.PRISON_BLOCK,
            _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GRAPPLE)
        ),
        (Region.CATHEDRAL_MAIN, Region.PRISON_CELL_1, True_()),  # Fail Paternost
        (Region.CATHEDRAL_MAIN, Region.PRISON_CELL_4, True_()),  # Caught by Verrik
        (Region.CATHEDRAL_MAIN_SECRET, Region.CATHEDRAL_MAIN, _CAN_RUPTURE & (_CAN_DOUBLE_JUMP | _CAN_BURST)),
        (
            Region.CATHEDRAL_UPPER, Region.CATHEDRAL_UPPER_BACK,
            _CAN_GLAIVE_WARP | AtLeast(2, _CAN_DOUBLE_JUMP, _CAN_BURST, _CAN_GLAIVE_GRAPPLE)
        ),
        (Region.CATHEDRAL_UPPER, Region.PATERNOST, _HAS_THE_PATH),
        (
            Region.CATHEDRAL_UPPER_BACK, Region.CATHEDRAL_UPPER,
            _CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE,
        ),
        (Region.CATHEDRAL_UPPER_BACK, Region.CATHEDRAL_BACK, True_()),
        (Region.FORGOTTEN_ANNEX, Region.FORGOTTEN_ANNEX_BOOK, _CAN_BREAK_TIME & _CAN_BURST & _CAN_GLAIVE_WARP),
        (Region.FORGOTTEN_ANNEX, Region.PATERNOST_BOTTOM, True_()),
        (Region.LAKE_CENTRAL, Region.ACCESS_ELEVATOR_TOP, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (
            Region.LAKE_CENTRAL, Region.LAKE_EAST_TUNNEL,
            lambda oceanless:
                (_CAN_JUMP_HIGHER & _CAN_GRAPPLE) |
                (_CAN_BURST & _CAN_WALL_JUMP) |
                _CAN_GLAIVE_WARP |
                Filtered(
                    _HasOcean(oceanless) & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GRAPPLE),
                    options=[_Trick(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP)],
                )
        ),
        (
            Region.LAKE_CENTRAL, Region.LAKE_WEST,
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_JUMP_HIGHER & _CAN_RUPTURE & _CAN_GLAIVE_WARP)
        ),
        (Region.LAKE_EAST, Region.ACCESS_ELEVATOR_TOP, _CAN_RUPTURE),
        (Region.LAKE_EAST, Region.REFUGE, _CAN_GLAIVE_WARP),
        (
            Region.LAKE_EAST, Region.LAKE_EAST_TUNNEL,
            lambda oceanless:
                _CAN_RUPTURE |
                (
                    _CAN_BURST & _CAN_BREAK_TIME & (
                        _CAN_GLAIVE_WARP |
                        _HasOcean(oceanless) |
                        (_CAN_DOUBLE_JUMP & CanReachRegion(Region.REFUGE.bloom()))
                    )
                )
        ),
        (Region.LAKE_EAST, Region.VESTRY, _CanJumpHigher),
        (Region.LAKE_EAST_TUNNEL, Region.LAKE_CENTRAL, _CAN_BURST | _CAN_GLAIVE_WARP | _CAN_GRAPPLE),
        (Region.LAKE_EAST_TUNNEL, Region.LAKE_EAST, _CAN_RUPTURE | _CAN_GRAPPLE | _CAN_BURST),
        (Region.LAKE_WEST, Region.LAKE_CENTRAL, _CAN_JUMP_HIGHER),
        (
            Region.LAKE_WEST, Region.RESERVOIR,
            lambda oceanless:
                # Crossing the lake
                (_CAN_GLAIVE_WARP | _CAN_GRAPPLE | _CAN_BURST | _HasOcean(oceanless)) &
                # Climbing up the chute
                (
                    _CAN_WALL_JUMP |
                    (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
                    (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
                    # Glaive grapple, throw the glaive into the wall, and glaive warp to reach the top. While Twin
                    # Sight isn't needed, it's *much* harder to get the glaive high enough without it.
                    (_CAN_GLAIVE_GRAPPLE & _CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE)
                ) &
                # Getting past the barriers
                (_CAN_RUPTURE | _CAN_GLAIVE_WARP)
        ),
        (Region.LOWER_CHAPEL, Region.ASSEMBLY_GATE, _CAN_BREAK_TIME & _CAN_BURST),
        (
            Region.LOWER_CHAPEL, Region.CATHEDRAL_DEPTHS_ANCHOR_NODE,
            # Burst out of Lower Chapel and fall directly to the Cathedral Depths, using the same bloom.
            _CAN_BREAK_TIME & _CAN_BURST
        ),
        (
            Region.LOWER_CHAPEL, Region.CATHEDRAL_DEPTHS_LOOP,
            _CAN_BREAK_TIME & _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_GLAIVE_GRAPPLE)
        ),
        (Region.LOWER_CHAPEL, Region.FORGOTTEN_ANNEX, _CAN_BREAK_TIME & _CAN_BURST),
        (Region.LOWER_CHAPEL, Region.PATERNOST_BOTTOM, _CAN_BREAK_TIME & _CAN_BURST),
        (
            Region.LOWER_CHAPEL, Region.WASH_EAST,
            _CAN_GLAIVE_WARP & (_CAN_BURST | _CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))
        ),
        (Region.OCEAN, Region.ASSEMBLY, True_()),
        (Region.OCEAN, Region.CATHEDRAL_DEPTHS_CORPSE, True_()),
        (Region.OCEAN, Region.LAKE_CENTRAL, True_()),
        (Region.OCEAN, Region.LOWER_CHAPEL, True_()),
        (Region.OCEAN, Region.SKY_CORPSE, True_()),
        (Region.OCEAN, Region.SPILLWAYS_CORPSE, _CAN_LIGHT_GLAIVE),
        (Region.OCEAN, Region.VIVARY, True_()),
        (
            Region.OLD_QUARRY_ROAD_LOWER, Region.OLD_QUARRY_ROAD_UPPER,
            lambda oceanless:
                (_CAN_GRAPPLE & _CAN_RUPTURE) |
                (_CAN_BURST & _CAN_BREAK_TIME & _HasOcean(oceanless)) |
                (_CAN_BURST & _CAN_BREAK_TIME & _CAN_GRAPPLE & CanReachRegion(Region.REFUGE.bloom()))
        ),
        (Region.OLD_QUARRY_ROAD_LOWER, Region.REFUGE, True_()),
        (Region.OLD_QUARRY_ROAD_LOWER, Region.WASH_PLATEAU, _CAN_GLAIVE_WARP),
        (Region.OLD_QUARRY_ROAD_UPPER, Region.SKY_CORPSE, _CAN_GRAPPLE & _CAN_JUMP_HIGHER),
        (Region.PATERNOST, Region.CATHEDRAL_COURTYARD, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_DEPTHS_GRAVE, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP),
        (Region.PATERNOST, Region.CATHEDRAL_DEPTHS_LOOP, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_DEPTHS_LOOP_EXIT, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP),
        (Region.PATERNOST, Region.CATHEDRAL_ENTRANCE_3, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP),
        (Region.PATERNOST, Region.CATHEDRAL_MAIN, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_UPPER, True_()),
        (Region.PATERNOST, Region.FORGOTTEN_ANNEX, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP),
        (Region.PATERNOST, Region.LOWER_CHAPEL, _CAN_BURST & _CAN_BREAK_TIME),
        (Region.PATERNOST, Region.PATERNOST_BOTTOM, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP),
        (Region.PATERNOST, Region.PRISON_CELL_1, True_()),  # Fail repeatedly.
        (
            Region.PATERNOST_BOTTOM, Region.CATHEDRAL_DEPTHS_ANCHOR_NODE,
            # Intended path.
            (_CAN_BURST & _CAN_GRAPPLE) |
            # Run through the thorns after getting up to the entrance.
            (_CAN_BREAK_TIME & _CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP)) |
            # Throw the glaive from above the statue.
            (_CAN_GLAIVE_WARP & (_CAN_BURST | _CAN_GRAPPLE))
        ),
        (Region.PATERNOST_BOTTOM, Region.CATHEDRAL_DEPTHS_CORPSE, _CAN_BREAK_TIME & _CAN_BURST),
        (
            Region.PATERNOST_BOTTOM, Region.CATHEDRAL_DEPTHS_GRAVE,
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)
        ),
        (
            Region.PATERNOST_BOTTOM, Region.CATHEDRAL_DEPTHS_LOOP_EXIT,
            (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_BURST) |
            (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST))
        ),
        (
            Region.PATERNOST_BOTTOM, Region.FORGOTTEN_ANNEX,
            (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_BURST) |
            (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP))
        ),
        (
            Region.PRISON_BLOCK, Region.PRISON_CELL_1,
            # Carefully jumping past the gears.
            (_CAN_BURST & (_CAN_WALL_JUMP | _CAN_GLAIVE_GRAPPLE)) |
            # Breaking time. Syncing and glaive warping provides a bloom.
            (_CAN_GLAIVE_WARP & _CAN_BREAK_TIME & (_CAN_BURST | _CAN_WALL_JUMP | _CAN_GRAPPLE))
        ),
        (Region.PRISON_BLOCK, Region.PRISON_CELL_4, _CAN_GLAIVE_WARP & _CAN_BREAK_TIME & _CAN_BURST),
        (
            Region.PRISON_CELL_1, Region.PRISON_BLOCK,
            (_CAN_BURST | _CAN_GLAIVE_WARP) & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_GLAIVE_GRAPPLE)
        ),
        (
            Region.PRISON_CELL_3, Region.PRISON_BLOCK,
            lambda oceanless: _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CanJumpHigher(oceanless))
        ),
        (
            Region.PRISON_CELL_4, Region.CATHEDRAL_MAIN_SECRET,
            lambda oceanless: _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CanJumpHigher(oceanless))
        ),
        (
            Region.PROTOTYPE_NODE_LOWER, Region.PROTOTYPE_NODE_UPPER,
            _CAN_GLAIVE_WARP & (_CAN_BURST | _CAN_GRAPPLE | (_CAN_WALL_JUMP & _CAN_DOUBLE_JUMP))
        ),
        (Region.PROTOTYPE_NODE_UPPER, Region.ASSEMBLY_GATE, _CAN_GLAIVE_WARP),
        (Region.PROTOTYPE_NODE_UPPER, Region.PROTOTYPE_NODE_LOWER, _CAN_GLAIVE_WARP),
        (Region.REFUGE, Region.ASSEMBLY, True_()),
        (Region.REFUGE, Region.LAKE_EAST, _CAN_GLAIVE_WARP & _CAN_RUPTURE),
        (
            Region.REFUGE, Region.OLD_QUARRY_ROAD_LOWER,
            _CAN_GRAPPLE & (_HAS_GLAIVE | _CAN_BURST | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))
        ),
        (
            Region.REFUGE, Region.WASH_WEST,
            lambda oceanless:
                (_CAN_GRAPPLE & _CanJumpHigher(oceanless)) | (_CAN_DOUBLE_JUMP & _CAN_BURST) | _CAN_GLAIVE_WARP
        ),
        (
            Region.REFUGE, Region.VESTRY,
            _CAN_GLAIVE_WARP | AtLeast(2, _CAN_BURST, _CAN_DOUBLE_JUMP, _CAN_GLAIVE_GRAPPLE)
        ),
        (Region.RESERVOIR, Region.LAKE_WEST, _CAN_GRAPPLE),
        (
            Region.SKY, Region.INITIATION_SITE,
            # NOTE: There's one difficult section when using glaive grapple without twin sight, but it's very doable.
            # If people struggle with it, consider adding Twin Sight as a requirement. (Here and for other initiation
            # site locations.)
            (_CAN_GRAPPLE & _CAN_BURST & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _HAS_GLAIVE)) |
            Filtered(
                _CAN_GLAIVE_GRAPPLE & _CAN_DOUBLE_JUMP & CanTakeDamage(1),
                options=[_Trick(LogicTrick.INITIATION_SITE_WITHOUT_BURST)],
            )
        ),
        (
            Region.SKY, Region.OLD_QUARRY_ROAD_UPPER,
            # Glaive warp from near the anchor node.
            Filtered(
                _CAN_GLAIVE_WARP & (_CAN_GRAPPLE | _CAN_DOUBLE_JUMP | _CAN_BURST),
                options=[_Trick(LogicTrick.SKY_TO_OLD_QUARRY_ROAD_GLAIVE_WARP)],
            )
        ),
        (
            Region.SKY, Region.SKY_CORPSE,
            # Break time & burst through the door.
            (_CAN_BREAK_TIME & _CAN_BURST) |
            # Sync and warp to Tetsa's lab, then...
            (_CAN_GLAIVE_WARP & _CAN_BREAK_TIME & _CAN_JUMP_HIGHER) |  # break time
            (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP)  # throw the glaive through the door
        ),
        (
            Region.SKY, Region.WINDMILL_101,
            lambda oceanless:
                _CAN_RUPTURE & _CAN_GRAPPLE & (
                    (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) |
                    _CAN_BURST |
                    Filtered(_CAN_DOUBLE_JUMP & _HasOcean(oceanless), options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
                )
        ),
        (Region.SKY, Region.WINDMILL_102, _CAN_GRAPPLE & (_HAS_GLAIVE | (_CAN_DOUBLE_JUMP & _CAN_BURST))),
        (
            Region.SKY, Region.WINDMILL_103,
            lambda oceanless:
                (
                    _CAN_GRAPPLE & _CAN_RUPTURE & (
                        _CAN_GLAIVE_WARP |
                        (_CAN_BREAK_TIME & (_HasOcean(oceanless) | CanReachRegion(Region.SKY.bloom()))) |
                        Filtered(
                            _CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                            options=[_Trick(LogicTrick.JUMP_UNDER_WINDMILL_103_BARRIER)],
                        )
                    )
                ) |
                Filtered(
                    _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_GLAIVE_WARP,
                    options=[_Trick(LogicTrick.SKY_TO_WINDMILL_103_GLAIVE_WARP)],
                ) |
                Filtered(
                    _CAN_GRAPPLE & _CAN_GLAIVE_WARP,
                    options=[_Trick(LogicTrick.SKY_TO_WINDMILL_103_GLAIVE_WARP_EXPERT)],
                )
        ),
        (Region.SKY_CORPSE, Region.OLD_QUARRY_ROAD_UPPER, True_()),
        (
            Region.SKY_CORPSE, Region.SKY,
            lambda oceanless: _HasOcean(oceanless) | (_CAN_BREAK_TIME & _CAN_BURST)
        ),
        (Region.SPILLWAYS_1, Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, True_()),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_2, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP)),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_Z, _CAN_RUPTURE),
        (Region.SPILLWAYS_2, Region.SPILLWAYS_3, _CAN_GRAPPLE),
        (Region.SPILLWAYS_3, Region.SPILLWAYS_4, _HAS_GLAIVE & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GRAPPLE)),
        (
            Region.SPILLWAYS_4, Region.SPILLWAYS_1,
            _CAN_RUPTURE & _CAN_LIGHT_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GRAPPLE)
        ),
        (
            Region.SPILLWAYS_3, Region.SPILLWAYS_Z,
            _CAN_WALL_JUMP | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST)
        ),
        (
            Region.SPILLWAYS_4, Region.SPILLWAYS_3,
            Filtered(
                _CAN_BREAK_TIME & _CAN_BURST & _CAN_LIGHT_GLAIVE & _CAN_GLAIVE_WARP,
                options=[_Trick(LogicTrick.SPILLWAYS_BACKWARDS_WITH_BLOOM)]
            )
        ),
        (Region.SPILLWAYS_4, Region.SPILLWAYS_ANCHOR_NODE, True_()),
        (Region.SPILLWAYS_ACCESS_1, Region.ASSEMBLY, _HAS_GLAIVE),
        (
            Region.SPILLWAYS_ACCESS_1, Region.SPILLWAYS_ACCESS_2,
            lambda oceanless: _CAN_RUPTURE & (_CAN_WALL_JUMP | _CanJumpHigher(oceanless) | _CAN_GLAIVE_WARP)
        ),
        (
            Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_1,
            lambda oceanless: _CAN_RUPTURE & (_CanJumpHigher(oceanless) | _CAN_GLAIVE_WARP)
        ),
        (Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_3, _HAS_GLAIVE),
        (Region.SPILLWAYS_ACCESS_3, Region.SPILLWAYS_ACCESS_2, _HAS_GLAIVE),
        (Region.SPILLWAYS_ANCHOR_NODE, Region.SPILLWAYS_4, _CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE),
        (Region.SPILLWAYS_ANCHOR_NODE, Region.SPILLWAYS_CORPSE, _CAN_JUMP_HIGHER),
        (
            Region.SPILLWAYS_CORPSE, Region.SPILLWAYS_ANCHOR_NODE,
            _CAN_JUMP_HIGHER | Filtered(_CAN_WALL_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
        ),
        (Region.SPILLWAYS_Z, Region.SPILLWAYS_1, _CAN_RUPTURE),
        (Region.SPILLWAYS_Z, Region.SPILLWAYS_3, True_()),
        (Region.VESTRY, Region.LAKE_EAST, True_()),
        (Region.VESTRY, Region.REFUGE, True_()),
        (Region.WASH_EAST, Region.CATHEDRAL_COURTYARD, _CanJumpHigher),
        (Region.WASH_EAST, Region.WASH_PLATEAU, _CAN_JUMP_HIGHER),
        (
            Region.WASH_PLATEAU, Region.REFUGE,
            lambda oceanless: _CAN_WALL_JUMP & _CanJumpHigher(oceanless) & _HAS_GLAIVE
        ),
        (Region.WASH_PLATEAU, Region.WASH_EAST, True_()),
        (
            Region.WASH_PLATEAU, Region.WASH_WEST,
            ((_CAN_WALL_JUMP | _CAN_DOUBLE_JUMP) & _CAN_BURST) | _CAN_GLAIVE_GRAPPLE
        ),
        (
            Region.WASH_PLATEAU, Region.WINDMILL_103,
            _CAN_GLAIVE_WARP | (_CAN_GLAIVE_GRAPPLE & AtLeast(2, _CAN_DOUBLE_JUMP, _CAN_WALL_JUMP, _CAN_BURST))
        ),
        (Region.WASH_WEST, Region.REFUGE, _CanJumpHigher),
        (
            Region.WASH_WEST, Region.WASH_PLATEAU,
            _CAN_GLAIVE_GRAPPLE |
            (_CAN_BURST & (_CAN_WALL_JUMP | (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE)))
        ),
        (Region.WINDMILL_103, Region.WASH_EAST, True_()),
    ]:
        if isinstance(rule, Rule):
            normal_rule = oceanless_rule = rule
        else:
            rule = cast(Callable[[bool], Rule], rule)
            normal_rule = rule(False)
            oceanless_rule = rule(True)

        world.set_rule(world.get_entrance(GetEntranceName(src, dst)), normal_rule)
        if src != Region.OCEAN and dst != Region.OCEAN:
            world.set_rule(world.get_entrance(GetEntranceName(src, dst, Region.oceanless)), oceanless_rule)

    # Add rules for shortcut connections.
    for shortcut, rule in [
        (Shortcut.START_ROOM_PIPE, _CAN_GLAIVE_WARP),
        (Shortcut.LAKE_PIPE, _CAN_GLAIVE_WARP),
        (Shortcut.WEST_OF_START_PIPE, _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_GRAPPLE | _CAN_BURST)),
        (Shortcut.ACCESS_ELEVATOR_PIPE, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (Shortcut.FAR_WEST_OF_START_PIPE, _CAN_GLAIVE_WARP),
        (Shortcut.SPILLWAYS_PIPE, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (Shortcut.START_ROOM_BOOK, True_()),
        (Shortcut.LOCKER_5_BOOK, _HAS_THE_PATH),
        (Shortcut.CATHEDRAL_BACK_BOOK, True_()),
        (Shortcut.UPPER_RIGHT_PRISON_CELL_BOOK, _HAS_THE_PATH & CanReachLocation(Location.UPPER_RIGHT_PRISON_CELL)),
        (Shortcut.WINDMILL_101_BOOK, True_()),
        (Shortcut.WINDMILL_102_BOOK, True_()),
        (Shortcut.WINDMILL_103_BOOK, _CAN_GRAPPLE & (_CAN_BURST | _HAS_GLAIVE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))),
        (
            Shortcut.INITIATION_SITE_BOOK,
            _HAS_THE_PATH & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)
        ),
        (Shortcut.FORGOTTEN_ANNEX_BOOK, True_()),
    ]:
        world.set_rule(world.get_entrance(shortcut), rule)
        world.set_rule(world.get_entrance(shortcut.oceanless()), rule)

    # Rules for bloom-ferrying entrances. Longer or more difficult connections are disabled without the FERRY_BLOOMS
    # trick to prevent very long routes. Note that all warp book shortcuts assume no glaive warping since this
    # calculation is moot if the player can sync at the Upper Cathedral or Sky. Conversely, glaive pipe shortcuts all
    # require glaive warping. To prevent mixing up these two sets of expectations, we don't connect the LAKE_WEST
    # region to REFUGE; if the player can glaive warp, they can simply sync at East Comms -- and location rules account
    # for that.
    for src, dst, rule in [
        (
            Region.ACCESS_ELEVATOR, Region.LAKE_WEST,
            Filtered(
                _CAN_GLAIVE_WARP & _CAN_RUPTURE & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Region.ACCESS_ELEVATOR, Region.SPILLWAYS_1, _HAS_THE_PATH),
        (Region.ASSEMBLY, Region.ASSEMBLY_BOOK, _CAN_RUPTURE & (_CAN_BURST | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))),
        (Region.ASSEMBLY, Region.PATERNOST, _CAN_BURST & _CAN_BREAK_TIME & _CAN_DOUBLE_JUMP & _HAS_THE_PATH),
        (Region.ASSEMBLY, Region.SPILLWAYS_ACCESS_1, _HAS_GLAIVE),
        (
            Region.CATHEDRAL_BACK, Region.CATHEDRAL_UPPER,
            Filtered(
                _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Region.CATHEDRAL_BACK, Region.PRISON_CELL_1, _HAS_GLAIVE),
        (
            Region.CATHEDRAL_UPPER, Region.CATHEDRAL_BACK,
            Filtered(_CAN_DOUBLE_JUMP & _CAN_BURST, options=[_Trick(LogicTrick.FERRY_BLOOMS)])
        ),
        (Region.CATHEDRAL_UPPER, Region.PATERNOST, _HAS_THE_PATH),
        (
            Region.LAKE_WEST, Region.ACCESS_ELEVATOR,
            # LAKE_WEST -> LAKE_CENTRAL -> ACCESS_ELEVATOR_TOP -> ACCESS_ELEVATOR.
            # Since shortcuts in this area require glaive warping, most combinations can be omitted.
            Filtered(
                _HAS_SPILLWAYS_ELEVATOR_CODE & _CAN_RUPTURE & _CAN_GLAIVE_WARP & _CAN_JUMP_HIGHER,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (
            Region.PATERNOST, Region.CATHEDRAL_BACK,
            # Subset of CATHEDRAL_MAIN -> CATHEDRAL_BACK.
            Filtered(
                _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Region.PATERNOST, Region.CATHEDRAL_UPPER, True_()),
        (Region.PATERNOST, Region.PRISON_CELL_1, True_(options=[_Trick(LogicTrick.FERRY_BLOOMS)])),
        (
            Region.PATERNOST, Region.REFUGE,
            # Subset of PATERNOST -> CATHEDRAL_ENTRANCE_1 -> WASH_EAST -> WASH_PLATEAU -> WASH_WEST -> REFUGE.
            Filtered(
                _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (
            Region.SKY, Region.INITIATION_SITE,
            Filtered(
                _CAN_GRAPPLE & _CAN_BURST & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (
            Region.SKY, Region.WINDMILL_101,
            Filtered(
                _CAN_RUPTURE & _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (
            Region.SKY, Region.WINDMILL_102,
            Filtered(
                _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & (_HAS_GLAIVE | _CAN_BURST),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (
            Region.SPILLWAYS_1, Region.ACCESS_ELEVATOR,
            # ACCESS_ELEVATOR_SHAFT_BOTTOM -> ACCESS_ELEVATOR
            _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | (_CAN_JUMP_HIGHER & _CAN_WALL_JUMP)
        ),
        (
            Region.SPILLWAYS_1, Region.LAKE_WEST,
            Filtered(
                _CAN_GLAIVE_WARP & _CAN_RUPTURE & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Region.SPILLWAYS_ACCESS_1, Region.ASSEMBLY, _HAS_GLAIVE),
        (
            Region.SPILLWAYS_ACCESS_1, Region.SPILLWAYS_ACCESS_2,
            _CAN_RUPTURE & (_CAN_WALL_JUMP | _CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP)
        ),
        (
            Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_1,
            _CAN_RUPTURE & (_CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP)
        ),
        (Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_3, _HAS_GLAIVE),
        (Region.SPILLWAYS_ACCESS_3, Region.SPILLWAYS_ACCESS_2, _HAS_GLAIVE),
    ]:
        world.set_rule(world.get_entrance(GetEntranceName(src, dst, Region.bloom)), rule)


def _set_all_location_rules(world: EchoWeaverWorld) -> None:
    rules = [
        (Location.DRAINED_RESERVOIR, _CAN_BURST | _CAN_GRAPPLE),
        (Location.WEST_LAKE_CAVE, _CAN_RUPTURE & _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_WALL_JUMP)),
        (
            Location.WEST_COMMS_PLINTH,
            # Glaive warp & jump:
            (_CAN_GLAIVE_WARP & _TrickOr(LogicTrick.WEST_COMMS_PLINTH_GLAIVE_WARP, _CAN_BURST | _CAN_GRAPPLE)) |
            # Over the top:
            _CAN_GLAIVE_GRAPPLE |
            (_CAN_BURST & _CAN_DOUBLE_JUMP)
        ),
        (Location.ABOVE_PUMPHOUSE, _CAN_BURST | (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _HAS_GLAIVE))),
        (
            Location.NOVA_AT_LAKE,
            # Nova's quests are difficult to represent because the player needs to reach multiple
            # in the same loop, which isn't easily modelled with rules. Instead, we capture what's
            # needed to reach and move between each location.
            CanReachRegion(Region.CATHEDRAL_COURTYARD) & CanReachRegion(Region.REFUGE) & (
                # Use the Ocean to get back to the start between each location.
                _HAS_OCEAN |
                # Use Ivo's shortcuts to get between locations. (This condition sufficient because if the player can
                # reach the Reservoir, they can reach Ivo and establish the shortcut to the start. Since we've already
                # determined that they can reach the Cathedral Courtyard from the start, they can also establish that
                # shortcut.)
                (CanReachRegion(Region.RESERVOIR) & _CAN_GLAIVE_WARP) |
                # Walk from the Cathedral Courtyard to Refuge and then West Lake.
                (
                    # Getting out of the courtyard
                    (
                        _CanFollowPath(Region.CATHEDRAL_COURTYARD, Region.WASH_EAST) |
                        _CanFollowPath(
                            Region.CATHEDRAL_COURTYARD,
                            Region.PATERNOST,
                            Region.CATHEDRAL_ENTRANCE_3,
                            Region.CATHEDRAL_ENTRANCE_2,
                            Region.CATHEDRAL_ENTRANCE_1,
                            Region.WASH_EAST,
                        )
                    ) &
                    # Getting to Refuge.
                    (
                        _CanFollowPath(Region.WASH_PLATEAU, Region.REFUGE) |
                        _CanFollowPath(Region.WASH_WEST, Region.REFUGE)
                    ) &
                    # Getting to the Lake.
                    _CanFollowPath(
                        Region.REFUGE,
                        Region.VESTRY,
                        Region.LAKE_EAST,
                        Region.LAKE_EAST_TUNNEL,
                        Region.LAKE_CENTRAL,
                        Region.LAKE_WEST,
                    )
                ) |
                # With glaive warp, the glaive can be left at the start to avoid an overworld trek from the
                # Cathedral Courtyard to Refuge. This path is not currently supported when shortcuts are
                # shuffled.
                Filtered(
                    _CAN_GLAIVE_WARP & _HAS_THE_PATH & CanReachEntrance(Shortcut.START_ROOM_BOOK),
                    options=[OptionFilter(options.ShuffleShortcuts, False)],
                )
            )
        ),
        (Location.CENTRAL_LAKEBED, _CAN_JUMP_HIGHER),
        (
            Location.CENTRAL_COMMS_PLINTH,
            (
                # Bring an Ivo seed there, then glaive warp.
                (CanReachRegion(Region.RESERVOIR) & _CAN_GLAIVE_WARP) |
                # Bring a bloom and burst in.
                (
                    _CAN_BREAK_TIME & _CAN_BURST & _CAN_RUPTURE &
                    (_CAN_GLAIVE_WARP | CanReachRegion(Region.REFUGE.bloom()))
                )
            ) &
            # Climb the vertical shaft to get in.
            (_CAN_GLAIVE_WARP | _CAN_WALL_JUMP | (_CAN_GRAPPLE & _CAN_JUMP_HIGHER))
        ),
        (Location.EAST_SHORE_SECRET, (_CAN_RUPTURE & _CAN_GLAIVE_WARP)),
        (Location.EAST_LAKE_TUNNEL, _CAN_BURST | _CAN_GRAPPLE),
        (
            Location.EAST_COMMS_PLINTH,
            # Reach the entrance.
            (_CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP | (_CAN_DOUBLE_JUMP & _CAN_BURST)) &
            # Complete the trial.
            (_CAN_JUMP_HIGHER | _CAN_WALL_JUMP)
        ),
        (Location.BELOW_EAST_COMMS, _CAN_GLAIVE_GRAPPLE | _CAN_BURST | _CAN_GLAIVE_WARP),
        (
            Location.FLOODED_ARBORETUM,
            _CAN_BREAK_TIME & (
                # Bursting through the barrier from the Vestry
                (
                    _CAN_BURST &
                    # Getting a bloom there...
                    (_HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom())) &
                    # Movement within the Arboretum
                    (
                        _CAN_WALL_JUMP | _CAN_DOUBLE_JUMP | _HAS_GLAIVE |
                        Filtered(_HAS_OCEAN, options=[_Trick(LogicTrick.FLOODED_ARBORETUM_WITH_DEATH_WARP_BURST)])
                    )
                ) |
                # Through the gate in Refuge
                (_CAN_GLAIVE_WARP & (_CAN_GRAPPLE | _CAN_WALL_JUMP | _CAN_BURST))
            )
        ),
        (
            Location.VESTRY_SUPPLY_CRATE,
            _HAS_GLAIVE & (_CAN_BURST | _CAN_GRAPPLE | (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP))
        ),
        (Location.WASH_PLATEAU, True_()),
        (Location.WASH_PLINTH, _CAN_JUMP_HIGHER_OR_OCEAN | _CAN_GLAIVE_WARP),
        (
            Location.ABOVE_CATHEDRAL_GATE,
            _CAN_BURST |
            (_CAN_GLAIVE_GRAPPLE & _CAN_DOUBLE_JUMP) |
            Filtered(_CAN_DOUBLE_JUMP, options=[_Trick(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_DOUBLE_JUMP)]) |
            Filtered(_CAN_GLAIVE_GRAPPLE, options=[_Trick(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_GLAIVE_GRAPPLE)]) |
            Filtered(
                _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP),
                options=[_Trick(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_GLAIVE_WARP)],
            )
        ),
        (Location.CATHEDRAL_BALCONY, True_()),
        (
            Location.GREAT_LOOM_CONTROL_PLINTH,
            # Get to the top level of the upper Cathedral.
            (_CAN_GLAIVE_WARP | (_CAN_GRAPPLE & (_CAN_BURST | _HAS_GLAIVE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)))) &
            # Get to the plinth...
            (
                # By bursting through the dive valve.
                (_CAN_BURST & _CAN_BREAK_TIME & (_CAN_GLAIVE_WARP | CanReachRegion(Region.CATHEDRAL_UPPER.bloom()))) |
                # By unlocking the door and glaive warping.
                (
                    _CAN_GLAIVE_WARP & (
                        # Get a key from the front of the Cathedral.
                        _HAS_THE_PATH |
                        # Get a key from the back of the Cathedral.
                        _CanFollowPath(
                            Region.CATHEDRAL_UPPER,
                            Region.CATHEDRAL_UPPER_BACK,
                            Region.CATHEDRAL_BACK,
                            Region.CATHEDRAL_UPPER_BACK,
                            Region.CATHEDRAL_UPPER,
                            oceanless=True,
                        )
                    )
                )
            )
        ),
        (Location.CATHEDRAL_GEAR_ROOM, _CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP | _CAN_BREAK_TIME),
        (Location.LOWER_CHAPEL_SECRET, _CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP),
        (Location.FORGOTTEN_ANNEX_PLINTH, _CAN_BREAK_TIME & _CAN_BURST & _CAN_GLAIVE_WARP),
        (Location.FORGOTTEN_ANNEX_SECRET, _CAN_BURST & _CAN_BREAK_TIME),
        (
            Location.CATHEDRAL_DEPTHS_DARK_ROOM,
            _CAN_BURST |
            (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE) |
            (
                _CAN_BREAK_TIME &
                (_HAS_OCEAN | CanReachRegion(Region.PATERNOST.bloom())) &
                # Note: Double jump + wall jump is somewhat difficult.
                (_CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))
            ) |
            Filtered(
                _CAN_GLAIVE_WARP & _CAN_JUMP_HIGHER_OR_OCEAN,
                options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)],
            )
        ),
        (
            Location.CATHEDRAL_DEPTHS_SARCOPHAGI,
            _CAN_BURST |
            (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE) |
            (
                _CAN_BREAK_TIME &
                (_HAS_OCEAN | CanReachRegion(Region.PATERNOST.bloom())) &
                (_CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))
            ) |
            Filtered(
                _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CAN_DOUBLE_JUMP),
                options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)],
            )
        ),
        (
            Location.CATHEDRAL_DEPTHS_PLINTH,
            # Normal route, cutting down the sacophagi.
            (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & (_CAN_GRAPPLE | _CAN_BURST)) |
            # Careful jump between the saw blades.
            (_CAN_BURST & _CAN_GRAPPLE) |
            # With a bloom.
            (
                _CAN_BREAK_TIME & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)) &
                (_CAN_GLAIVE_WARP | CanReachRegion(Region.PATERNOST.bloom()))
            ) |
            Filtered(
                _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GRAPPLE),
                options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)]
            )
        ),
        (
            Location.PRISON_BLOCK_PLINTH,
            _HAS_GLAIVE |
            # Glaiveless.
            (_CAN_BREAK_TIME & _CAN_BURST & _CAN_DOUBLE_JUMP & CanReachRegion(Region.PRISON_CELL_1.bloom()))
        ),
        (
            Location.ACCESS_ELEVATOR_PLINTH,
            (_HAS_GLAIVE & _CAN_DOUBLE_JUMP & _CAN_BURST) |
            # Sync at the Spillways and bring a bloom up the elevator.
            (
                CanReachRegion(Region.SPILLWAYS_1) & _CAN_GLAIVE_WARP & _CAN_BREAK_TIME &
                # From ACCESS_ELEVATOR_SHAFT_BOTTOM -> ACCESS_ELEVATOR
                (_HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | (_CAN_JUMP_HIGHER & _CAN_WALL_JUMP))
            ) |
            # With a bloom from the start.
            (
                _CAN_BREAK_TIME & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_WALL_JUMP) &
                CanReachRegion(Region.ACCESS_ELEVATOR.bloom())
            )
        ),
        (
            Location.SPILLWAYS_PLINTH,
            # Sync in Spillways and bring a bloom from the start.
            (_CAN_GLAIVE_WARP & _CAN_BREAK_TIME & _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_GRAPPLE)) |
            # Via the locked door.
            (_CAN_GLAIVE_WARP & _CAN_RUPTURE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)) |
            # Bringing a bloom from the start to the Cathedral and then west to the Spillways elevator.
            (_CAN_RUPTURE & CanReachRegion(Region.REFUGE.bloom()))
        ),
        (Location.SPILLWAYS_UNLIT_TORCH_ROOM, _CAN_GLAIVE_WARP),
        (Location.ACCESS_ELEVATOR_SHAFT, True_()),
        (Location.CENTRAL_SPILLWAYS_SPIKE_ROOM, _HAS_GLAIVE & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)),
        (
            Location.ANCHOR_NODE_VERA_LEDGE,
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE |
            (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE) |
            Filtered(_HAS_OCEAN & _CAN_WALL_JUMP & _CAN_DOUBLE_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
        ),
        (Location.SPILLWAYS_LAKEBED_LEFT, _HAS_OCEAN | (_CAN_BREAK_TIME & _CAN_JUMP_HIGHER)),
        (Location.SPILLWAYS_LAKEBED_CENTER, _HAS_OCEAN | (_CAN_BREAK_TIME & _CAN_JUMP_HIGHER)),
        (Location.SPILLWAYS_LAKEBED_RIGHT, _HAS_OCEAN | (_CAN_BREAK_TIME & _CAN_JUMP_HIGHER)),
        (Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL, True_()),
        (Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL, _CAN_GLAIVE_WARP | (_HAS_GLAIVE & _CAN_BREAK_TIME & _CAN_BURST)),
        (
            Location.END_OF_TUTORIAL_SECRET,
            # Via the normal path.
            _CAN_JUMP_HIGHER_OR_OCEAN |
            # Dropping down from Refuge, then glaive warping again for height.
            _CAN_GLAIVE_WARP
        ),
        (
            Location.ASSEMBLY_PLINTH,
            # Remove laser barrier and place glaive to enter.
            (
                (_CAN_GLAIVE_WARP | _CAN_RUPTURE) & _CAN_WALL_JUMP &
                _TrickOr(LogicTrick.ASSEMBLY_PLINTH_WALL_JUMP, _CAN_DOUBLE_JUMP | _CAN_BURST)
            ) |
            # Break time and burst through the barriers.
            (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_GLAIVE_GRAPPLE | _CAN_WALL_JUMP))
        ),
        (Location.ASSEMBLY_GATE_CONTROL_PLINTH, _CAN_JUMP_HIGHER),
        (Location.PROTOTYPE_NODE_PLINTH, _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)),
        (
            Location.LOWER_CHAPEL_SKYBRIDGE,
            _CAN_RUPTURE |
            (_CAN_BREAK_TIME & _CAN_BURST & _TrickOr(LogicTrick.SKYBRIDGE_WITH_BURST, _CAN_DOUBLE_JUMP))
        ),
        (
            Location.OLD_QUARRY_ROAD_PLINTH,
            (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            (
                (CanReachRegion(Region.SKY_CORPSE.oceanless()) | CanReachRegion(Region.SKY.bloom())) & _CAN_BREAK_TIME &
                (_CAN_GRAPPLE | _CAN_BURST)
            )
        ),
        (
            Location.NEAR_OLD_QUARRY_ROAD_PLINTH,
            (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            (
                (CanReachRegion(Region.SKY_CORPSE) | CanReachRegion(Region.SKY.bloom())) &
                _CAN_BREAK_TIME & (_CAN_GRAPPLE | _CAN_BURST)
            )
        ),
        (
            Location.WINDMILL_101_CLIMB,
            # Normal route.
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            # Throw the glaive to the left and warp to it instead of grappling. Either burst or break time to get past
            # the thorns.
            (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP & (_CAN_BURST | _CAN_BREAK_TIME)) |
            # Bring a bloom from the weaver corpse and break time to run across the thorns.
            (
                (_HAS_OCEAN | CanReachRegion(Region.SKY.bloom())) &
                _CAN_BREAK_TIME & _CAN_DOUBLE_JUMP & (_CAN_GRAPPLE | _CAN_BURST)
            ) |
            # Tricks.
            Filtered(_CAN_GLAIVE_WARP & _CAN_BURST, options=[_Trick(LogicTrick.WINDMILL_101_WARP)]) |
            Filtered(_CAN_DOUBLE_JUMP & _CAN_GRAPPLE, options=[_Trick(LogicTrick.WINDMILL_101_SLIDE_JUMP)]) |
            Filtered(
                 _CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP,
                 options=[_Trick(LogicTrick.WINDMILL_101_SLIDE_JUMP), _Trick(LogicTrick.WINDMILL_101_WARP)],
            )
        ),
        (
            Location.EARLY_INITIATION_SITE_CLIMB,
            (_CAN_GRAPPLE & (_HAS_GLAIVE | _CAN_BURST)) |
            # Glaive warp from either the left platform (tricky) or mid-way through the climb to Z.
            (_CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_GLAIVE_WARP)
        ),
        (
            Location.DRIFTING_QUARRY_PLINTH,
            (_CAN_RUPTURE & _CAN_GRAPPLE) |
            Filtered(
                _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                options=[_Trick(LogicTrick.DRIFTING_QUARRY_PLINTH_WARP)],
            )
        ),
        (Location.BELOW_DRIFTING_QUARRY_PLINTH,  True_()),
        (
            Location.INITIATION_SITE_PLINTH,
            _CAN_BREAK_TIME & _HAS_THE_PATH & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)
        ),
        (
            Location.PROTOTYPE_NODE,
            _CAN_BREAK_TIME & _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)
        ),
        (Location.TOMB_OF_THE_TRAITOR, _CAN_GLAIVE_GRAPPLE | (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST))),

        # Remnant of a Weaver locations
        (
            Location.RESERVOIR_ENTRANCE,
            # The shield enemy can be killed by throwing the glaive through a fairly high pipe then rupturing. (The
            # glaive can also be thrown into the ceiling or floor near the enemy, but if the player is going to use a
            # trick, just jumping over the enemy is easier.)
            _TrickOr(
                LogicTrick.JUMP_OVER_RESERVOIR_SHIELD_ENEMY,
                _CAN_RUPTURE & (_CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST))
            ) &
            # Jumping up to the location requires more than double jump.
            (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_WARP))
        ),
        (
            Location.EAST_LAKE_DRAINABLE_CAVE,
            (
                # Drain the cave or break time.
                (
                    _CAN_RUPTURE |
                    (_CAN_BREAK_TIME & (
                        _HAS_OCEAN |
                        _CAN_GLAIVE_WARP |
                        (_CAN_BURST & CanReachRegion(Region.REFUGE.bloom()))
                    ))
                ) &
                # Movement abilities required to jump up inside.
                (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)
            )
        ),
        (
            Location.EAST_COMMS_ALCOVE,
            _CAN_RUPTURE & (
                # Glaive warp up.
                _CAN_GLAIVE_WARP |
                # Jump up.
                (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE & _CAN_BURST) |
                # Break time and burst down.
                (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom())))
            )
        ),
        (
            Location.VESTRY_SECRET,
            _CAN_RUPTURE |
            (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_GLAIVE_WARP | _HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom())))
        ),
        (
            Location.RUPTURE_TUTORIAL,
            _CAN_GLAIVE_WARP & _CAN_RUPTURE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)
        ),
        (Location.WASH_CAVE, _CAN_GLAIVE_WARP),
        (Location.ABOVE_CATHEDRAL_ENTRANCE, True_()),
        (Location.CENTRAL_CATHEDRAL_SECRET, _CAN_JUMP_HIGHER),
        (Location.NEAR_ANCHOR_NODE_MERCY, _CAN_BURST & _CAN_BREAK_TIME),
        (
            Location.UPPER_RIGHT_PRISON_CELL,
            # Carefully jump through the saw blades. Double jump + wall jump and double jump + burst should use the
            # right-hand side and take a hit.
            AtLeast(2, _CAN_WALL_JUMP, _CAN_BURST, _CAN_GLAIVE_GRAPPLE) |
            (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE) |
            (_CAN_DOUBLE_JUMP & (_CAN_WALL_JUMP | _CAN_BURST) & CanTakeDamage(1)) |
            (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
            Filtered(_CAN_WALL_JUMP & CanTakeDamage(3), options=[_Trick(LogicTrick.PRISON_CELL_WALL_JUMP)]) |
            # Break time.
            (
                _CAN_BREAK_TIME & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE) &
                (_HAS_OCEAN | _CAN_GLAIVE_WARP | CanReachRegion(Region.PRISON_CELL_1.bloom()))
            )
        ),
        (Location.SPILLWAYS_REMNANT_ROOM, True_()),
        (
            Location.SPILLWAYS_CLOSET,
            _HAS_GLAIVE & (
                _CAN_WALL_JUMP |
                _CAN_DOUBLE_JUMP |
                _CAN_BURST |
                _CAN_GRAPPLE |
                Filtered(_HAS_OCEAN & _CAN_DOUBLE_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
            )
        ),
        (
            Location.MID_TUTORIAL_SECRET,
            ((_CAN_GLAIVE_WARP | _CAN_RUPTURE) & (_CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST))) |
            (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_GLAIVE_GRAPPLE)) |
            Filtered(
                _CAN_RUPTURE & _CAN_WALL_JUMP & _CAN_BURST, options=[_Trick(LogicTrick.MID_TUTORIAL_SECRET_WALL_JUMP)]
            )
        ),
        (
            Location.MONITORING_AND_OBSERVATION,
            # Via the grapple points.
            (_CAN_GRAPPLE & _CAN_JUMP_HIGHER) |
            # Via the passage at the top of the room.
            (_CAN_WALL_JUMP & _CAN_JUMP_HIGHER_OR_OCEAN) |
            # Via breaking time for immunity.
            (
                _CAN_BREAK_TIME & (
                    _CAN_JUMP_HIGHER |
                    # Wall jump the first spikes, use death warp jump for final jump.
                    Filtered(_HAS_OCEAN & _CAN_WALL_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
                )
            )
        ),
        (
            Location.ADVANCED_RESEARCH_SECRET,
            # Take the elevator and get around the block.
            (
                (_HAS_THE_PATH | _HAS_ASSEMBLY_ELEVATOR_CODE) &
                (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_WARP | _CAN_GLAIVE_GRAPPLE | _HAS_OCEAN)
            ) |
            # Burst over the elevator, wall jump up the shaft, and burst over the block.
            (_CAN_BURST & _CAN_WALL_JUMP)
        ),
        (Location.PROTOTYPE_NODE_CRATES, _CAN_GLAIVE_WARP),
        (
            Location.OLD_QUARRY_ROAD_BASECAMP,
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST) |
            (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_BURST)) |
            Filtered(_CAN_JUMP_HIGHER, options=[_Trick(LogicTrick.OLD_QUARRY_ROAD_BASECAMP_CRATE_DODGE)])
        ),
        (
            Location.INITIATION_SITE_CLIMB_THORNY_SECRET,
            (
                _CAN_GRAPPLE & _CAN_BURST & _TrickOr(
                    LogicTrick.INITIATION_SITE_CLIMB_THORNY_SECRET_WITH_BURST, (_HAS_GLAIVE | _CAN_DOUBLE_JUMP)
                )
            ) |
            Filtered(
                _CAN_GRAPPLE & _CAN_DOUBLE_JUMP & CanTakeDamage(1),
                options=[_Trick(LogicTrick.INITIATION_SITE_WITHOUT_BURST)],
            ) |
            Filtered(
                _CAN_GRAPPLE & _CAN_GLAIVE_WARP,
                options=[_Trick(LogicTrick.INITIATION_SITE_CLIMB_THORNY_SECRET_WARP)],
            )
        ),
        (
            Location.WINDMILL_103_UNDERGROUND_SECRET,
            # Entering the underground area requires grapple, glaive warp or breaking time, and a movement ability
            # besides glaive grapple to get underneath the overhang. When breaking time, it's possible -- but quite
            # difficult -- to make it from the ocean corpse to the location with a single bloom; fortunately, this is
            # only expected when the FERRY_BLOOMS trick is enabled.
            _CAN_GRAPPLE &
            (
                _CAN_GLAIVE_WARP |
                (
                    _CAN_BREAK_TIME & _CAN_BURST & (
                        _HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom()) | CanReachRegion(Region.SKY.bloom())
                    )
                )
            ) &
            (_CAN_DOUBLE_JUMP | _CAN_BURST) &
            _TrickOr(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, _CAN_RUPTURE)
        ),
        (Location.BELOW_INITIATION_SITE, _CAN_JUMP_HIGHER),

        # Vestige of an Orator locations
        (
            Location.BELOW_WEST_COMMS,
            # Rupture and jump up from below.
            (_CAN_RUPTURE & _CAN_GRAPPLE) |
            # Break time and burst in from above.
            ((_HAS_OCEAN | CanReachRegion(Region.LAKE_WEST.bloom())) & _CAN_BREAK_TIME & _CAN_BURST)
        ),
        (
            Location.EAST_LAKE_FLOODABLE_CAVE,
            (_HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)) |
            # Use a bloom to burst in.
            (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom())))
        ),
        (
            Location.WAY_ABOVE_CATHEDRAL_ENTRANCE,
            (
                _CAN_GRAPPLE & _CAN_BURST &
                _TrickOr(LogicTrick.ABOVE_CATHEDRAL_ENTRANCE_WITHOUT_DOUBLE_JUMP, _CAN_DOUBLE_JUMP)
            ) |
            # Glaive grapple is sufficient when dropping down from above, but it isn't sufficient if it was already
            # used to reach CATHEDRAL_ENTRANCE_2 from CATHEDRAL_ENTRANCE_1.
            (
                CanReachRegion(Region.CATHEDRAL_ENTRANCE_3) & _CAN_GLAIVE_GRAPPLE &
                _TrickOr(LogicTrick.ABOVE_CATHEDRAL_ENTRANCE_WITHOUT_DOUBLE_JUMP, _CAN_DOUBLE_JUMP)
            ) |
            # Throw the glaive to the right wall and glaive warp to it. Without grapple, you need to be coming from
            # above; we add exra movement abilities to avoid needing a *very* precise throw.
            (_CAN_GRAPPLE & _CAN_GLAIVE_WARP) |
            (CanReachRegion(Region.CATHEDRAL_ENTRANCE_3) & _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
            # Via breaking time.
            (
                _CAN_BREAK_TIME &
                # Get a bloom...
                (_HAS_OCEAN | CanReachRegion(Region.PATERNOST.bloom())) &
                # And break time to ignore the thorns.
                (
                    AtLeast(2, _CAN_DOUBLE_JUMP, _CAN_WALL_JUMP, _CAN_BURST) |
                    _CAN_GLAIVE_GRAPPLE |
                    (CanReachRegion(Region.CATHEDRAL_ENTRANCE_3) & _CAN_BURST)
                )
            )
        ),
        (
            Location.CATHEDRAL_DEPTHS_GRAVE,
            _CAN_BREAK_TIME & (
                _CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP) |
                Filtered(_HAS_OCEAN & _CAN_DOUBLE_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
            )
        ),
        (
            Location.CATHEDRAL_DEPTHS_LOCKED_ROOM,
            # The dark room:
            (
                # Burst to the Enth, then around the top of the room.
                _CAN_BURST |
                # Glaive grapple up.
                (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP)) |
                # Break time and jump up.
                (_CAN_BREAK_TIME & (_CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))) |
                # Use a trick glaive warp.
                Filtered(_CAN_GLAIVE_WARP, options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)])
            ) &
            # The 2nd room:
            (
                # Burst up to the ledge, drop down and burst between the saw blades, then take the upper route.
                _CAN_BURST |
                # Glaive grapple up and drop a sarcophagus. Take the top route. It's a little tricky to bring the key
                # along, but it's possible.
                _CAN_GLAIVE_GRAPPLE |
                # Break time to get through the saw blade, then take the upper route and roll through the saw blade.
                (_CAN_BREAK_TIME & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) |
                # Glaive warp and double jump onto the sarcophagi. Drop one, then glaive warp to the upper route.
                # Glaive warp up, bringing the key along if needed. Roll past the saw blade.
                (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP)
            ) &
            # The puzzle room.
            (
                # Break the barriers with the glaive and unlock the door with the key.
                _HAS_GLAIVE |
                # Burst diagonally through the puzzle. Use the wall jump to backtrack after the final switch.
                (_CAN_BURST & _CAN_WALL_JUMP) |
                # Burst into the room. While you can't use the same bloom for all 3 rooms, this option requires burst,
                # which is sufficient to complete the first two rooms.
                Filtered(
                    _CAN_BURST & _CAN_BREAK_TIME & (_HAS_OCEAN | CanReachRegion(Region.PATERNOST.bloom())),
                    options=[_Trick(LogicTrick.BURST_INTO_CATHEDRAL_DEPTHS_LOCKED_ROOM)],
                )
            )
        ),
        (Location.LOWER_RIGHT_PRISON_CELL, _CAN_JUMP_HIGHER_OR_OCEAN | _CAN_WALL_JUMP | _CAN_GLAIVE_WARP),
        (
            Location.OUTSIDE_RED_ROOM,
            (_CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE) |
            # With a bloom from the start.
            ((_CAN_GLAIVE_WARP | _HAS_OCEAN | CanReachRegion(Region.REFUGE.bloom())) & _CAN_BREAK_TIME & _CAN_BURST)
        ),
        (Location.LOWER_SPILLWAYS_SECRET, _CAN_RUPTURE & (_CAN_DOUBLE_JUMP | _CAN_BURST)),
        (
            Location.LOCKER_6,
            # Require Twin Sight unless the trick is enabled.
            _TrickOr(LogicTrick.LOCKER_6_WITHOUT_TWIN_SIGHT, _CAN_LIGHT_GLAIVE) & _HAS_THE_PATH & (
                _CAN_GLAIVE_WARP |
                # Breaking time and bursting with blooms from the start and Ocean.
                (_CAN_BREAK_TIME & _CAN_BURST & _HAS_OCEAN)
            )
        ),
        (Location.ASSEMBLY_PIT_RIGHT, _CAN_RUPTURE | (_CAN_BREAK_TIME & _CAN_BURST)),
        (
            Location.WINDMILL_103_THORNY_SECRET,
            _CAN_GRAPPLE & _TrickOr(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, _CAN_RUPTURE) &
            # Laser barrier near WINDMILL_103_UNDERGROUND_SECRET.
            (
                _CAN_GLAIVE_WARP |
                (_CAN_BURST & _CAN_BREAK_TIME & (_HAS_OCEAN | CanReachRegion(Region.SKY.bloom()))) |
                Filtered(
                    _CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                    options=[_Trick(LogicTrick.JUMP_UNDER_WINDMILL_103_BARRIER)],
                )
            ) &
            # Getting up to the location.
            (_HAS_GLAIVE & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_WARP))
        ),
        (
            Location.INITIATION_SITE_CLIMB_MIDPOINT,
            _CAN_GLAIVE_GRAPPLE & (
                _CAN_BURST |
                Filtered(
                    _CAN_DOUBLE_JUMP & CanTakeDamage(1),
                    options=[_Trick(LogicTrick.INITIATION_SITE_WITHOUT_BURST)]
                )
            )
        ),

        # Dewdrop of Enessa locations
        (
            Location.TOWN_HERMIT,
            (_CAN_GLAIVE_WARP & _TrickOr(LogicTrick.HERMIT_WITH_GLAIVE_WARP, _CAN_DOUBLE_JUMP | _CAN_BURST)) |
            (_HAS_OCEAN & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            Filtered(_HAS_OCEAN & (_CAN_DOUBLE_JUMP | _CAN_GRAPPLE), options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
        ),
        (
            Location.VOS,
            Has(EventItem.PUMPHOUSE_FIXED) & _CAN_RUPTURE &
            AtLeast(2, _CAN_DOUBLE_JUMP, _CAN_BURST, _CAN_GLAIVE_GRAPPLE, _CAN_GLAIVE_WARP)
        ),
        (
            Location.NOVA_AT_Z,
            _CAN_BURST & _CAN_BREAK_TIME & _CAN_GLAIVE_WARP & _TrickOr(
                LogicTrick.NOVAS_QUIZ,
                # If not using the quiz, Nova needs to be found in all locations. This is likely possible with just the
                # already-required abilities, but it's not easy -- especially if shortcuts are randomized. We add an
                # ability to make it a bit more beginner friendly, especially since experienced players are likely to
                # enable the trick.
                _HAS_THE_PATH | CanReachRegion(Region.RESERVOIR)
            )
        ),
        (Location.TETSA, _CAN_GLAIVE_WARP | (_HAS_GLAIVE & _HAS_OCEAN)),

        # Event Locations
        (EventLocation.MONITORING_AND_OBSERVATION_CONSOLE, True_()),
        (
            EventLocation.PUMPHOUSE,
            (
                _CAN_LIGHT_GLAIVE |
                # It's easy enough to guess once 3 codes are known.
                AtLeast(3,
                        Has(EventItem.PUMPHOUSE_PIPE1_CODE), Has(EventItem.PUMPHOUSE_PIPE2_CODE),
                        Has(EventItem.PUMPHOUSE_PIPE3_CODE), Has(EventItem.PUMPHOUSE_PIPE4_CODE))
            ) &
            (_CAN_DOUBLE_JUMP | _CAN_GRAPPLE | _CAN_BURST | _HAS_GLAIVE)
        ),
        (EventLocation.PUMPHOUSE_YELLOW_LORE, CanReachLocation(Location.WEST_LAKE_CAVE)),
        (
            EventLocation.PUMPHOUSE_RED_LORE,  # Top of West Comms.
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE | _CAN_GLAIVE_WARP |
            (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GRAPPLE)
        ),
        (EventLocation.PUMPHOUSE_GREEN_LORE, _CAN_JUMP_HIGHER),  # Below and east of Pumphouse.
        (
            EventLocation.PUMPHOUSE_BLUE_LORE,  # Above and east of Pumphouse.
            # Getting up to the no-glaive door.
            (_CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)) &
            # Getting past the no-glaive door.
            (
                _HAS_GLAIVE |
                (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_OCEAN | _CAN_GLAIVE_WARP)) |
                (_CAN_BREAK_TIME & _CAN_BURST & _CAN_RUPTURE & CanReachRegion(Region.REFUGE.bloom()))
            ) &
            # Getting past the broken pipe.
            (_HAS_OCEAN | _CAN_BURST | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP))
        ),
        (
            EventLocation.WEST_COMMS_RECORDING,  # At the bottom of West Comms tower.
            (_CAN_GLAIVE_GRAPPLE & _CAN_DOUBLE_JUMP) |
            (_CAN_BREAK_TIME & _CAN_BURST)
        ),
    ]
    if world.options.goal.value in [options.Goal.option_break_the_cycle, options.Goal.option_better_with_friends]:
        rules.extend([
            (
                EventLocation.ANCHOR_NODE_JURAT,
                _HAS_OCEAN & _CAN_BREAK_TIME & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GRAPPLE)
            ),
            (EventLocation.ANCHOR_NODE_MERCY, _CAN_BREAK_TIME & _HAS_OCEAN),
            (EventLocation.ANCHOR_NODE_VERA, _HAS_OCEAN & _CAN_BREAK_TIME & _CAN_JUMP_HIGHER & _CAN_LIGHT_GLAIVE),
            (
                EventLocation.RELIC_DOOR,
                HasAll(
                    EventItem.PUMPHOUSE_FIXED,
                    EventItem.ANCHOR_NODE_JURAT_BRIDGED,
                    EventItem.ANCHOR_NODE_MERCY_BRIDGED,
                    EventItem.ANCHOR_NODE_VERA_BRIDGED,
                ) & _CAN_GRAPPLE & _CAN_BREAK_TIME & _CAN_BURST & _CAN_GLAIVE_WARP &
                Filtered(
                    # Completing Vos's quests require Rupture, and Ocean allows reaching Tetsa and the Hermit quickly.
                    _CAN_RUPTURE & _HAS_OCEAN,
                    options=[OptionFilter(options.Goal, options.Goal.option_better_with_friends)],
                    filtered_resolution=True,
                )
            ),
        ])
    elif world.options.goal.value == options.Goal.option_seed_hunt:
        rules.extend([
            (
                EventLocation.IVO,
                # Double jump only is possible but *very* difficult.
                (_CAN_BURST | _CAN_GRAPPLE | _CAN_GLAIVE_WARP) &
                Has(Item.SEED, world.options.seed_goal.value)
            )
        ])
    if world.options.shuffle_shop.value:
        rules.extend([
            (Location.Z_ASSEMBLY_SHOP_1, _HAS_GLAIVE | (_CAN_BURST & _CAN_BREAK_TIME)),
            (Location.Z_ASSEMBLY_SHOP_2, CanReachLocation(Location.Z_ASSEMBLY_SHOP_1)),
            (Location.Z_SURFACE_SHOP_1, _CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
            (Location.Z_SURFACE_SHOP_2, CanReachLocation(Location.Z_SURFACE_SHOP_1)),
            (
                Location.Z_LAKE_SHOP_1,
                _CAN_GRAPPLE |
                (_CAN_WALL_JUMP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
                (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
                Filtered(
                    _CAN_DOUBLE_JUMP & _CAN_BURST,
                    options=[_Trick(LogicTrick.Z_LAKE_SHOP_WITH_DOUBLE_JUMP_AND_BURST)],
                )
            ),
            (Location.Z_LAKE_SHOP_2, CanReachLocation(Location.Z_LAKE_SHOP_1)),
            (
                Location.Z_CATHEDRAL_SHOP_1,
                (_CAN_JUMP_HIGHER_OR_OCEAN & _HAS_GLAIVE) |
                (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_OCEAN | CanReachRegion(Region.CATHEDRAL_BACK.bloom())))
            ),
            (Location.Z_CATHEDRAL_SHOP_2, CanReachLocation(Location.Z_CATHEDRAL_SHOP_1)),
            (Location.Z_CATHEDRAL_DEPTHS_SHOP_1, _CAN_BURST & _CAN_BREAK_TIME & _CAN_GLAIVE_WARP),
            (Location.Z_CATHEDRAL_DEPTHS_SHOP_2, CanReachLocation(Location.Z_CATHEDRAL_DEPTHS_SHOP_1)),
            (
                Location.Z_SKY_SHOP_1,
                (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & (
                    # Solve the glaive warp puzzle just outside Z's shop.
                    _CAN_GLAIVE_WARP |
                    # Enter Z's shop from above.
                    (_CAN_GLAIVE_GRAPPLE & (_CAN_WALL_JUMP | _CAN_BURST))
                )) |
                Filtered(
                    _CAN_GRAPPLE & _CAN_GLAIVE_WARP,
                    options=[_Trick(LogicTrick.SKY_TO_WINDMILL_103_GLAIVE_WARP_EXPERT)],
                )
            ),
            (Location.Z_SKY_SHOP_2, CanReachLocation(Location.Z_SKY_SHOP_1)),
            (
                Location.Z_SPILLWAYS_SHOP_1,
                # Normal path.
                _CAN_JUMP_HIGHER |
                # Throw the glaive in and warp to it from the upper spillways.
                (_CAN_GLAIVE_WARP & _CAN_RUPTURE & _CAN_WALL_JUMP)),
            (Location.Z_SPILLWAYS_SHOP_2, CanReachLocation(Location.Z_SPILLWAYS_SHOP_1)),
        ])
    if world.options.additional_early_locations.value:
        rules.extend([
            (Location.START_ROOM, True_()),
            (Location.SLIDE_TUTORIAL, True_()),
            (Location.ADVANCED_RESEARCH_LOOP, _HAS_GLAIVE | (_CAN_BURST & _CAN_BREAK_TIME)),
        ])
    for location, rule in rules:
        world.set_rule(world.get_location(location), rule)


def _set_all_item_rules(world: EchoWeaverWorld) -> None:
    if not world.options.additional_early_locations.value:
        # Since there's currently only one sphere 1 check, it's necessary to be *very* careful about what is placed
        # there. To help prevent fill errors, we provide some hints of items that won't immediately result in no
        # reachable locations.
        sphere1_items = {
            Item.REVELATION_OF_NEXUS,
            Item.REVELATION_OF_AMPLIFICATION,
            Item.DOUBLE_JUMP,
            Item.WALL_JUMP,
        }
        sphere1_item_ids = {world.item_name_to_id[i] for i in sphere1_items}
        world.get_location(Location.ASSEMBLY_PIT_LEFT).item_rule = (
            lambda item: item.player != world.player or item.code in sphere1_item_ids
        )


def _set_completion_condition(world: EchoWeaverWorld) -> None:
    world.set_completion_rule(Has(EventItem.VICTORY))
