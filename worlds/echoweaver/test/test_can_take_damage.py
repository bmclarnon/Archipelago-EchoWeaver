from .bases import EchoWeaverTestBase
from ..constants import Item
from ..rules import CanTakeDamage


class TestCanTakeDamage(EchoWeaverTestBase):
    run_default_tests = False

    def test_starting_health(self) -> None:
        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(4).resolve(self.world)(self.multiworld.state))

    def test_with_glaive(self) -> None:
        self.multiworld.state.add_item(Item.GLAIVE, self.player)

        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(4).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(5).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(6).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(7).resolve(self.world)(self.multiworld.state))

    def test_with_progressive_glaive(self) -> None:
        self.multiworld.state.add_item(Item.PROGRESSIVE_GLAIVE, self.player)

        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(4).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(5).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(6).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(7).resolve(self.world)(self.multiworld.state))

    def test_with_remnants(self) -> None:
        self.multiworld.state.add_item(Item.REMNANT, self.player, count=10)

        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(4).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(5).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(6).resolve(self.world)(self.multiworld.state))


class TestHalfDamage(EchoWeaverTestBase):
    run_default_tests = False
    options = {"damage_multiplier": "half"}

    def test_with_half_damage(self) -> None:
        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(4).resolve(self.world)(self.multiworld.state))
        self.assertTrue(CanTakeDamage(5).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(6).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(7).resolve(self.world)(self.multiworld.state))


class TestDoubleDamage(EchoWeaverTestBase):
    run_default_tests = False
    options = {"damage_multiplier": "double"}

    def test_with_half_damage(self) -> None:
        self.assertTrue(CanTakeDamage(1).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(2).resolve(self.world)(self.multiworld.state))
        self.assertFalse(CanTakeDamage(3).resolve(self.world)(self.multiworld.state))
