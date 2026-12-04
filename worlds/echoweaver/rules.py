# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

import dataclasses
from typing import TYPE_CHECKING, override

from BaseClasses import CollectionState, Item as APItem
from NetUtils import JSONMessagePart
from rule_builder.options import OptionFilter
from rule_builder.rules import (
    AtLeast, CanReachLocation, CanReachRegion, Filtered, Has, HasAll, Rule, TWorld, True_, WrapperRule
)

from .constants import EventItem, EventLocation, Item, Location, Region
from . import options

if TYPE_CHECKING:
    from .world import EchoWeaverWorld


LogicTrick = options.LogicTrick


def _Trick(name: str) -> OptionFilter:
    """Helper to create a logic trick OptionFilter."""
    return OptionFilter(options.LogicTricks, name, operator="contains")


def _TrickOr(name: str, rule: Rule) -> Rule:
    """Helper to require a rule unless a Trick is enabled."""
    return True_(options=[_Trick(name)]) | rule


_HAS_GLAIVE = Has(Item.GLAIVE)
_HAS_RUPTURE = Has(Item.RUPTURE)
_HAS_FOLD = Has(Item.REVELATION_OF_FOLDING)
_HAS_OCEAN = Has(Item.REVELATION_OF_NEXUS)
_HAS_THE_PATH = Has(Item.THE_PATH)

_CAN_GLAIVE_GRAPPLE = HasAll(Item.GLAIVE, Item.GRAPPLE)
_CAN_GLAIVE_WARP = HasAll(Item.GLAIVE, Item.REVELATION_OF_FOLDING)
_CAN_RUPTURE = HasAll(Item.GLAIVE, Item.RUPTURE)
_CAN_BREAK_TIME = Has(Item.REVELATION_OF_UNBINDING)

_CAN_BURST = Has(Item.REVELATION_OF_AMPLIFICATION)
_CAN_DOUBLE_JUMP = Has(Item.DOUBLE_JUMP)
_CAN_WALL_JUMP = Has(Item.WALL_JUMP)
_CAN_GRAPPLE = Has(Item.GRAPPLE)
_CAN_LIGHT_GLAIVE = _HAS_GLAIVE & Has(Item.REVELATION_OF_TWIN_SIGHT) & (_CAN_GRAPPLE | _CAN_BREAK_TIME)

# Use _CAN_JUMP_HIGHER_OR_OCEAN unless the jump is from a location where a corpse cannot be left.
_CAN_JUMP_HIGHER = _CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE
_CAN_JUMP_HIGHER_OR_OCEAN = _CAN_JUMP_HIGHER | Filtered(_HAS_OCEAN, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])

_HAS_ASSEMBLY_ELEVATOR_CODE = Has(EventItem.ASSEMBLY_ELEVATOR_CODE)
_HAS_SPILLWAYS_ELEVATOR_CODE = Has(EventItem.SPILLWAYS_ELEVATOR_CODE)


@dataclasses.dataclass()
class CanReachWithoutOcean(Rule[TWorld], game="Echo Weaver"):
    region_name: str

    @override
    def _instantiate(self, world: TWorld) -> Rule.Resolved:
        return self.Resolved(
            CanReachRegion(self.region_name).resolve(world),
            world.create_item(Item.REVELATION_OF_NEXUS),
            player=world.player,
            caching_enabled=getattr(world, "rule_caching_enabled", False),
        )

    class Resolved(WrapperRule.Resolved):
        item: APItem

        # Without knowing the conditions used to calculate reachability for the region, we can't
        # determine the dependencies for this rule. Nevertheless, we use a sub-rule for region
        # reachability, whcih should be cacheable.
        force_recalculate = True

        @override
        def _evaluate(self, state: CollectionState) -> bool:
            if state.has(self.item.name, self.player):
                state = state.copy()
                while state.has(self.item.name, self.player):
                    state.remove(self.item)
            return super()._evaluate(state)

        @override
        def explain_json(self, state: CollectionState | None = None) -> list[JSONMessagePart]:
            return self.child.explain_json(state) + [
                {"type": "text", "text": f" without {self.item.name}"},
            ]

        @override
        def explain_str(self, state: CollectionState | None = None) -> str:
            return f"{self.child.explain_str(state)} without {self.item.name}"

        @override
        def __str__(self) -> str:
            return f"{self.child} without {self.item.name}"


def set_all_rules(world: EchoWeaverWorld) -> None:
    _set_all_entrance_rules(world)
    _set_all_location_rules(world)
    _set_completion_condition(world)


