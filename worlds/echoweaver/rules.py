# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

from __future__ import annotations

from typing import TYPE_CHECKING

from rule_builder.options import OptionFilter
from rule_builder.rules import Has, HasAll, Rule

if TYPE_CHECKING:
    from .world import EchoWeaverWorld

#_CAN_GRAPPLE = Has("Grapple")
#_CAN_GLAIVE_GRAPPLE = HasAll(["Glaive", "Grapple"])
#_CAN_RUPTURE = HasAll(["Glaive", "Rupture"])

#_CAN_WALL_JUMP = Has("Wall Jump")
#_CAN_DOUBLE_JUMP = Has("Double Jump")
#_CAN_BURST = Has("Revelation of Amplification")


# PUMPHOUSE TO RESERVOIR: (_CAN_WALL_JUMP | (_CAN_GLAIVE_GRAPPLE & (_CAN_DOUBLE_JUMP | _CAN_BURST))) & _CAN_RUPTURE
#    + getting there, which is grapple or ??? or getting there early.

# R00 (RESERVOIR): _CAN_RUPTURE & (_CAN_GRAPPLE | (_CAN_DOUBLE_JUMP & _CAN_BURST))
# C00 (RESERVOIR): _CAN_GRAPPLE | _CAN_BURST




# C00: Grapple Tutorial Secret


# R00: Reservoir Entrance

def set_all_rules(world: EchoWeaverWorld) -> None:
    _set_all_entrance_rules(world)
    _set_all_location_rules(world)
    _set_completion_condition(world)


def _set_all_entrance_rules(world: EchoWeaverWorld) -> None:
    pass


def _set_all_location_rules(world: EchoWeaverWorld) -> None:
    pass


def _set_completion_condition(world: EchoWeaverWorld) -> None:
    world.set_completion_rule(Has("Victory"))
