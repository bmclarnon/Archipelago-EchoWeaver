from .bases import EchoWeaverTestBase


class TestShuffleShortcuts(EchoWeaverTestBase):
    options = {
        "shuffle_shortcuts": "on"
    }


class TestShuffleShortcutsWithFerryBlooms(EchoWeaverTestBase):
    options = {
        "shuffle_shortcuts": "on",
        "logic_tricks": "ferry blooms",
    }