def _set_all_entrance_rules(world: EchoWeaverWorld) -> None:
    for src, dst, rule in [
        (Region.ACCESS_ELEVATOR, Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH),
        (
            Region.ACCESS_ELEVATOR, Region.ACCESS_ELEVATOR_TOP,
            # An extra jump is needed to get out at the top of the shaft.
            _CAN_JUMP_HIGHER_OR_OCEAN & (
                _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | _CAN_GLAIVE_WARP | _CAN_WALL_JUMP
            )
        ),
        (Region.ACCESS_ELEVATOR, Region.SPILLWAYS_ACCESS_2, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (
            Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, Region.ACCESS_ELEVATOR,
            _HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | (_CAN_JUMP_HIGHER & _CAN_WALL_JUMP)
        ),
        (Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, Region.SPILLWAYS_1, _HAS_THE_PATH),
        (
            Region.ACCESS_ELEVATOR_TOP, Region.ACCESS_ELEVATOR,
            _HAS_SPILLWAYS_ELEVATOR_CODE | (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_GLAIVE_WARP | _HAS_OCEAN))
        ),
        (Region.ACCESS_ELEVATOR_TOP, Region.LAKE_EAST, _CAN_RUPTURE),
        (Region.ADVANCED_RESEARCH, Region.ASSEMBLY, True_()),
        (Region.ADVANCED_RESEARCH, Region.ASSEMBLY_GATE, True_()),
        (
            Region.ASSEMBLY, Region.ADVANCED_RESEARCH,
            (
                (_HAS_ASSEMBLY_ELEVATOR_CODE | _HAS_THE_PATH) &
                (_CAN_JUMP_HIGHER_OR_OCEAN | _CAN_WALL_JUMP | _CAN_GLAIVE_WARP)
            ) |
            (_CAN_BREAK_TIME & _CAN_BURST & _CAN_WALL_JUMP)
        ),
        (Region.ASSEMBLY, Region.ASSEMBLY_GATE, _HAS_GLAIVE),
        (Region.ASSEMBLY, Region.CATHEDRAL_BACK, _CAN_RUPTURE),
        (Region.ASSEMBLY, Region.LAKE_WEST, _CAN_GLAIVE_WARP),
        (Region.ASSEMBLY, Region.OCEAN, _HAS_OCEAN),
        (Region.ASSEMBLY, Region.PROTOTYPE_NODE_LOWER, _HAS_GLAIVE),
        (Region.ASSEMBLY, Region.REFUGE, _CAN_GLAIVE_WARP),
        (Region.ASSEMBLY, Region.SPILLWAYS_ACCESS_1, _HAS_GLAIVE),
        (Region.ASSEMBLY_GATE, Region.ASSEMBLY, _HAS_GLAIVE & _CAN_JUMP_HIGHER_OR_OCEAN),
        (
            Region.ASSEMBLY_GATE, Region.LOWER_CHAPEL,
            _CAN_GLAIVE_WARP | (_CAN_BREAK_TIME & _CAN_BURST & _HAS_ASSEMBLY_ELEVATOR_CODE)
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
        (Region.CATHEDRAL_COURTYARD, Region.CATHEDRAL_ENTRANCE_1, _CAN_GRAPPLE & _CAN_JUMP_HIGHER),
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
            _CAN_GRAPPLE & _CAN_BURST &
            _TrickOr(LogicTrick.ABOVE_CATHEDRAL_ENTRANCE_WITHOUT_DOUBLE_JUMP, _CAN_DOUBLE_JUMP)
        ),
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
        (Region.FORGOTTEN_ANNEX, Region.PATERNOST_BOTTOM, True_()),
        (Region.LAKE_CENTRAL, Region.ACCESS_ELEVATOR_TOP, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (
            Region.LAKE_CENTRAL, Region.LAKE_EAST_TUNNEL,
            (_CAN_JUMP_HIGHER & _CAN_GRAPPLE) |
            (_CAN_BURST & _CAN_WALL_JUMP) |
            _CAN_GLAIVE_WARP |
            Filtered(
                _HAS_OCEAN & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BREAK_TIME) | _CAN_BURST | _CAN_GRAPPLE),
                options=[_Trick(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP)],
            )
        ),
        (
            Region.LAKE_CENTRAL, Region.LAKE_WEST,
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_JUMP_HIGHER & _CAN_RUPTURE & _CAN_GLAIVE_WARP)
        ),
        (Region.LAKE_EAST, Region.ACCESS_ELEVATOR_TOP, _CAN_RUPTURE),
        (Region.LAKE_EAST, Region.REFUGE, _CAN_GLAIVE_WARP),
        (Region.LAKE_EAST, Region.LAKE_EAST_TUNNEL, _CAN_RUPTURE | (_CAN_GLAIVE_WARP & _CAN_BURST & _CAN_BREAK_TIME)),
        (Region.LAKE_EAST, Region.VESTRY, _CAN_JUMP_HIGHER_OR_OCEAN),
        (Region.LAKE_EAST_TUNNEL, Region.LAKE_CENTRAL, _CAN_GLAIVE_WARP | _CAN_GRAPPLE),
        (Region.LAKE_EAST_TUNNEL, Region.LAKE_EAST, _CAN_RUPTURE | _CAN_GRAPPLE | _CAN_BURST),
        (Region.LAKE_WEST, Region.LAKE_CENTRAL, _CAN_JUMP_HIGHER),
        (
            Region.LAKE_WEST, Region.RESERVOIR,
            (
                # Crossing the lake
                (_CAN_GLAIVE_WARP | _CAN_GRAPPLE | _HAS_OCEAN) &
                # Climbing the up the chute
                (_CAN_WALL_JUMP | (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST))) &
                # Getting past the barriers
                _CAN_RUPTURE
            ) |
            # Glaive warping instead.
            (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST))
        ),
        (Region.LOWER_CHAPEL, Region.ASSEMBLY_GATE, _CAN_BREAK_TIME & _CAN_BURST),
        (
            Region.LOWER_CHAPEL, Region.CATHEDRAL_DEPTHS_LOOP,
            _CAN_BREAK_TIME & _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_GLAIVE_GRAPPLE)
        ),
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
        (Region.OLD_QUARRY_ROAD_LOWER, Region.OLD_QUARRY_ROAD_UPPER, _CAN_GRAPPLE & _CAN_RUPTURE),
        (Region.OLD_QUARRY_ROAD_LOWER, Region.REFUGE, True_()),
        (Region.OLD_QUARRY_ROAD_LOWER, Region.WASH_PLATEAU, _CAN_GLAIVE_WARP),
        (Region.OLD_QUARRY_ROAD_UPPER, Region.SKY_CORPSE, _CAN_GRAPPLE & _CAN_JUMP_HIGHER),
        (Region.PATERNOST, Region.CATHEDRAL_COURTYARD, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_DEPTHS_LOOP, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_DEPTHS_LOOP_EXIT, _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
        (Region.PATERNOST, Region.CATHEDRAL_ENTRANCE_3, _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
        (Region.PATERNOST, Region.CATHEDRAL_MAIN, True_()),
        (Region.PATERNOST, Region.CATHEDRAL_UPPER, True_()),
        (Region.PATERNOST, Region.FORGOTTEN_ANNEX, _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
        (Region.PATERNOST, Region.LOWER_CHAPEL, _CAN_BURST & _CAN_BREAK_TIME),
        (Region.PATERNOST, Region.PATERNOST_BOTTOM, _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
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
            Region.PRISON_CELL_1, Region.PRISON_CELL_3,
            CanReachLocation(Location.UPPER_RIGHT_PRISON_CELL) & _HAS_THE_PATH
        ),
        (Region.PRISON_CELL_3, Region.PRISON_BLOCK, _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CAN_JUMP_HIGHER_OR_OCEAN)),
        (
            Region.PRISON_CELL_4, Region.CATHEDRAL_MAIN_SECRET,
            _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CAN_JUMP_HIGHER_OR_OCEAN)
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
        (Region.REFUGE, Region.WASH_WEST, (_CAN_GRAPPLE & _CAN_JUMP_HIGHER_OR_OCEAN) | (_CAN_DOUBLE_JUMP & _CAN_BURST)),
        (
            Region.REFUGE, Region.VESTRY,
            _CAN_GLAIVE_WARP | AtLeast(2, _CAN_BURST, _CAN_DOUBLE_JUMP, _CAN_GLAIVE_GRAPPLE)
        ),
        (Region.RESERVOIR, Region.LAKE_WEST, _CAN_GRAPPLE),
        (
            Region.SKY, Region.SKY_CORPSE,
            # Break time & burst through the door.
            (_CAN_BREAK_TIME & _CAN_BURST) |
            # Sync and warp to Tetsa's lab, then...
            (_CAN_GLAIVE_WARP & _CAN_BREAK_TIME & _CAN_JUMP_HIGHER) |  # break time
            (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP)  # throw the glaive through the door
        ),
        (
            Region.SKY, Region.WINDMILL_103,
            (
                _CAN_GRAPPLE & (_CAN_GLAIVE_WARP | (_CAN_BREAK_TIME & _HAS_OCEAN)) &
                _TrickOr(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, _CAN_RUPTURE)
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
        (Region.SKY_CORPSE, Region.SKY, _HAS_OCEAN | (_CAN_BREAK_TIME & _CAN_BURST)),
        (Region.SPILLWAYS_1, Region.ACCESS_ELEVATOR_SHAFT_BOTTOM, True_()),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_2, _CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_GRAPPLE & _CAN_DOUBLE_JUMP)),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_3, _CAN_RUPTURE),
        (Region.SPILLWAYS_1, Region.SPILLWAYS_ACCESS_3, _CAN_RUPTURE & _CAN_GLAIVE_WARP),
        (Region.SPILLWAYS_2, Region.SPILLWAYS_3, _CAN_GRAPPLE),
        (
            Region.SPILLWAYS_3, Region.SPILLWAYS_1,
            _CAN_RUPTURE & (_CAN_WALL_JUMP | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST))
        ),
        (Region.SPILLWAYS_3, Region.SPILLWAYS_4, _HAS_GLAIVE & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GRAPPLE)),
        (
            Region.SPILLWAYS_4, Region.SPILLWAYS_1,
            _CAN_RUPTURE & _CAN_LIGHT_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST | _CAN_GRAPPLE)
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
        (Region.SPILLWAYS_ACCESS_1, Region.CATHEDRAL_UPPER, _HAS_THE_PATH),
        (
            Region.SPILLWAYS_ACCESS_1, Region.SPILLWAYS_ACCESS_2,
            _CAN_RUPTURE & (_CAN_WALL_JUMP | _CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP)
        ),
        (Region.SPILLWAYS_ACCESS_2, Region.ACCESS_ELEVATOR, _CAN_GLAIVE_WARP & (_CAN_GRAPPLE | _CAN_BURST)),
        (
            Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_1,
            _CAN_RUPTURE & (_CAN_JUMP_HIGHER_OR_OCEAN | _CAN_GLAIVE_WARP)
        ),
        (Region.SPILLWAYS_ACCESS_2, Region.SPILLWAYS_ACCESS_3, _HAS_GLAIVE),
        (Region.SPILLWAYS_ACCESS_3, Region.SPILLWAYS_1, _CAN_GLAIVE_WARP),
        (Region.SPILLWAYS_ACCESS_3, Region.SPILLWAYS_ACCESS_2, _HAS_GLAIVE),
        (Region.SPILLWAYS_ANCHOR_NODE, Region.SPILLWAYS_4, _CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE),
        (Region.SPILLWAYS_ANCHOR_NODE, Region.SPILLWAYS_CORPSE, _CAN_JUMP_HIGHER),
        (
            Region.SPILLWAYS_CORPSE, Region.SPILLWAYS_ANCHOR_NODE,
            _CAN_JUMP_HIGHER | Filtered(_CAN_WALL_JUMP, options=[_Trick(LogicTrick.DEATH_WARP_JUMP)])
        ),
        (Region.VESTRY, Region.LAKE_EAST, True_()),
        (Region.VESTRY, Region.REFUGE, True_()),
        (Region.WASH_EAST, Region.CATHEDRAL_COURTYARD, _CAN_JUMP_HIGHER_OR_OCEAN),
        (Region.WASH_EAST, Region.WASH_PLATEAU, _CAN_JUMP_HIGHER),
        (Region.WASH_PLATEAU, Region.REFUGE, _CAN_WALL_JUMP & _CAN_JUMP_HIGHER_OR_OCEAN & _HAS_GLAIVE),
        (Region.WASH_PLATEAU, Region.WASH_EAST, True_()),
        (Region.WASH_PLATEAU, Region.WASH_WEST, _CAN_BURST | _CAN_GLAIVE_GRAPPLE),
        (
            Region.WASH_PLATEAU, Region.WINDMILL_103,
            _CAN_GLAIVE_WARP | (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE & _CAN_BURST)
        ),
        (Region.WASH_WEST, Region.REFUGE, _CAN_JUMP_HIGHER_OR_OCEAN),
        (
            Region.WASH_WEST, Region.WASH_PLATEAU,
            _CAN_GLAIVE_GRAPPLE |
            (_CAN_BURST & (_CAN_WALL_JUMP | (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE)))
        ),
        (
            Region.WINDMILL_103, Region.SKY,
            _CAN_GRAPPLE & (_CAN_BURST | (_CAN_DOUBLE_JUMP & (_CAN_WALL_JUMP | _HAS_GLAIVE)))
        ),
        (Region.WINDMILL_103, Region.WASH_EAST, True_()),
    ]:
        world.set_rule(world.get_entrance(f"{src} to {dst}"), rule)


