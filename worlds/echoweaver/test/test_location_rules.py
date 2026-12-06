from .bases import EchoWeaverTestBase
from ..constants import EventItem, EventLocation, Item, Location


class LocationRulesTest(EchoWeaverTestBase):
    run_default_tests = False

    def test_drained_reservoir(self) -> None:
        self.assertAccessDependency(
            [Location.DRAINED_RESERVOIR],
            [
                # You need to get up the thing, plus rupture the wall. Any combination works
                # But you need wall jump if you don't have glaive
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # With Folding, you need to get up to the piece, which requires only burst or grapple
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_west_lake_cave(self) -> None:
        self.assertAccessDependency(
            [Location.WEST_LAKE_CAVE],
            [
                # Little puzzle, need to jump glaiveless, so no just Grapple
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_west_comms_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.WEST_COMMS_PLINTH],
            [
                # Either Fold in and jump
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Or come via the top
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_above_pumphouse(self) -> None:
        self.assertAccessDependency(
            [Location.ABOVE_PUMPHOUSE],
            [
                # Fold in, move on
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Two moves to access the area plus break
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Two moves plus burst
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
            ],
            only_check_listed=True,
        )

    def test_nova_at_lake(self) -> None:
        self.assertAccessDependency(
            [Location.NOVA_AT_LAKE],
            [
                # Glaive up to town, Banish Nova, Drop down the hole, open the dark room, throw the glaive back to
                # refuge, Go to top of cathedral, , walk down to courtyard, Banish Nova, warp back to refuge, banish
                # nova again, warp to pipe, walk off the pier.
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her.
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake, find her.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                # Glaiveless to Courtyard, Wait for nova to come, banish her, path to town, banish her, path to lake,
                # find her.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Top of Cathedral, Wait for nova to come, banish her, path to town, banish her, go to lake via Ocean,
                # find her.
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_central_lakebed(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_LAKEBED],
            [
                # Fold plus any move
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Two moves to access the area plus break
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_central_comms_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_COMMS_PLINTH],
            [
                # Methods to get Ivo seed there, then fold in
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If not folding in, you have to bring a bloom
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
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
        self.assertAccessDependency(
            [Location.EAST_LAKE_TUNNEL],
            [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Normal pathing + Rupture
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Add Glaive to glaiveless, remove double jump
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_east_comms_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_COMMS_PLINTH],
            [
                # Fold in and Break through
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Everything else is just complete it like normal
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Either Burst or Grapple can be used, just have to get here
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_flooded_arboretum(self) -> None:
        self.assertAccessDependency(
            [Location.FLOODED_ARBORETUM],
            [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Work Backwards using death warps from Central Comms
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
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
            ],
            only_check_listed=True,
        )

    def test_vestry_supply_crate(self) -> None:
        self.assertAccessDependency(
            [Location.VESTRY_SUPPLY_CRATE],
            [
                # Get to Vestry, use a movement to get to the roll
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless, plus glaive
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Work Backwards using death warps from Central Comms
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
            ],
            only_check_listed=True,
        )

    def test_wash_plateau(self) -> None:
        self.assertAccessDependency(
            [Location.WASH_PLATEAU],
            [
                # From Refuge, just do the normal path
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Or From top of cathedral
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # From top of Cathedral
                [Item.GRAPPLE, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_above_cathedral_gate(self) -> None:
        self.assertAccessDependency(
            [Location.ABOVE_CATHEDRAL_GATE],
            [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Top of Cathedral, on balcony, land on balcony, jump towards courtyard, land on a thing, parkour
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                # Top of Cathedral, just to courtyard, pull yourself up, parkour, double jump to win
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_cathedral_balcony(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_BALCONY],
            [
                # Go to top of Cathedral. On balcony, land ON the balcony
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.GRAPPLE, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_great_loom_control_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.GREAT_LOOM_CONTROL_PLINTH],
            [
                # Top of Cathedral, go down a floor, grab the key, warp up, Do the room.
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
                # Top of Cathedral, ferrying bloom. Use Bloom, Go up middle shaft
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_cathedral_gear_room(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_GEAR_ROOM],
            [
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Go to the top, do the jump puzzle
                [Item.DOUBLE_JUMP, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.GRAPPLE, Item.GLAIVE],
                # If you have Folding, you literally just throw right after the book
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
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
                # Dying in front of Verrik Spawns your corpse up, so you don't need wall jump
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS],
                # Ocean Pathing with Glaive
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # With the sync, just normal pathing to the secret
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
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
        )

    def test_cathedral_depths_dark_room(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_DARK_ROOM],
            [
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # To use grapple, you'd need break time for the first room to get past the jump from below
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If starting with the Glaive, you'll need either two abilities
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                # Or Break Time
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # And you need wall Jump if you have double jump
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_cathedral_depths_sarcophagi(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_SARCOPHAGI],
            [
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # To use grapple, you'd need break time for the first room to get past the jump from below
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If starting with the Glaive, you'll need either two abilities
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                # Or Break Time
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # And you need wall Jump if you have double jump
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_cathedral_depths_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_PLINTH],
            [
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # With folding, you can use either ability, keep moving, and throw the glaive above the warp
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # To use grapple, you'd need break time for the first room to get past the jump from below
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If starting with the Glaive, you'll need either two abilities
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                # Or Break Time
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # And you need wall Jump if you have double jump
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_prison_block_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.PRISON_BLOCK_PLINTH],
            [
                # Glaive gets you to the top of the cathedral. With Folding, you just go to the right. With Recall, you
                # take the paternost down. Solving the jumping puzzle can be done with any basic movement, double jump
                # requires wall jump to clear the jump above the key. Prison itself is solvable with any basic
                # movement.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless, Pathing to elevator, clear the gap, go down grab a bloom, go to the top, cross the long
                # line, go down, burst your way through.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_access_elevator_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.ACCESS_ELEVATOR_PLINTH],
            [
                # Using routing from the book, go the LONG way to spillways, jump the gap
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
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
                # Don't believe there is any way to get a Bloom here using less abilites
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_central_spillways_spike_room(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_SPILLWAYS_SPIKE_ROOM],
            [
                # Long way, or Fold in, plus a method to get the water lowered
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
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
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_TWIN_SIGHT],
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                # Long Way
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                # Fold In
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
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
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.GRAPPLE,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_TWIN_SIGHT, Item.GRAPPLE],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_UNBINDING,
                ],
                # Fold In, grab the bloom from the corpse in spillways
                [Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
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
                ],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.RUPTURE],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
            ],
            only_check_listed=True,
        )

    def test_back_of_spillways_access_tunnel(self) -> None:
        self.assertAccessDependency(
            [Location.BACK_OF_SPILLWAYS_ACCESS_TUNNEL],
            [
                # Glaive open the left, you have to rupture the left wall. Then just make it over a small bump with
                # your own flavour.
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.RUPTURE],
                [Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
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
        self.assertAccessDependency(
            [Location.END_OF_TUTORIAL_SECRET],
            [
                # Double and Burst let you do tutorial area,
                [Item.DOUBLE_JUMP],
                [Item.REVELATION_OF_AMPLIFICATION],
                # Glaive Grapple lets you do the tutorial
                [Item.GRAPPLE, Item.GLAIVE],
                # Wall Jump lets you get to the room with the switch, Ocean lets you corpse warp and get height
                [Item.WALL_JUMP, Item.REVELATION_OF_NEXUS],
                # Folding lets you go to Refuge, fall down, use the platform, roll in, hurl your glaive into the
                # platform, roll back to the prior room, fall down, then warp with height.
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_prototype_node_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.PROTOTYPE_NODE_PLINTH],
            [
                # Recall needed if using the normal path. Double Jump+Wall Jump or Burst needed to make it up in the
                # maze.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                # Go to initial sync, drop glaive to second sync, warp right, open, throw right, warp right, roll left,
                # throw left, warp to glaive, drop glaive, roll right, warp to glaive, do the plinth as normal.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_lower_chapel_skybridge(self) -> None:
        self.assertAccessDependency(
            [Location.LOWER_CHAPEL_SKYBRIDGE],
            [
                # Make it past the Door, then go down, either rupture or break burst
                [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_old_quarry_road_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.OLD_QUARRY_ROAD_PLINTH],
            [
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
                # Ocean up, use the sync point
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_near_old_quarry_road_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.NEAR_OLD_QUARRY_ROAD_PLINTH],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_windmill_101_climb(self) -> None:
        self.assertAccessDependency(
            [Location.WINDMILL_101_CLIMB],
            [
                # Ocean up, grab the bloom, Go up a bit, throw the glaive to the left, grab the bloom, warp to the
                # glaive, break midair.
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Ocean up, Sync, churn, grab a bloom, warp to sync, Go up a bit, throw the glaive to the left, grab
                # the bloom, warp to the glaive, break midair.
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Ocean up, you can jump the trees, till the grapple, Chain grapple, glaive grapple to the left
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # Ocean up, grabbing a bloom on the way. Jump the trees till you can grapple. Grapple onto the
                # jellyfish, break, walk.
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                # Ferry Bloom from top of cathedral, bloom into lower quarry. Parkour up to the corpse, bloom to the
                # main area, you have enough time to burst up a bit and make it to the Enth.
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
                [
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_early_initiation_site_climb(self) -> None:
        self.assertAccessDependency(
            [Location.EARLY_INITIATION_SITE_CLIMB],
            [
                # Warp up, Jump your way over, double jump and burst up, throw right, lodge it in the jellyfish.
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Warp up, jump over doing a long jump to make the grapple
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_drifting_quarry_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.DRIFTING_QUARRY_PLINTH],
            [
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_initiation_site_plinth(self) -> None:
        self.assertAccessDependency(
            [Location.INITIATION_SITE_PLINTH],
            [
                # Glaiveless
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
                [
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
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
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_reservoir_entrance(self) -> None:
        self.assertAccessDependency(
            [Location.RESERVOIR_ENTRANCE],
            [
                # You need to get up the thing, plus rupture the wall. Any combination works
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                # But you need wall jump if you don't have glaive
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Ladder up the wall, ladder up towards the right bug, facetank and just jump over his next charge,
                # then either grapple or burst up, or fold up and cancel with double jump.
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_east_lake_drainable_cave(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_LAKE_DRAINABLE_CAVE],
            [
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # Letting you ferry a Bloom
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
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
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                # Or you can just get down there with Rupture from above
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
            ],
            only_check_listed=True,
        )

    def test_east_comms_alcove(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_COMMS_ALCOVE],
            [
                # Folding Plus Rupture
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                # Glaiveless, plus glaive
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
            ],
            only_check_listed=True,
        )

    def test_vestry_secret(self) -> None:
        self.assertAccessDependency(
            [Location.VESTRY_SECRET],
            [
                # From Spawn, just go up to it
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Work Backwards using death warps from Central Comms
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE],
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
            ],
            only_check_listed=True,
        )

    def test_rupture_tutorial(self) -> None:
        self.assertAccessDependency(
            [Location.RUPTURE_TUTORIAL],
            [
                # Doing the Rupture tutorial
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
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
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.GRAPPLE, Item.GLAIVE],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_central_cathedral_secret(self) -> None:
        self.assertAccessDependency(
            [Location.CENTRAL_CATHEDRAL_SECRET],
            [
                # Here's a fun one. Warp to the top of the cathedral. Go down, drop the boxes, go towards Z's room,
                # book warp and return.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE],
                # That will force the map to reset, but the Cathedral box despawns the top box, so you now have access.
                # Just jump back, rupture it open, Profit
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                # If flinging is considered “glitch”, the path is open the door to the right, go back to the paternost,
                # do the jump puzzle up there, book and back.
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Can be done via the prison trap. If you come while he is in the prison, you can pre-set the glaive,
                # and not require recall.
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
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
        )

    def test_upper_right_prison_cell(self) -> None:
        self.assertAccessDependency(
            [Location.UPPER_RIGHT_PRISON_CELL],
            [
                # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and
                # burst right. You can then burst under that big gear, and then fall down, and burst into the cell
                # itself.
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You
                # can burst, and jump to get up to the top.
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                # Just bring a bloom to the room.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_spillways_remnant_room(self) -> None:
        self.assertAccessDependency(
            [Location.SPILLWAYS_REMNANT_ROOM],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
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
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
                ],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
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
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE],
                # Be immune to damage, walk over the spikes, the jump in
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_advanced_research(self) -> None:
        self.assertAccessDependency(
            [Location.ADVANCED_RESEARCH],
            [
                # Go up elevator, drop down, get on the other side of the box
                [Item.DOUBLE_JUMP],
                [Item.WALL_JUMP],
                [Item.REVELATION_OF_AMPLIFICATION],
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE],
                [Item.REVELATION_OF_NEXUS],
            ],
            only_check_listed=True,
        )

    def test_prototype_node_crates(self) -> None:
        self.assertAccessDependency(
            [Location.PROTOTYPE_NODE_CRATES],
            [
                # Make it to the secret area, beat the secret area
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_initiation_site_climb_thorny_secret(self) -> None:
        self.assertAccessDependency(
            [Location.INITIATION_SITE_CLIMB_THORNY_SECRET],
            [
                [Item.GRAPPLE, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_UNBINDING],
                [Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_windmill_103_underground_secret(self) -> None:
        self.assertAccessDependency(
            [Location.WINDMILL_103_UNDERGROUND_SECRET],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_below_initiation_site(self) -> None:
        self.assertAccessDependency(
            [Location.BELOW_INITIATION_SITE],
            [
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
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
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
            ],
            only_check_listed=True,
        )

    def test_east_lake_floodable_cave(self) -> None:
        self.assertAccessDependency(
            [Location.EAST_LAKE_FLOODABLE_CAVE],
            [
                # Ocean and breaking in
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.REVELATION_OF_UNBINDING],
                # Ocean and getting in
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # Folding and getting in
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
                # And just normal ways in
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Just rush to the basement
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_way_above_cathedral_entrance(self) -> None:
        self.assertAccessDependency(
            [Location.WAY_ABOVE_CATHEDRAL_ENTRANCE],
            [
                # Cathedral top, go over the top, Throw below the vestige, hit the brambles. Fold, throw higher than
                # last time.
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Cathedral top, go over top with broken time
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Glaiveless
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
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
                [Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Do the Chapel Escape, go to the courtyard, DIE. Go to your corpse with the glaive, go to the top
                # floor, go back to the corpse, jump to the bottom, proceed as normal.
                [
                    Item.DOUBLE_JUMP,
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_cathedral_depths_locked_room(self) -> None:
        self.assertAccessDependency(
            [Location.CATHEDRAL_DEPTHS_LOCKED_ROOM],
            [
                # With folding, you can use either ability, keep moving. In second room, throw across, and fold to it.
                # If burst, just burst out and proceed.
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If Double jumping, use either grapple or wall jump, get to the top, break the thing to the left, hurl
                # right, fold and proceed.
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Alt to use grapple, you'd need break time for the first room to get past the jump from below
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # If starting with the Glaive, you'll need either two abilities
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE],
                # Or Break Time
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # And you need wall Jump if you have double jump
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_lower_right_prison_cell(self) -> None:
        self.assertAccessDependency(
            [Location.LOWER_RIGHT_PRISON_CELL],
            [
                # ((potential difficult pathing)) Go to the prison. Throw into the cell and fold. Throw up, fold and
                # burst right. You can then burst under that big gear, and then fall down, and burst into the cell
                # itself.
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # ((Potential difficult pathing)) Go to the prison. Go before the cell, you can burst through that. You
                # can burst, and jump to get up to the top.
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE],
                # Just bring a bloom to the room.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.REVELATION_OF_UNBINDING, Item.GLAIVE],
                # Glaiveless pathing
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_outside_red_room(self) -> None:
        self.assertAccessDependency(
            [Location.OUTSIDE_RED_ROOM],
            [
                # Get in the expected way
                [Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING, Item.REVELATION_OF_TWIN_SIGHT],
                # Get in through the floor
                [
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                    Item.REVELATION_OF_FOLDING,
                ],
                # Ferry the bloom from spawn
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                    Item.RUPTURE,
                ],
            ],
            only_check_listed=True,
        )

    def test_lower_spillways_secret(self) -> None:
        self.assertAccessDependency(
            [Location.LOWER_SPILLWAYS_SECRET],
            [
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_locker_6(self) -> None:
        self.assertAccessDependency(
            [Location.LOCKER_6],
            [
                [Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # As you need to get up twice, you'd need ocean to get a second bloom
                [
                    Item.REVELATION_OF_TWIN_SIGHT,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.GLAIVE,
                ],
            ],
            only_check_listed=True,
        )

    def test_assembly_pit_right(self) -> None:
        self.assertAccessDependency(
            [Location.ASSEMBLY_PIT_RIGHT],
            [
                [Item.GLAIVE, Item.RUPTURE],
            ],
            only_check_listed=True,
        )

    def test_windmill_103_thorny_secret(self) -> None:
        self.assertAccessDependency(
            [Location.WINDMILL_103_THORNY_SECRET],
            [
                [Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_initiation_site_climb_midpoint(self) -> None:
        self.assertAccessDependency(
            [Location.INITIATION_SITE_CLIMB_MIDPOINT],
            [
                [Item.DOUBLE_JUMP, Item.WALL_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                [
                    Item.WALL_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GRAPPLE,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE],
            ],
            only_check_listed=True,
        )

    def test_town_hermit(self) -> None:
        self.assertAccessDependency(
            [Location.TOWN_HERMIT],
            [
                # Pure skill
                [Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Setup the Death Warp for next round
                [Item.REVELATION_OF_NEXUS, Item.GLAIVE, Item.REVELATION_OF_FOLDING],
                # Setup the Death Warp for next round, starting at cathedral top
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # Setup the Death Warp for next round, starting at cathedral top
                [Item.WALL_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # Setup the Death Warp for next round
                [Item.GRAPPLE, Item.REVELATION_OF_NEXUS, Item.GLAIVE],
                # Glaiveless ocean setup
                [
                    Item.DOUBLE_JUMP,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                ],
            ],
            only_check_listed=True,
        )

    def test_vos(self) -> None:
        self.assertAccessDependency(
            [Location.VOS],
            [
                # Starting from Upper Cathedral. Just do all the tasks, go to pump, do that, then come back.
                [Item.DOUBLE_JUMP, Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                [Item.DOUBLE_JUMP, Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE],
                # Do Pump, return, do Vos's tasks
                [Item.DOUBLE_JUMP, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.REVELATION_OF_AMPLIFICATION, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
                [Item.GRAPPLE, Item.GLAIVE, Item.RUPTURE, Item.REVELATION_OF_FOLDING],
            ],
            only_check_listed=True,
        )

    def test_nova_at_z(self) -> None:
        self.assertAccessDependency(
            [Location.NOVA_AT_Z],
            [
                # Minimum requirements, just remember to do the quiz first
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
                # Via the standard climb.
                [
                    Item.GRAPPLE,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                    Item.REVELATION_OF_UNBINDING,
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
                    Item.GRAPPLE,
                    Item.REVELATION_OF_NEXUS,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_TWIN_SIGHT,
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
                [Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.GRAPPLE],
                [Item.REVELATION_OF_TWIN_SIGHT, Item.GLAIVE, Item.REVELATION_OF_UNBINDING],
            ],
            only_check_listed=True,
        )

    def test_relic_door(self) -> None:
        self.assertAccessDependency(
            [EventLocation.RELIC_DOOR],
            [
                [
                    EventItem.PUMPHOUSE_FIXED,
                    EventItem.ANCHOR_NODE_JURAT_BRIDGED,
                    EventItem.ANCHOR_NODE_MERCY_BRIDGED,
                    EventItem.ANCHOR_NODE_VERA_BRIDGED,
                    Item.GRAPPLE,
                    Item.REVELATION_OF_UNBINDING,
                    Item.REVELATION_OF_AMPLIFICATION,
                    Item.GLAIVE,
                    Item.REVELATION_OF_FOLDING,
                ],
            ],
            only_check_listed=True,
        )
