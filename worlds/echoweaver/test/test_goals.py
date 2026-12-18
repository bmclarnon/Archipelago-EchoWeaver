from .bases import EchoWeaverTestBase


class TestBreakTheCycle(EchoWeaverTestBase):
    options = {
        "goal": "break_the_cycle"
    }


class TestBetterWithFriends(EchoWeaverTestBase):
    options = {
        "goal": "better_with_friends"
    }


class TestSeedHunt(EchoWeaverTestBase):
    options = {
        "goal": "seed_hunt"
    }