def _set_all_location_rules(world: EchoWeaverWorld) -> None:
    for location, rule in [
        (Location.DRAINED_RESERVOIR, _CAN_RUPTURE & (_CAN_BURST | _CAN_GRAPPLE)),
        (Location.WEST_LAKE_CAVE, _CAN_RUPTURE & _CAN_GLAIVE_WARP & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GRAPPLE)),
        (
            Location.WEST_COMMS_PLINTH,
            CanReachWithoutOcean(Region.LAKE_WEST) & (
                # Glaive warp & jump:
                (_CAN_GLAIVE_WARP & _TrickOr(LogicTrick.WEST_COMMS_PLINTH_GLAIVE_WARP, _CAN_BURST | _CAN_GRAPPLE)) |
                # Over the top:
                _CAN_GLAIVE_GRAPPLE |
                (_CAN_BURST & _CAN_DOUBLE_JUMP)
            )
        ),
        (Location.ABOVE_PUMPHOUSE, _CAN_BURST | (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _HAS_GLAIVE))),
        (
            Location.NOVA_AT_LAKE,
            # Nova's quests are difficult to represent because the player needs to reach multiple
            # in the same loop, which isn't easily modelled with rules. Instead, we capture what's
            # needed to reach and move between each location. This isn't comprehensive, but it's
            # okay to omit unpleasant routes.
            CanReachRegion(Region.CATHEDRAL_COURTYARD) & CanReachRegion(Region.REFUGE) & (
                # Use the Ocean to get back to the start between each location.
                _HAS_OCEAN |
                # Use Ivo's shortcuts to get between locations.
                (CanReachRegion(Region.RESERVOIR) & _CAN_GLAIVE_WARP) |
                # A (generous) approximation of what's required to walk from the Cathedral Courtyard
                # to Refuge and then West Lake.
                (_CAN_RUPTURE & _CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST))
            )
        ),
        (Location.CENTRAL_LAKEBED, (_CAN_GLAIVE_GRAPPLE | _CAN_BURST)),
        (
            Location.CENTRAL_COMMS_PLINTH,
            # Bring an Ivo seed there, then glaive warp.
            (CanReachRegion(Region.RESERVOIR) & _CAN_GRAPPLE & _CAN_GLAIVE_WARP) |
            # Bring a bloom and burst in.
            (CanReachWithoutOcean(Region.LAKE_CENTRAL) & _CAN_BREAK_TIME & _CAN_BURST)
        ),
        (Location.EAST_SHORE_SECRET, (_CAN_RUPTURE & _CAN_GLAIVE_WARP)),
        (Location.EAST_LAKE_TUNNEL, _CAN_BURST | _CAN_GRAPPLE),
        (
            Location.EAST_COMMS_PLINTH,
            CanReachWithoutOcean(Region.LAKE_EAST) & (
                _CAN_GLAIVE_GRAPPLE |
                (_CAN_DOUBLE_JUMP & _CAN_BURST) |
                (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_GLAIVE_WARP)
            )
        ),
        (Location.BELOW_EAST_COMMS, _CAN_GLAIVE_GRAPPLE | _CAN_BURST | _CAN_GLAIVE_WARP),
        (
            Location.FLOODED_ARBORETUM,
            _CAN_BREAK_TIME & (
                # Bursting through the barrier from the Vestry
                (
                    _HAS_OCEAN & _CAN_BURST &
                    _TrickOr(
                        LogicTrick.FLOODED_ARBORETUM_WITH_DEATH_WARP_BURST,
                        _CAN_WALL_JUMP | _CAN_DOUBLE_JUMP | _HAS_GLAIVE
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
        (Location.WASH_PLINTH, _CAN_JUMP_HIGHER_OR_OCEAN),
        (Location.ABOVE_CATHEDRAL_GATE, True_()),
        (Location.CATHEDRAL_BALCONY, True_()),
        (
            Location.GREAT_LOOM_CONTROL_PLINTH,
            _CAN_GLAIVE_WARP & (
                # Sync & glaive warp with a bloom from the start.
                (_CAN_BREAK_TIME & _CAN_BURST) |
                (
                    CanReachWithoutOcean(Region.CATHEDRAL_UPPER) & (
                        # Get a key from the back of the Cathedral. Logic from CATHEDRAL_BACK->CATHEDRAL_UPPER_BACK.
                        (_CAN_GRAPPLE | (_CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP))) |
                        # Get a key from the front of the Cathedral.
                        (_HAS_THE_PATH & (_CAN_RUPTURE | _CAN_BURST | _CAN_DOUBLE_JUMP))
                    )
                )
            )
        ),
        (Location.CATHEDRAL_GEAR_ROOM, _CAN_JUMP_HIGHER | _CAN_GLAIVE_WARP | _CAN_BREAK_TIME),
        (Location.LOWER_CHAPEL_SECRET, _CAN_JUMP_HIGHER),
        (
            Location.FORGOTTEN_ANNEX_PLINTH,
            # The requirements for the plinth are sufficient to reach the Forgotten Annex, so
            # CanReachWithoutOcean is unnecessary.
            _CAN_BREAK_TIME & _CAN_BURST & _CAN_GLAIVE_WARP
        ),
        (Location.FORGOTTEN_ANNEX_SECRET, _CAN_BURST & _CAN_BREAK_TIME),
        (Location.CATHEDRAL_DEPTHS_DARK_ROOM, _CAN_BURST | (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE)),
        (
            Location.CATHEDRAL_DEPTHS_SARCOPHAGI,
            _CAN_BURST |
            (_CAN_DOUBLE_JUMP & _CAN_GLAIVE_GRAPPLE) |
            Filtered(_CAN_GLAIVE_WARP, options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)])
        ),
        (
            Location.CATHEDRAL_DEPTHS_PLINTH,
            CanReachWithoutOcean(Region.CATHEDRAL_DEPTHS_LOOP) & (
                # Normal route, cutting down the sacophagi.
                (_CAN_DOUBLE_JUMP & _HAS_GLAIVE & (_CAN_GRAPPLE | _CAN_BURST)) |
                # Careful jump between the saw blades.
                (_CAN_BURST & _CAN_GRAPPLE) |
                # With a bloom.
                (
                    _CAN_BREAK_TIME & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP)) & (
                        _CAN_GLAIVE_WARP | Filtered(_HAS_THE_PATH, options=[_Trick(LogicTrick.FERRY_BLOOMS)])
                    )
                ) |
                Filtered(
                    _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GRAPPLE),
                    options=[_Trick(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP)]
                )
            )
        ),
        (
            Location.PRISON_BLOCK_PLINTH,
            (CanReachWithoutOcean(Region.ACCESS_ELEVATOR) & _HAS_GLAIVE) |
            # Glaiveless.
            Filtered(
                _CAN_DOUBLE_JUMP & _CAN_BURST & _CAN_BREAK_TIME & _HAS_THE_PATH,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)]
            )
        ),
        (
            Location.ACCESS_ELEVATOR_PLINTH,
            (CanReachWithoutOcean(Region.ACCESS_ELEVATOR) & _HAS_GLAIVE & _CAN_DOUBLE_JUMP & _CAN_BURST) |
            # Sync at the Spillways and bring a bloom up the elevator.
            (
                CanReachRegion(Region.SPILLWAYS_1) & _CAN_GLAIVE_WARP & _CAN_BREAK_TIME &
                # From ACCESS_ELEVATOR_SHAFT_BOTTOM -> ACCESS_ELEVATOR
                (_HAS_SPILLWAYS_ELEVATOR_CODE | _HAS_THE_PATH | (_CAN_JUMP_HIGHER & _CAN_WALL_JUMP))
            ) |
            # With a bloom from the start.
            # TODO: This assumes the Spillways Access 2 shortcut is not randomized.
            (
                _CAN_BREAK_TIME & _CAN_RUPTURE & _CAN_GLAIVE_WARP & (
                    _CAN_BURST |
                    (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP))
                )
            )
        ),
        (
            Location.SPILLWAYS_PLINTH,
            # Sync in Spillways and bring a bloom from the start.
            (_CAN_GLAIVE_WARP & _CAN_BREAK_TIME & _CAN_BURST & (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_GRAPPLE)) |
            # Via the locked door.
            (
                _CAN_GLAIVE_WARP & _CAN_RUPTURE & (
                    (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) |
                    (_CAN_BURST & (_CAN_GRAPPLE | _CAN_WALL_JUMP | _CAN_DOUBLE_JUMP))
                )
            ) |
            # Bringing a bloom from the start to the Cathedral and then west to the Spillways elevator.
            Filtered(
                _CAN_BREAK_TIME & _CAN_BURST & _HAS_THE_PATH & _CAN_DOUBLE_JUMP & _CAN_RUPTURE,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)]
            )
        ),
        (Location.SPILLWAYS_UNLIT_TORCH_ROOM, _CAN_GLAIVE_WARP),
        (Location.ACCESS_ELEVATOR_SHAFT, True_()),
        (Location.CENTRAL_SPILLWAYS_SPIKE_ROOM, _HAS_GLAIVE & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)),
        (
            Location.ANCHOR_NODE_VERA_LEDGE,
            _CAN_BURST | _CAN_GLAIVE_GRAPPLE |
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
        (Location.ASSEMBLY_GATE_CONTROL_PLINTH, CanReachWithoutOcean(Region.LOWER_CHAPEL) & _CAN_JUMP_HIGHER),
        (Location.PROTOTYPE_NODE_PLINTH, _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)),
        (
            Location.LOWER_CHAPEL_SKYBRIDGE,
            _CAN_RUPTURE |
            (_CAN_BREAK_TIME & _CAN_BURST & _TrickOr(LogicTrick.SKYBRIDGE_WITH_BURST, _CAN_DOUBLE_JUMP))
        ),
        (
            Location.OLD_QUARRY_ROAD_PLINTH,
            (
                CanReachWithoutOcean(Region.OLD_QUARRY_ROAD_UPPER) & _CAN_GRAPPLE &
                (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)
            ) |
            (
                CanReachWithoutOcean(Region.SKY_CORPSE) & _CAN_BREAK_TIME &
                (_CAN_GRAPPLE | _CAN_BURST)
            )
        ),
        (
            Location.NEAR_OLD_QUARRY_ROAD_PLINTH,
            (_CAN_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            (CanReachRegion(Region.SKY_CORPSE) & _CAN_BREAK_TIME & (_CAN_GRAPPLE | _CAN_BURST))
        ),
        (
            Location.WINDMILL_101_CLIMB,
            # Normal route.
            (_CAN_DOUBLE_JUMP & _CAN_GRAPPLE & (_CAN_BURST | _CAN_GLAIVE_GRAPPLE)) |
            # Throw the glaive to the left and warp to it instead of grappling. Either burst or break time to get past
            # the thorns.
            (_CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP & (_CAN_BURST | _CAN_BREAK_TIME)) |
            # Bring a bloom from the weaver corpse and break time to run across the thorns.
            (_HAS_OCEAN & _CAN_BREAK_TIME & _CAN_DOUBLE_JUMP & (_CAN_GRAPPLE | _CAN_BURST)) |
            # Tricks.
            Filtered(_CAN_GLAIVE_WARP & _CAN_BURST, options=[_Trick(LogicTrick.WINDMILL_101_WARP)]) |
            Filtered(_CAN_DOUBLE_JUMP & _CAN_GRAPPLE, options=[_Trick(LogicTrick.WINDMILL_101_SLIDE_JUMP)]) |
            Filtered(
                 _CAN_GLAIVE_WARP & _CAN_DOUBLE_JUMP,
                 options=[_Trick(LogicTrick.WINDMILL_101_SLIDE_JUMP), _Trick(LogicTrick.WINDMILL_101_WARP)],
            )
        ),
        (Location.EARLY_INITIATION_SITE_CLIMB,  _CAN_GRAPPLE & (_HAS_GLAIVE | _CAN_BURST)),
        (
            Location.DRIFTING_QUARRY_PLINTH,
            # TODO: This doesn't account for syncing. If we instead had 2 copies of each region, we could instead have
            # sync points allow an "ocean" area to a non-ocean area.
            CanReachWithoutOcean(Region.WINDMILL_103) & (
                (_CAN_RUPTURE & _CAN_GRAPPLE) |
                Filtered(
                    _CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST),
                    options=[_Trick(LogicTrick.DRIFTING_QUARRY_PLINTH_WARP)],
                )
            )
        ),
        (Location.BELOW_DRIFTING_QUARRY_PLINTH,  True_()),
        (
            Location.INITIATION_SITE_PLINTH,
            CanReachWithoutOcean(Region.SKY) & _CAN_BREAK_TIME & _CAN_GRAPPLE & _HAS_THE_PATH & (
                # Without glaive
                (_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP & _CAN_BURST) |
                # With glaive + sync
                (_CAN_GLAIVE_WARP & _CAN_BURST) |
                Filtered(
                    _HAS_GLAIVE & _CAN_DOUBLE_JUMP & _CAN_WALL_JUMP,
                    options=[_Trick(LogicTrick.INITIATION_SITE_WITHOUT_BURST)],
                )
            )
        ),
        (
            Location.PROTOTYPE_NODE,
            _CAN_BREAK_TIME & _HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)
        ),

        # Remnant of a Weaver locations
        (
            Location.RESERVOIR_ENTRANCE,
            (_CAN_RUPTURE & _CAN_GRAPPLE & (_CAN_WALL_JUMP | _CAN_JUMP_HIGHER_OR_OCEAN)) |
            Filtered(_CAN_BURST | _CAN_WALL_JUMP, options=[_Trick(LogicTrick.JUMP_OVER_RESERVOIR_SHIELD_ENEMY)])
        ),
        (
            Location.EAST_LAKE_DRAINABLE_CAVE,
            (
                # Drain the cave or break time.
                (_CAN_RUPTURE | (_CAN_BREAK_TIME & (_HAS_OCEAN | _CAN_GLAIVE_WARP))) |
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
                (_CAN_BREAK_TIME & _CAN_BURST & (_HAS_OCEAN | Filtered(
                    _CAN_DOUBLE_JUMP & _HAS_THE_PATH,
                    options=[_Trick(LogicTrick.FERRY_BLOOMS)],
                )))
            )
        ),
        (
            Location.VESTRY_SECRET,
            _CAN_RUPTURE |
            (_CAN_BREAK_TIME & _CAN_BURST & (_CAN_GLAIVE_WARP | _HAS_OCEAN | Filtered(
                _HAS_THE_PATH & _CAN_DOUBLE_JUMP,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)]
            )))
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
            # right-hand side and take a hit (0.5 damage).
            AtLeast(2, _CAN_DOUBLE_JUMP, _CAN_WALL_JUMP, _CAN_BURST, _CAN_GLAIVE_GRAPPLE) |
            (_CAN_GLAIVE_WARP & (_CAN_DOUBLE_JUMP | _CAN_BURST)) |
            Filtered(_CAN_WALL_JUMP, options=[_Trick(LogicTrick.PRISON_CELL_WALL_JUMP)]) |
            # Break time.
            (_CAN_BREAK_TIME & (_CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_GRAPPLE) & (
                _HAS_OCEAN | _CAN_GLAIVE_WARP |
                # Via the Upper Cathedral shortcut, then failing the Paternost.
                # TODO: This assumes that shortcut isn't randomized.
                Filtered(_HAS_GLAIVE & _HAS_THE_PATH, options=[_Trick(LogicTrick.FERRY_BLOOMS)])
            ))
        ),
        (Location.SPILLWAYS_REMNANT_ROOM, True_()),
        (
            Location.SPILLWAYS_CLOSET,
            _HAS_GLAIVE & (
                _CAN_WALL_JUMP |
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
            Location.ADVANCED_RESEARCH,
            # Take the elevator and get around the block.
            (
                (_HAS_THE_PATH | _HAS_ASSEMBLY_ELEVATOR_CODE) &
                (_CAN_DOUBLE_JUMP | _CAN_WALL_JUMP | _CAN_BURST | _CAN_GLAIVE_WARP | _CAN_GLAIVE_GRAPPLE | _HAS_OCEAN)
            ) |
            # Burst over the elevator, wall jump up the shaft, and burst over the block.
            (_CAN_BURST & _CAN_WALL_JUMP)
        ),
        (Location.PROTOTYPE_NODE_CRATES, _CAN_GLAIVE_WARP),
        (Location.OLD_QUARRY_ROAD_BASECAMP, _CAN_JUMP_HIGHER),
        (
            Location.INITIATION_SITE_CLIMB_THORNY_SECRET,
            (_CAN_GLAIVE_GRAPPLE & _CAN_BURST) |
            Filtered(
                _CAN_GLAIVE_WARP & _CAN_GRAPPLE,
                options=[_Trick(LogicTrick.INITIATION_SITE_CLIMB_THORNY_SECRET_WARP)],
            )
        ),
        (
            Location.WINDMILL_103_UNDERGROUND_SECRET,
            # Entering the underground area requires grapple, glaive warp or breaking time, and another movement
            # ability to get underneath the overhang.
            _CAN_GRAPPLE & (_CAN_GLAIVE_WARP | (_HAS_OCEAN & _CAN_BREAK_TIME)) & (_CAN_DOUBLE_JUMP | _CAN_BURST) &
            _TrickOr(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, _CAN_RUPTURE)
        ),
        (
            Location.BELOW_INITIATION_SITE,
            (_CAN_GRAPPLE & _CAN_BURST & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _HAS_GLAIVE)) |
            Filtered(
                _CAN_GLAIVE_GRAPPLE & _CAN_DOUBLE_JUMP,
                options=[_Trick(LogicTrick.INITIATION_SITE_WITHOUT_BURST)],
            )
        ),

        # Vestige of an Orator locations
        (
            Location.BELOW_WEST_COMMS,
            # Rupture and jump up from below.
            (_CAN_RUPTURE & _CAN_GRAPPLE) |
            # Break time and burst in from above.
            # TODO: This assumes the pumphouse shortcut isn't shuffled.
            ((_HAS_OCEAN | _CAN_GLAIVE_WARP) & _CAN_BREAK_TIME & _CAN_BURST)
        ),
        (
            Location.EAST_LAKE_FLOODABLE_CAVE,
            (_HAS_GLAIVE & ((_CAN_DOUBLE_JUMP & _CAN_WALL_JUMP) | _CAN_BURST)) |
            # Use a bloom to burst in.
            (_CAN_BREAK_TIME & _CAN_BURST & _HAS_OCEAN) |
            Filtered(
                _CAN_BREAK_TIME & _CAN_BURST & _CAN_DOUBLE_JUMP & _HAS_THE_PATH,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Location.WAY_ABOVE_CATHEDRAL_ENTRANCE, True_()),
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
                # Glaive warp and double jump onto the sarcophagi. Drop one, then glaive warp to the upper route.fg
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
                    _CAN_BURST & _CAN_BREAK_TIME & (
                        _HAS_OCEAN |
                        Filtered(_CAN_DOUBLE_JUMP & _HAS_THE_PATH, options=[_Trick(LogicTrick.FERRY_BLOOMS)])
                    ),
                    options=[_Trick(LogicTrick.BURST_INTO_CATHEDRAL_DEPTHS_LOCKED_ROOM)],
                )
            )
        ),
        (Location.LOWER_RIGHT_PRISON_CELL, _CAN_JUMP_HIGHER_OR_OCEAN | _CAN_GLAIVE_WARP),
        (
            Location.OUTSIDE_RED_ROOM,
            (_CAN_GLAIVE_WARP & _CAN_LIGHT_GLAIVE) |
            # With a bloom from the start.
            ((_CAN_GLAIVE_WARP | _HAS_OCEAN) & _CAN_BREAK_TIME & _CAN_BURST) |
            # Bringing a bloom from the start to the Cathedral and then west to the Spillways elevator.
            Filtered(
                _CAN_BREAK_TIME & _CAN_BURST & _HAS_THE_PATH & _CAN_DOUBLE_JUMP & _CAN_RUPTURE,
                options=[_Trick(LogicTrick.FERRY_BLOOMS)],
            )
        ),
        (Location.LOWER_SPILLWAYS_SECRET, _CAN_RUPTURE & (_CAN_DOUBLE_JUMP | _CAN_BURST)),
        (
            Location.LOCKER_6,
            # Require Twin Sight unless the trick is enabled.
            _TrickOr(LogicTrick.LOCKER_6_WITHOUT_TWIN_SIGHT, _CAN_LIGHT_GLAIVE) & (
                _CAN_GLAIVE_WARP |
                # Breaking time and bursting with blooms from the start and Ocean.
                (_CAN_BREAK_TIME & _CAN_BURST & _HAS_OCEAN)
            )
        ),
        (Location.ASSEMBLY_PIT_RIGHT, _CAN_RUPTURE),
        (
            Location.WINDMILL_103_THORNY_SECRET,
            _CAN_GRAPPLE & _CAN_GLAIVE_WARP & _TrickOr(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, _CAN_RUPTURE)
        ),
        (Location.INITIATION_SITE_CLIMB_MIDPOINT, _CAN_GLAIVE_GRAPPLE & _CAN_BURST),

        # Dewdrop of Enessa locations
        (
            Location.TOWN_HERMIT,
            (_CAN_GLAIVE_WARP & _TrickOr(LogicTrick.HERMIT_GLAIVE_WARP, _CAN_DOUBLE_JUMP | _CAN_BURST)) |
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
        (
            EventLocation.ANCHOR_NODE_JURAT,
            _HAS_OCEAN & _CAN_BREAK_TIME & (_CAN_DOUBLE_JUMP | _CAN_BURST | _CAN_GRAPPLE)
        ),
        (EventLocation.ANCHOR_NODE_MERCY, _CAN_BREAK_TIME & _HAS_OCEAN),
        (EventLocation.ANCHOR_NODE_VERA, _HAS_OCEAN & _CAN_BREAK_TIME & _CAN_JUMP_HIGHER & _CAN_LIGHT_GLAIVE),
        (EventLocation.MONITORING_AND_OBSERVATION_CONSOLE, True_()),
        (
            EventLocation.PUMPHOUSE,
            # TODO: Consider lore access as an alternative to Twin Sight.
            _CAN_LIGHT_GLAIVE & (_CAN_DOUBLE_JUMP | _CAN_GRAPPLE | _CAN_BURST | _HAS_GLAIVE)
        ),
        (
            EventLocation.WEST_COMMS_RECORDING,  # At the bottom of West Comms tower.
            (_CAN_GLAIVE_GRAPPLE & _CAN_DOUBLE_JUMP) |
            (_CAN_BREAK_TIME & _CAN_BURST)
        ),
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
                _HAS_RUPTURE & _HAS_OCEAN,
                options=[OptionFilter(options.Goal, options.Goal.option_better_with_friends)],
                filtered_resolution=True,
            )
        ),
    ]:
        world.set_rule(world.get_location(location), rule)


def _set_completion_condition(world: EchoWeaverWorld) -> None:
    world.set_completion_rule(Has(EventItem.VICTORY))
