from collections.abc import Generator, Iterable
import contextlib
from copy import deepcopy
from typing import override

from BaseClasses import CollectionState

from .bases import EchoWeaverTestBase
from ..constants import EventLocation, Item, Location
from ..options import LogicTrick


class LocationRulesTest(EchoWeaverTestBase):
    run_default_tests = False
    options = {"progressive_glaive": "off"}

    @override
    def assertAccessDependency(
        self,
        locations: list[str],
        possible_items: Iterable[Iterable[str]],
        only_check_listed: bool = False,
        sweep_for_advancements: bool = False,
    ) -> None:
        # Check accessibility with only the provided items.
        for item_names in possible_items:
            state = CollectionState(self.multiworld)
            for item in self.get_items_by_name(item_names):
                state.collect(item, prevent_sweep=True)
            if sweep_for_advancements:
                state.sweep_for_advancements()
            for location in locations:
                self.assertTrue(state.can_reach(location, "Location", self.player),
                                f"{location} is not reachable with {item_names}")

        super().assertAccessDependency(locations, possible_items, only_check_listed)

        # Check that all items are required for accessibility.
        for i, item_names in enumerate(possible_items):
            items = self.get_items_by_name(item_names)
            base_state = CollectionState(self.multiworld)
            for item in items:
                base_state.collect(item, prevent_sweep=True)
            for item in items:
                if sweep_for_advancements:
                    state = base_state.copy()
                    state.remove(item)
                    state.sweep_for_advancements()
                else:
                    base_state.remove(item)
                    state = base_state
                for location in locations:
                    self.assertFalse(state.can_reach(location, "Location", self.player),
                                     f"{location} is reachable without {item} (possible_items[{i}]). "
                                     f"State={[str(k) for k in state.prog_items[self.player].keys()]}")
                if not sweep_for_advancements:
                    base_state.collect(item, prevent_sweep=True)

    @contextlib.contextmanager
    def withTricks(self, *tricks: str) -> Generator[None]:
        """Temporarily enables the specified tricks."""
        default_options = self.options
        self.options = deepcopy(default_options)
        self.options.setdefault("logic_tricks", set()).update(tricks)
        try:
            self.world_setup(self.multiworld.seed)
            yield
        finally:
            self.options = default_options

    def test_drained_reservoir(self) -> None:
        self.assertAccessDependency(
            [Location.DRAINED_RESERVOIR],
            [
                # You need to get up the thing, plus rupture the wall. Any combination works
                # But you need wall jump if you don't have glaive
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                ],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # With Folding, you need to get up to the piece, which requires only burst or grapple
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_west_lake_cave(self) -> None:
        self.assertAccessDependency(
            [Location.WEST_LAKE_CAVE],
            [
                # Little puzzle, need to jump glaiveless, so no just Grapple
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_west_comms_plinth(self) -> None:
        possible_items = [
            # Either Fold in and jump
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Or come via the top
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.WEST_COMMS_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.WEST_COMMS_PLINTH],
                possible_items + [
                    # Glaiveless
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_above_pumphouse(self) -> None:
        possible_items = [
            # Fold in, move on
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Two moves plus burst
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            # Ocean to Central Comms, then wait for the lake to drain.
            [Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_AMPLIFICATION],
            [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.GRAPPLE],
        ]
        self.assertAccessDependency([Location.ABOVE_PUMPHOUSE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.ABOVE_PUMPHOUSE],
                possible_items + [
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_nova_at_lake(self) -> None:
        possible_items = [
            # Glaive up to town, Banish Nova, Drop down the hole, open the dark room, throw the glaive back to
            # refuge, Go to top of cathedral, , walk down to courtyard, Banish Nova, warp back to refuge, banish
            # nova again, warp to pipe, walk off the pier.
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her.
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her.
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            # Warp to Refuge, head to Cathedral, wait for nova to come, banish her, path to town, banish her, go to
            # lake via Ocean, find her.
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.THE_PATH],
            [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.NOVA_AT_LAKE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.NOVA_AT_LAKE],
                possible_items + [
                    # Glaiveless to Courtyard, Wait for nova to come, banish her, path to town, banish her, path to
                    # lake, find her.
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_central_lakebed(self) -> None:
        possible_items = [
            # Fold plus any move
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Take Ocean to Central Comms, then wait for the lake to drain
            [Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_AMPLIFICATION],
            [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.GRAPPLE],
        ]
        self.assertAccessDependency([Location.CENTRAL_LAKEBED], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.CENTRAL_LAKEBED],
                possible_items + [
                    # Glaiveless
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_central_comms_plinth(self) -> None:
        possible_items = [
            # Methods to get Ivo seed there, then fold in
            [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT],
        ]
        self.assertAccessDependency([Location.CENTRAL_COMMS_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.CENTRAL_COMMS_PLINTH],
                possible_items + [
                    # If not folding in, you have to bring a bloom
                    [
                        Item.DOUBLE_JUMP,
                        Item.WALL_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                        Item.RUPTURE,
                        Item.THE_PATH,
                    ],
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                        Item.GRAPPLE,
                        Item.RUPTURE,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

    def test_east_shore_secret(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_SHORE_SECRET],
            [
                # Minimum requirements
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_east_lake_tunnel(self) -> None:
        possible_items = [
            # Normal pathing + Rupture
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            # Via the Pumphouse.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.EAST_LAKE_TUNNEL], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.EAST_LAKE_TUNNEL],
                possible_items + [
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_east_comms_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_COMMS_PLINTH],
            [
                # Fold in and burst carefully
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                # Everything else is just complete it like normal
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_below_east_comms(self) -> None:
        self.assertAccessDependency(
            [Location.BELOW_EAST_COMMS],
            [
                # You can just do it, throw the glaive when at the bottom
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                # Either Burst or Grapple can be used, just have to get here
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_flooded_arboretum(self) -> None:
        possible_items = [
            # Work Backwards using death warps from Central Comms
            [
                Item.GRAPPLE,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
            ],
            [
                Item.WALL_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_UNBINDING,
            ],
            # Coming From Spawn, beat the gate, escort the bloom
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            [Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.FLOODED_ARBORETUM], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.FLOODED_ARBORETUM],
                possible_items + [
                    # Glaiveless
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP):
            possible_items[0].remove(Item.GRAPPLE)
            self.assertAccessDependency(
                [Location.FLOODED_ARBORETUM],
                possible_items + [
                    [
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.REVELATION_OF_NEXUS,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                    ],
                ],
                only_check_listed=True,
            )

    def test_vestry_supply_crate(self) -> None:
        possible_items = [
            # Get to Vestry, use a movement to get to the roll
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Warp to upper cathedral.
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            # Work Backwards using death warps from Central Comms
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
        ]
        self.assertAccessDependency([Location.VESTRY_SUPPLY_CRATE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP):
            self.assertAccessDependency(
                [Location.VESTRY_SUPPLY_CRATE],
                possible_items + [
                    [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                ],
                only_check_listed=True,
            )

    def test_wash_plateau(self) -> None:
        self.assertAccessDependency(
            [Location.WASH_PLATEAU],
            [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                # From top of Cathedral
                [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_wash_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.WASH_PLINTH],
            [
                # Just do it
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_above_cathedral_gate(self) -> None:
        possible_items = [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                # Top of Cathedral, on balcony, land on balcony, jump towards courtyard, land on a thing, parkour
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.ABOVE_CATHEDRAL_GATE],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_DOUBLE_JUMP):
            self.assertAccessDependency(
                [Location.ABOVE_CATHEDRAL_GATE],
                possible_items + [[Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH]],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.ABOVE_CATHEDRAL_GATE],
                possible_items + [[Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING]],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.ABOVE_CATHEDRAL_GATE_WITH_GLAIVE_GRAPPLE):
            self.assertAccessDependency(
                [Location.ABOVE_CATHEDRAL_GATE],
                possible_items + [[Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH]],
                only_check_listed=True,
            )

    def test_cathedral_balcony(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_BALCONY],
            [
                # Go to top of Cathedral. On balcony, land ON the balcony
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_great_loom_control_plinth(self) -> None:
        possible_items = [
            # Top of Cathedral, go down a floor, grab the key, warp up, Do the room.
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.GREAT_LOOM_CONTROL_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.GREAT_LOOM_CONTROL_PLINTH],
                possible_items + [
                    # Glaiveless pathing
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                    # Top of Cathedral, ferrying bloom. Use Bloom, Go up middle shaft
                    [
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

    def test_cathedral_gear_room(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_GEAR_ROOM],
            [
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                # Go to the top, do the jump puzzle
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                # If you have Folding, you literally just throw right after the book
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_lower_chapel_secret(self) -> None:
        self.assertAccessDependency(
            [Location.LOWER_CHAPEL_SECRET],
            [
                # Glaiveless pathing
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Ocean Pathing
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS],
                # Waiting for Verrik to leave makes double jump sufficient.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS],
                # Ocean Pathing with Glaive
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # With the sync, just normal pathing to the secret
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_forgotten_annex_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.FORGOTTEN_ANNEX_PLINTH],
            [
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_forgotten_annex_secret(self) -> None:
        self.assertAccessDependency(
            [Location.FORGOTTEN_ANNEX_SECRET],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_cathedral_depths_dark_room(self) -> None:
        possible_items = [
            # Glaiveless pathing
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            # Warp to upper Cathedral.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            # Or Break Time
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
            # And you need wall Jump if you have double jump
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_DARK_ROOM],
            possible_items,
            only_check_listed=True,
            sweep_for_advancements=True,
        )

        with self.withTricks(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.CATHEDRAL_DEPTHS_DARK_ROOM],
                possible_items + [
                    # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                    [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                ],
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_cathedral_depths_sarcophagi(self) -> None:
        possible_items = [
            # Glaiveless pathing
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            # Warp to upper Cathedral.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            # Or Break Time
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
            # And you need wall Jump if you have double jump
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_SARCOPHAGI],
            possible_items,
            only_check_listed=True,
            sweep_for_advancements=True,
        )

        with self.withTricks(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.CATHEDRAL_DEPTHS_SARCOPHAGI],
                possible_items + [
                    # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                    [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                    [Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                ],
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_cathedral_depths_plinth(self) -> None:
        possible_items = [
            # If starting with the Glaive, you'll need either two abilities
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_PLINTH],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.CATHEDRAL_DEPTHS_PLINTH],
                possible_items + [
                    # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                    [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                    [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.CATHEDRAL_DEPTHS_PLINTH],
                possible_items + [
                    # Glaiveless pathing
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                    # Or Break Time
                    [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                    # And you need wall Jump if you have double jump
                    [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_prison_block_plinth(self) -> None:
        possible_items = [
            # Glaive gets you to the top of the cathedral. With Folding, you just go to the right. With Recall, you
            # take the paternost down. Solving the jumping puzzle can be done with any basic movement, double jump
            # requires wall jump to clear the jump above the key. Prison itself is solvable with any basic
            # movement.
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.THE_PATH],
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.PRISON_BLOCK_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.PRISON_BLOCK_PLINTH],
                possible_items + [
                    # Glaiveless, Pathing to elevator, clear the gap, go down grab a bloom, go to the top, cross the
                    # long line, go down, burst your way through.
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_access_elevator_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.ACCESS_ELEVATOR_PLINTH],
            [
                # Using routing from the book, go the LONG way to spillways, jump the gap
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # Basics + way across spike pit
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_spillways_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.SPILLWAYS_PLINTH],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_spillways_unlit_torch_room(self) -> None:
        self.assertAccessDependency(
            [Location.SPILLWAYS_UNLIT_TORCH_ROOM],
            [
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_access_elevator_shaft(self) -> None:
        self.assertAccessDependency(
            [Location.ACCESS_ELEVATOR_SHAFT],
            [
                # Either long way without folding, or just fold in
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_central_spillways_spike_room(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_SPILLWAYS_SPIKE_ROOM],
            [
                # Long way, or Fold in, plus a method to get the water lowered
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_anchor_node_vera_ledge(self) -> None:
        self.assertAccessDependency(
            [Location.ANCHOR_NODE_VERA_LEDGE],
            [
                # Either Corpse Warp plus height to make it up
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_TWIN_SIGHT],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                [
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GRAPPLE,
                ],
                # Long Way
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # Fold In
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_spillways_lakebed(self) -> None:
        self.assertAccessDependency(
            [
                Location.SPILLWAYS_LAKEBED_LEFT,
                Location.SPILLWAYS_LAKEBED_CENTER,
                Location.SPILLWAYS_LAKEBED_RIGHT,
            ],
            [
                # Corpse Warp, Churn, Warp to your corpse
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_TWIN_SIGHT],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                # Fold In, grab the bloom from the corpse in spillways
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                # Long Way, grab the bloom from the corpse in spillways
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                ],
            ],
            only_check_listed=True,
        )

    def test_back_of_spillways_access_tunnel(self) -> None:
        possible_items = [
            # Glaive open the left, you have to rupture the left wall. Then just make it over a small bump with your
            # own flavour.
            [Item.DOUBLE_JUMP, Item.GLAIVE, Item.RUPTURE],
            [Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.DEATH_WARP_JUMP):
            self.assertAccessDependency(
                [Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL],
                possible_items + [[Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE]],
                only_check_listed=True,
            )

    def test_front_of_spillways_access_tunnel(self) -> None:
        self.assertAccessDependency(
            [Location.FRONT_OF_SPILLWAYS_ACCESS_TUNNEL],
            [
                # Enter the room to the left by breaking it. Enter top area with break + burst or folding.
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_end_of_tutorial_secret(self) -> None:
        possible_items = [
            # Double and Burst let you do tutorial area,
            [Item.DOUBLE_JUMP],
            [Item.REVELATION_OF_AMPLIFICATION],
            # Glaive Grapple lets you do the tutorial
            [Item.GRAPPLE, Item.GLAIVE],
            # Folding lets you go to Refuge, fall down, use the platform, roll in, hurl your glaive into the
            # platform, roll back to the prior room, fall down, then warp with height.
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.END_OF_TUTORIAL_SECRET], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.DEATH_WARP_JUMP):
            self.assertAccessDependency(
                [Location.END_OF_TUTORIAL_SECRET],
                possible_items + [[Item.REVELATION_OF_NEXUS]],
                only_check_listed=True,
            )

    def test_assembly_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.ASSEMBLY_PLINTH],
            [
                # Folding or Rupture needed to trigger removing the red wall. Wall Jump needed to get up column,
                # Burst/Double Jump needed to make the last jump at the end.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Break time + Burst gets you into the area. Glaive Grapple or Wall Jump makes it up the column
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_assembly_gate_control_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.ASSEMBLY_GATE_CONTROL_PLINTH],
            [
                # Burst from first room, use elevator, Break through gate.
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Break Time or Sync needed to beat the gate. Double Jump or Grapple needed to get height. Burst can be
                # used if using Sync.
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_prototype_node_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.PROTOTYPE_NODE_PLINTH],
            [
                # Recall needed if using the normal path. Double Jump+Wall Jump or Burst needed to make it up in the
                # maze.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_lower_chapel_skybridge(self) -> None:
        possible_items = [
            # Make it past the Door, then go down, either rupture or break burst
            [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.DOUBLE_JUMP],
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency(
            [Location.LOWER_CHAPEL_SKYBRIDGE],
            possible_items,
            only_check_listed=True,
            sweep_for_advancements=True,
        )

        with self.withTricks(LogicTrick.SKYBRIDGE_WITH_BURST):
            possible_items[1].remove(Item.DOUBLE_JUMP)
            self.assertAccessDependency(
                [Location.LOWER_CHAPEL_SKYBRIDGE],
                possible_items,
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_old_quarry_road_plinth(self) -> None:
        possible_items = [
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Ocean up, use the sync point
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
        ]
        self.assertAccessDependency([Location.OLD_QUARRY_ROAD_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.OLD_QUARRY_ROAD_PLINTH],
                possible_items + [
                    # Glaiveless
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.SKY_TO_OLD_QUARRY_ROAD_GLAIVE_WARP):
            possible_items[1].remove(Item.REVELATION_OF_UNBINDING)
            self.assertAccessDependency([Location.OLD_QUARRY_ROAD_PLINTH], possible_items, only_check_listed=True)

    def test_near_old_quarry_road_plinth(self) -> None:
        possible_items = [
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.NEAR_OLD_QUARRY_ROAD_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.NEAR_OLD_QUARRY_ROAD_PLINTH],
                possible_items + [
                    # Glaiveless
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.SKY_TO_OLD_QUARRY_ROAD_GLAIVE_WARP):
            possible_items[3].remove(Item.REVELATION_OF_UNBINDING)
            self.assertAccessDependency([Location.NEAR_OLD_QUARRY_ROAD_PLINTH], possible_items, only_check_listed=True)

    def test_windmill_101_climb(self) -> None:
        possible_items = [
            # Ocean up, Sync, churn, grab a bloom, warp to sync, Go up a bit, throw the glaive to the left, grab
            # the bloom, warp to the glaive, break midair.
            [
                Item.DOUBLE_JUMP,
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            # Ocean up, you can jump the trees, till the grapple, Chain grapple, glaive grapple to the left
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
        ]
        self.assertAccessDependency([Location.WINDMILL_101_CLIMB], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.WINDMILL_101_WARP):
            self.assertAccessDependency(
                    [Location.WINDMILL_101_CLIMB],
                    possible_items + [
                        [
                            Item.REVELATION_OF_AMPLIFICATION,
                            Item.REVELATION_OF_NEXUS,
                            Item.GLAIVE,
                            Item.REVELATION_OF_FOLDING,
                        ],
                    ],
                    only_check_listed=True,
                )

        with self.withTricks(LogicTrick.FERRY_BLOOMS, LogicTrick.WINDMILL_101_WARP):
            self.assertAccessDependency(
                [Location.WINDMILL_101_CLIMB],
                possible_items + [
                    # Ferry Bloom via glaiveless route. Bloom into lower quarry. Parkour up to the corpse, bloom to the
                    # main area, you have enough time to burst up a bit and make it to the Enth.
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                    # Ferry Bloom to town.
                    [
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.GLAIVE,
                        Item.REVELATION_OF_FOLDING,
                    ],
                ],
                only_check_listed=True,
            )

    def test_early_initiation_site_climb(self) -> None:
        possible_items = [
            # Warp up, Jump your way over, double jump and burst up, throw right, lodge it in the jellyfish.
            [
                Item.DOUBLE_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_NEXUS,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            # Warp up, jump over doing a long jump to make the grapple
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_NEXUS],
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
        ]
        self.assertAccessDependency([Location.EARLY_INITIATION_SITE_CLIMB], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.EARLY_INITIATION_SITE_CLIMB],
                possible_items + [
                    # Glaiveless
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

    def test_drifting_quarry_plinth(self) -> None:
        possible_items = [
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            [
                Item.DOUBLE_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.GLAIVE,
                Item.RUPTURE,
                Item.THE_PATH,
            ],
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            [
                Item.DOUBLE_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.GLAIVE,
                Item.RUPTURE,
                Item.THE_PATH,
            ],
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.DRIFTING_QUARRY_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.DRIFTING_QUARRY_PLINTH_WARP):
            self.assertAccessDependency(
                [Location.DRIFTING_QUARRY_PLINTH],
                possible_items + [
                    [
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GLAIVE,
                        Item.REVELATION_OF_FOLDING,
                    ],
                ],
                only_check_listed=True,
            )

    def test_below_drifting_quarry_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.BELOW_DRIFTING_QUARRY_PLINTH],
            [
                # You can chuck from on top of the balcony left and get right there
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Get Below the target, Double Jump or Wall jump, Burst up, Grapple, repeat
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_initiation_site_plinth(self) -> None:
        possible_items = [
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
                Item.THE_PATH,
            ],
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
                Item.THE_PATH,
            ],
            [
                Item.WALL_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.THE_PATH,
            ],
            [
                Item.DOUBLE_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.THE_PATH,
            ],
        ]
        self.assertAccessDependency([Location.INITIATION_SITE_PLINTH], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.INITIATION_SITE_WITHOUT_BURST):
            self.assertAccessDependency(
                [Location.INITIATION_SITE_PLINTH],
                possible_items + [
                    [
                        Item.DOUBLE_JUMP,
                        Item.WALL_JUMP,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.INITIATION_SITE_PLINTH],
                possible_items + [
                    # Glaiveless
                    [
                        Item.DOUBLE_JUMP,
                        Item.WALL_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

    def test_prototype_node(self) -> None:
        self.assertAccessDependency(
            [Location.PROTOTYPE_NODE],
            [
                # Same as the plinth, you just get to ferry a bloom
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_tomb_of_the_traitor(self) -> None:
        self.assertAccessDependency(
            [Location.TOMB_OF_THE_TRAITOR],
            [
                [Item.GLAIVE, Item.GRAPPLE, Item.THE_PATH],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.DOUBLE_JUMP, Item.THE_PATH],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_AMPLIFICATION, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_reservoir_entrance(self) -> None:
        possible_items = [
            # You need to get up the thing, plus rupture the wall. Any combination works
            [
                Item.DOUBLE_JUMP,
                Item.WALL_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GLAIVE,
                Item.RUPTURE,
                Item.THE_PATH,
            ],
            # But you need wall jump if you don't have glaive
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.RESERVOIR_ENTRANCE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.JUMP_OVER_RESERVOIR_SHIELD_ENEMY):
            self.assertAccessDependency(
                [Location.RESERVOIR_ENTRANCE],
                possible_items + [
                    # Ladder up the wall, ladder up towards the right bug, facetank and just jump over his next charge,
                    # then either grapple or burst up, or fold up and cancel with double jump.
                    [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT],
                    [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                    [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                ],
                only_check_listed=True,
            )

    def test_east_lake_drainable_cave(self) -> None:
        possible_items = [
            # Letting you ferry a Bloom
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            [Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            # Need recall since you can't ferry both bloom and glaive
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            # Folding plus a single move and break to beat the water
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [
                Item.DOUBLE_JUMP,
                Item.WALL_JUMP,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            # Single move plus folding and rupture
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            [Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            # Or you can just get down there with Rupture from above
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.EAST_LAKE_DRAINABLE_CAVE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.EAST_LAKE_DRAINABLE_CAVE],
                possible_items + [
                    # Glaiveless
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_east_comms_alcove(self) -> None:
        possible_items = [
            # Folding Plus Rupture
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            # Glaiveless, plus glaive
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.RUPTURE,
            ],
        ]
        self.assertAccessDependency([Location.EAST_COMMS_ALCOVE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.EAST_COMMS_ALCOVE],
                possible_items + [[
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                ]],
                only_check_listed=True,
            )

    def test_vestry_secret(self) -> None:
        possible_items = [
            # From Spawn, just go up to it
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.REVELATION_OF_FOLDING,
            ],
            # Work Backwards from Central Comms
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
        ]
        self.assertAccessDependency([Location.VESTRY_SECRET], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP):
            self.assertAccessDependency(
                [Location.VESTRY_SECRET],
                possible_items + [
                    [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                    [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                    [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                ],
                only_check_listed=True,
            )

    def test_rupture_tutorial(self) -> None:
        self.assertAccessDependency(
            [Location.RUPTURE_TUTORIAL],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_wash_cave(self) -> None:
        self.assertAccessDependency(
            [Location.WASH_CAVE],
            [
                # From Cathedral Top
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Note: This thin wall in NOT Breakable, so this is the only path
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_above_cathedral_entrance(self) -> None:
        self.assertAccessDependency(
            [Location.ABOVE_CATHEDRAL_ENTRANCE],
            [
                # Cathedral top, stand on balcony, hit it on the way down
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
                [Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_central_cathedral_secret(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_CATHEDRAL_SECRET],
            [
                # Here's a fun one. Warp to the top of the cathedral. Go down, drop the boxes, go towards Z's room,
                # book warp and return.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # That will force the map to reset, but the Cathedral box despawns the top box, so you now have access.
                # Just jump back, rupture it open, Profit
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # If flinging is considered “glitch”, the path is open the door to the right, go back to the paternost,
                # do the jump puzzle up there, book and back.
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                # Can be done via the prison trap. If you come while he is in the prison, you can pre-set the glaive,
                # and not require recall.
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_near_anchor_node_mercy(self) -> None:
        self.assertAccessDependency(
            [Location.NEAR_ANCHOR_NODE_MERCY],
            [
                # Minimum requirements, just fall from above, grabbing a spare from the nexus if needed.
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_upper_right_prison_cell(self) -> None:
        possible_items = [
            # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and
            # burst right. You can then burst under that big gear, and then fall down, and burst into the cell
            # itself.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You
            # can burst, and jump to get up to the top.
            [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            # Glaiveless pathing
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.UPPER_RIGHT_PRISON_CELL],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.UPPER_RIGHT_PRISON_CELL],
                possible_items + [
                    # Just bring a bloom to the room.
                    [Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                    [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_spillways_remnant_room(self) -> None:
        self.assertAccessDependency(
            [Location.SPILLWAYS_REMNANT_ROOM],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_spillways_closet(self) -> None:
        self.assertAccessDependency(
            [Location.SPILLWAYS_CLOSET],
            [
                [
                    Item.GRAPPLE,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_mid_tutorial_secret(self) -> None:
        self.assertAccessDependency(
            [Location.MID_TUTORIAL_SECRET],
            [
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_monitoring_and_observation(self) -> None:
        self.assertAccessDependency(
            [Location.MONITORING_AND_OBSERVATION],
            [
                # Go to M&O, wall jump to the end, use height to get in
                [Item.DOUBLE_JUMP, Item.WALL_JUMP],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION],
                # Use the grapple Points, and since you still can't get in via just the grapple point, extra height
                [Item.DOUBLE_JUMP, Item.GRAPPLE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE],
                [Item.GRAPPLE, Item.GLAIVE],
                # Be immune to damage, walk over the spikes, the jump in
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_advanced_research_secret(self) -> None:
        possible_items = [
            # Go up elevator, drop down, get on the other side of the box
            [Item.DOUBLE_JUMP],
            [Item.WALL_JUMP],
            [Item.REVELATION_OF_AMPLIFICATION],
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.GRAPPLE, Item.GLAIVE],
        ]
        self.assertAccessDependency(
            [Location.ADVANCED_RESEARCH_SECRET],
            possible_items,
            only_check_listed=True,
            sweep_for_advancements=True,
        )

        with self.withTricks(LogicTrick.DEATH_WARP_JUMP):
            self.assertAccessDependency(
                [Location.ADVANCED_RESEARCH_SECRET],
                possible_items + [[Item.REVELATION_OF_NEXUS]],
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_prototype_node_crates(self) -> None:
        self.assertAccessDependency(
            [Location.PROTOTYPE_NODE_CRATES],
            [
                # Via Advanced Research to Assembly Gate.
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_old_quarry_road_basecamp(self) -> None:
        self.assertAccessDependency(
            [Location.OLD_QUARRY_ROAD_BASECAMP],
            [
                # Glaive and Grapple your way in. Leave your Glaive in the room. Jump across the pit, up the pillar,
                # and fold back down.
                [Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.THE_PATH,
                ],
            ],
            only_check_listed=True,
        )

    def test_initiation_site_climb_thorny_secret(self) -> None:
        possible_items = [
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE],
            [
                Item.WALL_JUMP,
                Item.GRAPPLE,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GLAIVE,
                Item.THE_PATH,
            ],
        ]
        self.assertAccessDependency(
            [Location.INITIATION_SITE_CLIMB_THORNY_SECRET],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.INITIATION_SITE_CLIMB_THORNY_SECRET],
                possible_items + [
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.INITIATION_SITE_CLIMB_THORNY_SECRET_WITH_BURST):
            self.assertAccessDependency(
                [Location.INITIATION_SITE_CLIMB_THORNY_SECRET],
                [[Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE]],
                only_check_listed=True,
            )

    def test_windmill_103_underground_secret(self) -> None:
        possible_items = [
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE],
        ]
        self.assertAccessDependency(
            [Location.WINDMILL_103_UNDERGROUND_SECRET],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.FALL_TO_WINDMILL_103_ROUTE):
            possible_items[0].remove(Item.RUPTURE)
            possible_items[1].remove(Item.RUPTURE)
            self.assertAccessDependency(
                [Location.WINDMILL_103_UNDERGROUND_SECRET],
                possible_items,
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.FALL_TO_WINDMILL_103_ROUTE, LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.WINDMILL_103_UNDERGROUND_SECRET],
                possible_items + [
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.GRAPPLE,
                        Item.REVELATION_OF_UNBINDING,
                        Item.THE_PATH,
                    ],
                ],
                only_check_listed=True,
            )

    def test_below_initiation_site(self) -> None:
        possible_items = [
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_NEXUS],
            [
                Item.DOUBLE_JUMP,
                Item.WALL_JUMP,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.GRAPPLE,
                Item.REVELATION_OF_NEXUS,
            ],
        ]
        self.assertAccessDependency([Location.BELOW_INITIATION_SITE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.INITIATION_SITE_WITHOUT_BURST):
            self.assertAccessDependency(
                [Location.BELOW_INITIATION_SITE],
                possible_items + [
                    [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_NEXUS],
                ],
                only_check_listed=True,
            )

    def test_below_west_comms(self) -> None:
        self.assertAccessDependency(
            [Location.BELOW_WEST_COMMS],
            [
                # Folding And breaking through
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Ocean can also be used to break through
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                # With the ocean, you only need grapple
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                # But any other normal non-glaiveless path works
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_east_lake_floodable_cave(self) -> None:
        possible_items = [
            # Ocean and breaking in
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            # Ocean and getting in
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            # Folding and getting in
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # And just normal ways in
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.EAST_LAKE_FLOODABLE_CAVE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.EAST_LAKE_FLOODABLE_CAVE],
                possible_items + [
                    # Glaiveless
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_way_above_cathedral_entrance(self) -> None:
        possible_items = [
            # Cathedral top, go over the top, Throw below the vestige, hit the brambles. Fold, throw higher than
            # last time.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
            [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            # Cathedral top, go over top with broken time
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
            [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency([Location.WAY_ABOVE_CATHEDRAL_ENTRANCE], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.WAY_ABOVE_CATHEDRAL_ENTRANCE],
                possible_items + [
                    [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_cathedral_depths_grave(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_GRAVE],
            [
                # Glaiveless pathing
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Go up and over the balcony, jump to the bottom of the pit, open the statue, grab a bloom, grab the
                # thing.
                [Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.GRAPPLE, Item.THE_PATH],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_cathedral_depths_locked_room(self) -> None:
        possible_items = [
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.THE_PATH],
            # Or Break Time
            [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
            # And you need wall Jump if you have double jump
            [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_LOCKED_ROOM],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.CATHEDRAL_DEPTHS_DARK_ROOM_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.CATHEDRAL_DEPTHS_LOCKED_ROOM],
                possible_items + [
                    [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
                ],
                only_check_listed=True,
            )

    def test_lower_right_prison_cell(self) -> None:
        possible_items = [
            # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and
            # burst right. You can then burst under that big gear, and then fall down, and burst into the cell
            # itself.
            [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.THE_PATH],
            # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You
            # can burst, and jump to get up to the top.
            [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.THE_PATH],
            # Glaiveless pathing
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.THE_PATH],
        ]
        self.assertAccessDependency(
            [Location.LOWER_RIGHT_PRISON_CELL],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.LOWER_RIGHT_PRISON_CELL],
                possible_items + [
                    # Just bring a bloom to the room.
                    [Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                    [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.THE_PATH],
                ],
                only_check_listed=True,
                sweep_for_advancements=True,
            )

    def test_outside_red_room(self) -> None:
        possible_items = [
            # Get in the expected way
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT, Item.GRAPPLE],
            # Get in through the floor
            [
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.RUPTURE,
                Item.REVELATION_OF_FOLDING,
            ],
        ]
        self.assertAccessDependency([Location.OUTSIDE_RED_ROOM], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            self.assertAccessDependency(
                [Location.OUTSIDE_RED_ROOM],
                possible_items + [
                    # Ferry the bloom from spawn
                    [
                        Item.DOUBLE_JUMP,
                        Item.REVELATION_OF_AMPLIFICATION,
                        Item.REVELATION_OF_UNBINDING,
                        Item.GLAIVE,
                        Item.RUPTURE,
                        Item.THE_PATH
                    ],
                ],
                only_check_listed=True,
            )

    def test_lower_spillways_secret(self) -> None:
        self.assertAccessDependency(
            [Location.LOWER_SPILLWAYS_SECRET],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_locker_6(self) -> None:
        self.assertAccessDependency(
            [Location.LOCKER_6],
            [
                [Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.GRAPPLE, Item.THE_PATH],
                # As you need to get up twice, you'd need ocean to get a second bloom
                [
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.THE_PATH,
                ],
            ],
            only_check_listed=True,
        )

    def test_assembly_pit_left(self) -> None:
        self.assertTrue(self.can_reach_location(Location.ASSEMBLY_PIT_LEFT))

    def test_assembly_pit_right(self) -> None:
        self.assertAccessDependency(
            [Location.ASSEMBLY_PIT_RIGHT],
            [
                [Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_windmill_103_thorny_secret(self) -> None:
        possible_items = [
            [
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.GLAIVE,
                Item.RUPTURE,
                Item.GRAPPLE,
            ],
        ]
        self.assertAccessDependency([Location.WINDMILL_103_THORNY_SECRET], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.FALL_TO_WINDMILL_103_ROUTE):
            possible_items[0].remove(Item.RUPTURE)
            self.assertAccessDependency(
                [Location.WINDMILL_103_THORNY_SECRET],
                possible_items + [[Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING]],
                only_check_listed=True,
            )

    def test_initiation_site_climb_midpoint(self) -> None:
        possible_items = [
            [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_NEXUS],
        ]
        self.assertAccessDependency([Location.INITIATION_SITE_CLIMB_MIDPOINT], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.INITIATION_SITE_WITHOUT_BURST):
            self.assertAccessDependency(
                [Location.INITIATION_SITE_CLIMB_MIDPOINT],
                possible_items + [
                    [
                        Item.DOUBLE_JUMP,
                        Item.GRAPPLE,
                        Item.GLAIVE,
                        Item.REVELATION_OF_NEXUS,
                    ],
                ],
                only_check_listed=True,
            )

    def test_town_hermit(self) -> None:
        possible_items = [
            # Setup the Death Warp for next round, starting at the upper Cathedral.
            [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.THE_PATH],
            # Setup the Death Warp for next round, starting at central comms
            [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS],
            # Setup the Death Warp for next round
            [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
        ]
        self.assertAccessDependency([Location.TOWN_HERMIT], possible_items, only_check_listed=True)

        with self.withTricks(LogicTrick.HERMIT_WITH_GLAIVE_WARP):
            self.assertAccessDependency(
                [Location.TOWN_HERMIT],
                possible_items + [[Item.GLAIVE, Item.REVELATION_OF_FOLDING]],
                only_check_listed=True,
            )

        with self.withTricks(LogicTrick.EAST_LAKE_TUNNEL_WITH_DEATH_WARP):
            possible_items[0].remove(Item.DOUBLE_JUMP)
            possible_items[0].remove(Item.GLAIVE)
            possible_items[0].remove(Item.THE_PATH)
            possible_items[1].remove(Item.WALL_JUMP)
            self.assertAccessDependency([Location.TOWN_HERMIT], possible_items, only_check_listed=True)

    def test_vos(self) -> None:
        self.assertAccessDependency(
            [Location.VOS],
            [
                # Starting from Upper Cathedral. Just do all the tasks, go to pump, do that, then come back.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.THE_PATH],
                [
                    Item.DOUBLE_JUMP,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.THE_PATH,
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                # Do Pump, return, do Vos's tasks
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_nova_at_z(self) -> None:
        self.assertAccessDependency(
            [Location.NOVA_AT_Z],
            [
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_tetsa(self) -> None:
        self.assertAccessDependency(
            [Location.TETSA],
            [
                # Via Windmill 103.
                [
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Via the Ocean
                [Item.GLAIVE, Item.REVELATION_OF_NEXUS],
            ],
            only_check_listed=True,
        )

    def test_anchor_node_jurat(self) -> None:
        self.assertAccessDependency(
            [EventLocation.ANCHOR_NODE_JURAT],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_anchor_node_mercy(self) -> None:
        self.assertAccessDependency(
            [EventLocation.ANCHOR_NODE_MERCY],
            [
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_anchor_node_vera(self) -> None:
        self.assertAccessDependency(
            [EventLocation.ANCHOR_NODE_VERA],
            [
                [
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GLAIVE,
                    Item.DOUBLE_JUMP,
                ],
                [
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GLAIVE,
                    Item.REVELATION_OF_AMPLIFICATION,
                ],
                [
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GLAIVE,
                    Item.GRAPPLE,
                ],
            ],
            only_check_listed=True,
        )

    def test_pumphouse(self) -> None:
        self.assertAccessDependency(
            [EventLocation.PUMPHOUSE],
            [
                [Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.GRAPPLE],
                [Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_relic_door(self) -> None:
        self.assertAccessDependency(
            [EventLocation.RELIC_DOOR],
            [
                [
                    Item.GRAPPLE,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_start_room(self) -> None:
        self.assertTrue(self.can_reach_location(Location.START_ROOM))

    def test_slide_tutorial(self) -> None:
        self.assertTrue(self.can_reach_location(Location.SLIDE_TUTORIAL))

    def test_advanced_research_loop(self) -> None:
        self.assertAccessDependency(
            [Location.ADVANCED_RESEARCH_LOOP],
            [
                [Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
            sweep_for_advancements=True,
        )

    def test_z_assembly_shop(self) -> None:
        self.assertAccessDependency(
            [Location.Z_ASSEMBLY_SHOP_1, Location.Z_ASSEMBLY_SHOP_2],
            [
                [Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_z_surface_shop(self) -> None:
        self.assertAccessDependency(
            [Location.Z_SURFACE_SHOP_1, Location.Z_SURFACE_SHOP_2],
            [
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.WALL_JUMP],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_AMPLIFICATION],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.GLAIVE, Item.GRAPPLE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.DOUBLE_JUMP, Item.THE_PATH],
            ],
            only_check_listed=True,
        )

    def test_z_lake_shop(self) -> None:
        possible_items = [
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.GRAPPLE],
            [Item.REVELATION_OF_NEXUS, Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION],
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.DOUBLE_JUMP],
            [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_AMPLIFICATION],
        ]
        self.assertAccessDependency(
            [Location.Z_LAKE_SHOP_1, Location.Z_LAKE_SHOP_2],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.Z_LAKE_SHOP_WITH_DOUBLE_JUMP_AND_BURST):
            self.assertAccessDependency(
                [Location.Z_LAKE_SHOP_1, Location.Z_LAKE_SHOP_2],
                possible_items + [
                    [Item.REVELATION_OF_NEXUS, Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION],
                ],
                only_check_listed=True,
            )

    def test_z_cathedral_shop(self) -> None:
        possible_items = [
            [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_AMPLIFICATION],
            [Item.GLAIVE, Item.RUPTURE, Item.GRAPPLE],
            [Item.GLAIVE, Item.RUPTURE, Item.DOUBLE_JUMP, Item.WALL_JUMP],
            # Glaiveless.
            [
                Item.REVELATION_OF_NEXUS,
                Item.REVELATION_OF_AMPLIFICATION,
                Item.REVELATION_OF_UNBINDING,
                Item.DOUBLE_JUMP,
                Item.THE_PATH,
            ],
        ]
        self.assertAccessDependency(
            [Location.Z_CATHEDRAL_SHOP_1, Location.Z_CATHEDRAL_SHOP_2],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.FERRY_BLOOMS):
            possible_items[3].remove(Item.REVELATION_OF_NEXUS)
            self.assertAccessDependency(
                [Location.Z_CATHEDRAL_SHOP_1, Location.Z_CATHEDRAL_SHOP_2],
                possible_items,
                only_check_listed=True,
            )

    def test_z_cathedral_depths_shop(self) -> None:
        self.assertAccessDependency(
            [Location.Z_CATHEDRAL_DEPTHS_SHOP_1, Location.Z_CATHEDRAL_DEPTHS_SHOP_2],
            [
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_z_sky_shop(self) -> None:
        possible_items = [
            [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            [Item.REVELATION_OF_NEXUS, Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.WALL_JUMP],
            [Item.REVELATION_OF_NEXUS, Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_AMPLIFICATION],
        ]
        self.assertAccessDependency(
            [Location.Z_SKY_SHOP_1, Location.Z_SKY_SHOP_2],
            possible_items,
            only_check_listed=True,
        )

        with self.withTricks(LogicTrick.SKY_TO_WINDMILL_103_GLAIVE_WARP_EXPERT):
            possible_items[0].remove(Item.DOUBLE_JUMP)
            self.assertAccessDependency(
                [Location.Z_SKY_SHOP_1, Location.Z_SKY_SHOP_2],
                possible_items,
                only_check_listed=True,
            )

    def test_z_spillways_shop(self) -> None:
        self.assertAccessDependency(
            [Location.Z_SPILLWAYS_SHOP_1, Location.Z_SPILLWAYS_SHOP_2],
            [
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE, Item.DOUBLE_JUMP],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE, Item.REVELATION_OF_AMPLIFICATION],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE, Item.GRAPPLE],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING, Item.RUPTURE, Item.WALL_JUMP],
            ],
            only_check_listed=True,
        )
