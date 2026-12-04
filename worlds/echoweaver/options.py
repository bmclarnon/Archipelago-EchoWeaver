# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

import dataclasses
import enum
from typing import Any

from Options import Choice, PerGameCommonOptions, OptionGroup, OptionSet, Toggle, Visibility

OPTION_GROUPS: list[OptionGroup] = []

OPTIONS_PRESETS: dict[str, dict[str, Any]] = {}


class Goal(Choice):
    """Sets the goal for the game.

    - **Break the Cycle**: Reach the Relic Door and end the time loop.
    - **Better with Friends**: Reach the Relic Door *and* complete all NPC quests.
    """
    display_name = "Goal"
    rich_text_doc = True
    default = 1
    option_break_the_cycle = 1
    option_better_with_friends = 2


class Glide(Toggle):
    """Adds the Glide ability to the itempool."""
    display_name = "Glide"


class LogicTrick(enum.StrEnum):
    """Logic trick names; must be lowercase."""
    LOCKER_6_WITHOUT_TWIN_SIGHT = "locker 6 without twin sight"
    WEST_COMMS_PLINTH_GLAIVE_WARP = "west comms plinth glaive warp"
    ABOVE_CATHEDRAL_ENTRANCE_WITHOUT_DOUBLE_JUMP = "above cathedral entrance without double jump"
    ESCAPE_CATHEDRAL_WITHOUT_THE_PATH = "escape cathedral without the path"
    ESCAPE_CATHEDRAL_WITHOUT_THE_PATH_EXPERT = "escape cathedral without the path (expert)"
    SPILLWAYS_BACKWARDS_WITH_BLOOM = "spillways backwards with bloom"
    JUMP_OVER_RESERVOIR_SHIELD_ENEMY = "jump over reservoir shield enemy"
    DEATH_WARP_JUMP = "death warp jump"
    EAST_LAKE_TUNNEL_WITH_DEATH_WARP = "east lake tunnel with death warp"
    FLOODED_ARBORETUM_WITH_DEATH_WARP_BURST = "flooded arboretum with death-warp burst"
    CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP = "cathedral depths dark room glaive warp"
    BURST_INTO_CATHEDRAL_DEPTHS_LOCKED_ROOM = "burst into cathedral depths locked room"
    SKYBRIDGE_WITH_BURST = "lower chapel skybridge with burst"
    NOVAS_QUIZ = "nova's quiz"
    ASSEMBLY_PLINTH_WALL_JUMP = "assembly plinth wall jump"
    MID_TUTORIAL_SECRET_WALL_JUMP = "mid-tutorial secret wall jump"
    PRISON_CELL_WALL_JUMP = "prison cell wall jump"
    WINDMILL_101_SLIDE_JUMP = "windmill 101 slide-jump"
    WINDMILL_101_WARP = "windmill 101 warp"
    DRIFTING_QUARRY_PLINTH_WARP = "drifting quarry plinth warp"
    FALL_TO_WINDMILL_103_ROUTE = "fall to windmill 103 route"
    SKY_TO_WINDMILL_103_GLAIVE_WARP = "sky to windmill 103 glaive warp"
    SKY_TO_WINDMILL_103_GLAIVE_WARP_EXPERT = "sky to windmill 103 glaive warp (expert)"
    INITIATION_SITE_CLIMB_THORNY_SECRET_WARP = "initiation site climb thorny secret warp"
    INITIATION_SITE_WITHOUT_BURST = "initiation site without burst"
    HERMIT_GLAIVE_WARP = "hermit glaive warp"
    FERRY_BLOOMS = "ferry blooms"


