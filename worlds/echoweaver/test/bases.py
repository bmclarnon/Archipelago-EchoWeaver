from test.bases import WorldTestBase

from ..world import EchoWeaverWorld


class EchoWeaverTestBase(WorldTestBase):
    game = "Echo Weaver"
    world: EchoWeaverWorld