class LogicTricks(OptionSet):
    """Set various tricks for logic in Echo Weaver.
    Format as a comma-separated list of LogicTrick names:

    All
        Alias to enable all tricks.

    Locker 6 without Twin Sight
        [Beginner] Twin Sight isn't required to open the 6 lockers if their positions and order is known.

    West Comms Plinth Glaive Warp
        [Intermediate] A precise glaive throw allows warping directly up to the plinth.

    Above Cathedral Entrance without Double Jump
        [Intermediate] Precise movement allows climbing above the Cathedral entrance without double jump.

    Escape Cathedral without The Path
        [Intermediate] Enables using a key from the top of the Cathedral to exit without The Path.

    Escape Cathedral without The Path (Expert)
        [Expert] Requires even fewer movement abilities to escape the Cathedral without The Path.

    Spillways Backwards with Bloom
        [Intermediate] The fly room can be skipped when climbing to the top of the Spillways by heading towards Z and
        using a bloom.

    Jump Over Reservoir Shield Enemy
        [Beginner] A well-timed jump avoids killing a shield enemy at the Reservoir entrance.

    Death Warp Jump
        [Intermediate] Enables using death warps to gain a little extra height. This can make traversing the map take
        significantly more time.

    East Lake Tunnel with Death Warp
        [Beginner] A death warp provides extra height to reach and traverse the east lake tunnel with fewer movement
        abilities: grapple, burst, or double jump + wall jump + break time.

    Flooded Arboretum with Death-Warp Burst
        [Intermediate] A combination of a death warp and a well-timed burst is sufficient to get through a laser
        barrier blocking the way to the flooded Arborerum location.

    Cathedral Depths Dark Room Glaive Warp
        [Beginner] The Cathedral Depths dark room can be skipped with a glaive warp from near the sync point.

    Burst into Cathedral Depths Locked Room
        [Intermediate] Both the rotating wall and the locked door blocking the Cathedral Depths locked room can be
        bypassed by breaking time and bursting at the right height.

    Lower Chapel Skybridge with Burst
        [Intermediate] It's possible to land on the lower platform with a precise burst through the floor of the
        skybridge.

    Nova's Quiz
        [Beginner] With memorized answers, Nova's quest reward can be obtained just by completing the quiz and going to
        the Forgotten Annex.

    Assembly Plinth Wall Jump
        [Expert] Well-timed wall jumps are sufficient to complete the Assembly Plinth.

    Mid-Tutorial Secret Wall Jump
        [Intermediate] The mid-tutorial secret can be reached with rupture, wall jump, and burst.

    Prison Cell Wall Jump
        [Expert] The upper right prison cell can be completed by using i-frames from the saw blades to jump up the
        right-hand side. Expect to take at least 3 hits (1.5 damage).

    Windmill 101 Slide-Jump
        [Intermediate] The location near the bottom of the Windmill 101 climb can be reached by slide-jumping off a
        platform and passing underneath the jellyfish. May be combined wtih Windmill 101 Warp.

    Windmill 101 Warp
        [Intermediate] The location near the bottom of the Windmill 101 climb can be approached by glaive-warping from
        the start of the Windmill 102 climb, which can in turn be reached with a glaive warp. This avoids using double
        jump to climb trees. May be combined with Windmill 101 Side-Jump.

    Drifting Quarry Plinth Warp
        [Intermediate] The plinth can be reached without Rupture by glaive warping up from Enth torch below the plinth,
        throwing the glaive through the pipe, and glaive warping again.

    Fall to Windmill 103 Route
        [Beginner] The beginning of the Windmill 103 route can be skipped by falling from the beginning of the
        tree-hopping tutorial. This avoids needing Rupture.

    Sky to Windmill 103 Glaive Warp
        [Intermediate] It's possible to reach the Windmill 103 area from Tetsa's lab by glaive warping down from just
        outside Z's area, then grappling to the right to an off-screen grapple point. This avoids needing Rupture.

    Sky to Windmill 103 Glaive Warp (Expert)
        [Expert] The Sky to Windmill 103 Glaive Warp can be done without double jump by first glaive warping to Z the
        Early Initiation Site Climb location. It's possible to get back to the Enth torch at Tetsa's Lab by slide-
        jumping off the platform below the Early Initiation Site Climb location and grappling to the leftmost grapple
        point.

    Initiation Site Climb Thorny Secret Warp
        [Intermediate] The location can be reached by glaive warping from part-way up the Windmill 102 climb, avoiding
        the need for Burst.

    Initiation Site without Burst
        [Expert] The initiation site climb can be completed with just double jump and glaive grapple by taking a hit
        to jump through the thorn barrier. Twin Sight makes the glaive grapples easier but is not required.

    Hermit Glaive Warp
        [Expert] The Town Hermit can be reached with just glaive warps. One path is to glaive warp to the Vestry, jump
        off the platform, and throw the glaive at just the right height to hit the side of the Hermit's island.

    Ferry Blooms
        [Expert] Enables needing to ferry blooms significant distances across the map. Most routes start with breaking
        through the laser barrier in the Lower Chapel to the Cathedral Depths, then using the Paternost to get a bloom
        from the Forgotten Annex.
    """
    display_name = "Logic Tricks"
    valid_keys = ["all"] + list(LogicTrick)
    valid_keys_casefold = True


class _OutputPlando(Toggle):
    """Enables outputing a plando.json file for building stand-alone mods."""
    visibility = Visibility.none


@dataclasses.dataclass
class EchoWeaverOptions(PerGameCommonOptions):
    goal: Goal
    glide: Glide
    logic_tricks: LogicTricks
    output_plando: _OutputPlando
