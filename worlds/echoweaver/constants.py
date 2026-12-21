"""Constants used by multiple files."""

import enum
from collections.abc import Callable


class Location(enum.StrEnum):
    # Calcified Enth locations
    DRAINED_RESERVOIR = "Drained Reservoir"
    WEST_LAKE_CAVE = "West Lake Cave"
    WEST_COMMS_PLINTH = "West Comms Plinth"
    ABOVE_PUMPHOUSE = "Above Pumphouse"
    NOVA_AT_LAKE = "Nova at Lake"
    CENTRAL_LAKEBED = "Central Lakebed"
    CENTRAL_COMMS_PLINTH = "Central Comms Plinth"
    EAST_SHORE_SECRET = "East Shore Secret"
    EAST_LAKE_TUNNEL = "East Lake Tunnel"
    EAST_COMMS_PLINTH = "East Comms Plinth"
    BELOW_EAST_COMMS = "Below East Comms"
    FLOODED_ARBORETUM = "Flooded Arboretum"
    VESTRY_SUPPLY_CRATE = "Vestry Supply Crate"
    WASH_PLATEAU = "Wash Plateau"
    WASH_PLINTH = "Wash Plinth"
    ABOVE_CATHEDRAL_GATE = "Above Cathedral Gate"
    CATHEDRAL_BALCONY = "Cathedral Balcony"
    GREAT_LOOM_CONTROL_PLINTH = "Great Loom Control Plinth"
    CATHEDRAL_GEAR_ROOM = "Cathedral Gear Room"
    LOWER_CHAPEL_SECRET = "Lower Chapel Secret"
    FORGOTTEN_ANNEX_PLINTH = "Forgotten Annex Plinth"
    FORGOTTEN_ANNEX_SECRET = "Forgotten Annex Secret"
    CATHEDRAL_DEPTHS_DARK_ROOM = "Cathedral Depths Dark Room"
    CATHEDRAL_DEPTHS_SARCOPHAGI = "Cathedral Depths Sarcophagi"
    CATHEDRAL_DEPTHS_PLINTH = "Cathedral Depths Plinth"
    PRISON_BLOCK_PLINTH = "Prison Block Plinth"
    ACCESS_ELEVATOR_PLINTH = "Access Elevator Plinth"
    SPILLWAYS_PLINTH = "Spillways Plinth"
    SPILLWAYS_UNLIT_TORCH_ROOM = "Spillways Unlit Torch Room"
    ACCESS_ELEVATOR_SHAFT = "Access Elevator Shaft"
    CENTRAL_SPILLWAYS_SPIKE_ROOM = "Central Spillways Spike Room"
    ANCHOR_NODE_VERA_LEDGE = "Anchor Node Vera Ledge"
    SPILLWAYS_LAKEBED_LEFT = "Spillways Lakebed Left"
    SPILLWAYS_LAKEBED_CENTER = "Spillways Lakebed Center"
    SPILLWAYS_LAKEBED_RIGHT = "Spillways Lakebed Right"
    BACK_OF_SPILLWAYS_ACCESS_TUNNEL = "Back of Spillways Access Tunnel"
    FRONT_OF_SPILLWAYS_ACCESS_TUNNEL = "Front of Spillways Access Tunnel"
    END_OF_TUTORIAL_SECRET = "End of Tutorial Secret"
    ASSEMBLY_PLINTH = "Assembly Plinth"
    ASSEMBLY_PIT_LEFT = "Assembly Pit Left"
    ASSEMBLY_GATE_CONTROL_PLINTH = "Assembly Gate Control Plinth"
    PROTOTYPE_NODE_PLINTH = "Prototype Node Plinth"
    LOWER_CHAPEL_SKYBRIDGE = "Lower Chapel Skybridge"
    OLD_QUARRY_ROAD_PLINTH = "Old Quarry Road Plinth"
    NEAR_OLD_QUARRY_ROAD_PLINTH = "Near Old Quarry Road Plinth"
    WINDMILL_101_CLIMB = "Windmill 101 Climb"
    EARLY_INITIATION_SITE_CLIMB = "Early Initiation Site Climb"
    DRIFTING_QUARRY_PLINTH = "Drifting Quarry Plinth"
    BELOW_DRIFTING_QUARRY_PLINTH = "Below Drifting Quarry Plinth"
    INITIATION_SITE_PLINTH = "Initiation Site Plinth"
    PROTOTYPE_NODE = "Prototype Node"
    TOMB_OF_THE_TRAITOR = "Tomb of the Traitor"

    # Remnant of a Weaver locations
    RESERVOIR_ENTRANCE = "Reservoir Entrance"
    EAST_LAKE_DRAINABLE_CAVE = "East Lake Drainable Cave"
    EAST_COMMS_ALCOVE = "East Comms Alcove"
    VESTRY_SECRET = "Vestry Secret"
    RUPTURE_TUTORIAL = "Rupture Tutorial"
    WASH_CAVE = "Wash Cave"
    ABOVE_CATHEDRAL_ENTRANCE = "Above Cathedral Entrance"
    MID_TUTORIAL_SECRET = "Mid-Tutorial Secret"
    NEAR_ANCHOR_NODE_MERCY = "Near Anchor Node Mercy"
    UPPER_RIGHT_PRISON_CELL = "Upper-Right Prison Cell"
    SPILLWAYS_REMNANT_ROOM = "Spillways Remnant Room"
    SPILLWAYS_CLOSET = "Spillways Closet"
    MONITORING_AND_OBSERVATION = "Monitoring & Observation"
    ADVANCED_RESEARCH_SECRET = "Advanced Research Secret"
    PROTOTYPE_NODE_CRATES = "Prototype Node Crates"
    CENTRAL_CATHEDRAL_SECRET = "Central Cathedral Secret"
    OLD_QUARRY_ROAD_BASECAMP = "Old Quarry Road Basecamp"
    INITIATION_SITE_CLIMB_THORNY_SECRET = "Initiation Site Climb Thorny Secret"
    WINDMILL_103_UNDERGROUND_SECRET = "Windmill 103 Underground Secret"
    BELOW_INITIATION_SITE = "Below Initiation Site"

    # Vestige of an Orator locations
    BELOW_WEST_COMMS = "Below West Comms"
    EAST_LAKE_FLOODABLE_CAVE = "East Lake Floodable Cave"
    WAY_ABOVE_CATHEDRAL_ENTRANCE = "Way Above Cathedral Entrance"
    CATHEDRAL_DEPTHS_GRAVE = "Cathedral Depths Grave"
    CATHEDRAL_DEPTHS_LOCKED_ROOM = "Cathedral Depths Locked Room"
    LOWER_RIGHT_PRISON_CELL = "Lower-Right Prison Cell"
    OUTSIDE_RED_ROOM = "Outside Red Room"
    LOWER_SPILLWAYS_SECRET = "Lower Spillways Secret"
    LOCKER_6 = "Locker 6"
    ASSEMBLY_PIT_RIGHT = "Assembly Pit Right"
    WINDMILL_103_THORNY_SECRET = "Windmill 103 Thorny Secret"
    INITIATION_SITE_CLIMB_MIDPOINT = "Initiation Site Climb Midpoint"

    # Dewdrop of Enessa locations
    TOWN_HERMIT = "Town Hermit"
    VOS = "Vos"
    NOVA_AT_Z = "Nova at Z"
    TETSA = "Tetsa"

    # Z's shop
    Z_ASSEMBLY_SHOP_1 = "Z's Assembly Shop Item 1"
    Z_ASSEMBLY_SHOP_2 = "Z's Assembly Shop Item 2"
    Z_SURFACE_SHOP_1 = "Z's Wash Shop Item 1"
    Z_SURFACE_SHOP_2 = "Z's Wash Shop Item 2"
    Z_LAKE_SHOP_1 = "Z's Lake Elymere Shop Item 1"
    Z_LAKE_SHOP_2 = "Z's Lake Elymere Shop Item 2"
    Z_CATHEDRAL_SHOP_1 = "Z's Cathedral Shop Item 1"
    Z_CATHEDRAL_SHOP_2 = "Z's Cathedral Shop Item 2"
    Z_CATHEDRAL_DEPTHS_SHOP_1 = "Z's Cathedral Depths Shop Item 1"
    Z_CATHEDRAL_DEPTHS_SHOP_2 = "Z's Cathedral Depths Shop Item 2"
    Z_SKY_SHOP_1 = "Z's Drifting Quarry Shop Item 1"
    Z_SKY_SHOP_2 = "Z's Drifting Quarry Shop Item 2"
    Z_SPILLWAYS_SHOP_1 = "Z's Spillways Shop Item 1"
    Z_SPILLWAYS_SHOP_2 = "Z's Spillways Shop Item 2"

    # Randomizer-specific locations
    START_ROOM = "Start Room"
    SLIDE_TUTORIAL = "Slide Tutorial"
    ADVANCED_RESEARCH_LOOP = "Advanced Research Loop"


class Item(enum.StrEnum):
    # Glaive abilities
    GLAIVE = "Glaive"
    RUPTURE = "Rupture"
    PROGRESSIVE_GLAIVE = "Progressive Glaive"

    # Revelations
    REVELATION_OF_FOLDING = "Revelation of Folding"
    REVELATION_OF_NEXUS = "Revelation of Nexus"
    REVELATION_OF_AMPLIFICATION = "Revelation of Amplification"
    REVELATION_OF_TWIN_SIGHT = "Revelation of Twin Sight"
    REVELATION_OF_UNBINDING = "Revelation of Unbinding"

    # Minor abilities
    DOUBLE_JUMP = "Double Jump"
    WALL_JUMP = "Wall Jump"
    GRAPPLE = "Grapple"
    GLIDE = "Glide"
    THE_PATH = "The Path"

    # Collectables
    REMNANT = "Remnant of a Weaver"
    VESTIGE = "Vestige of an Orator"
    DEWDROP = "Dewdrop of Enessa"
    CALCIFIED_ENTH = "Calcified Enth"

    # Maps
    ASSEMBLY_MAP = "Assembly Map"
    SURFACE_MAP = "Wash Map"
    LAKE_MAP = "Lake Elymere Map"
    CATHEDRAL_MAP = "Cathedral Map"
    CATHEDRAL_DEPTHS_MAP = "Cathedral Depths Map"
    SKY_MAP = "Drifting Quarry Map"
    SPILLWAYS_MAP = "Spillways Map"
    MERGED_MAP = "Map of Provenance"

    # Randomizer-specific items
    SEED = "Seed"


class EventLocation(enum.StrEnum):
    ANCHOR_NODE_JURAT = "Anchor Node Jurat"
    ANCHOR_NODE_MERCY = "Anchor Node Mercy"
    ANCHOR_NODE_VERA = "Anchor Node Vera"
    IVO = "Ivo"
    MONITORING_AND_OBSERVATION_CONSOLE = "Monitoring & Observation Console"
    PUMPHOUSE = "Pumphouse"
    PUMPHOUSE_YELLOW_LORE = "Pumphouse Yellow Pipe Lore"
    PUMPHOUSE_RED_LORE = "Pumphouse Red Pipe Lore"
    PUMPHOUSE_GREEN_LORE = "Pumphouse Green Pipe Lore"
    PUMPHOUSE_BLUE_LORE = "Pumphouse Blue Pipe Lore"
    RELIC_DOOR = "Relic Door"
    WEST_COMMS_RECORDING = "West Comms Recording"


class EventItem(enum.StrEnum):
    ANCHOR_NODE_JURAT_BRIDGED = "Anchor Node Jurat Bridged"
    ANCHOR_NODE_MERCY_BRIDGED = "Anchor Node Mercy Bridged"
    ANCHOR_NODE_VERA_BRIDGED = "Anchor Node Vera Bridged"
    ASSEMBLY_ELEVATOR_CODE = "Assembly Elevator Code"
    PUMPHOUSE_PIPE1_CODE = "Pumphouse Pipe 1 Code"
    PUMPHOUSE_PIPE2_CODE = "Pumphouse Pipe 2 Code"
    PUMPHOUSE_PIPE3_CODE = "Pumphouse Pipe 3 Code"
    PUMPHOUSE_PIPE4_CODE = "Pumphouse Pipe 4 Code"
    PUMPHOUSE_FIXED = "Pumphouse Fixed"
    SPILLWAYS_ELEVATOR_CODE = "Spillways Elevator Code"
    VICTORY = "Victory"


class Region(enum.StrEnum):
    ACCESS_ELEVATOR = enum.auto()
    ACCESS_ELEVATOR_SHAFT_BOTTOM = enum.auto()
    ACCESS_ELEVATOR_TOP = enum.auto()
    ADVANCED_RESEARCH = enum.auto()
    ASSEMBLY = enum.auto()
    ASSEMBLY_BOOK = enum.auto()
    ASSEMBLY_GATE = enum.auto()
    CATHEDRAL_BACK = enum.auto()
    CATHEDRAL_COURTYARD = enum.auto()
    CATHEDRAL_DEPTHS_ANCHOR_NODE = enum.auto()
    CATHEDRAL_DEPTHS_CORPSE = enum.auto()
    CATHEDRAL_DEPTHS_GRAVE = enum.auto()
    CATHEDRAL_DEPTHS_LOOP = enum.auto()
    CATHEDRAL_DEPTHS_LOOP_EXIT = enum.auto()
    CATHEDRAL_ENTRANCE_1 = enum.auto()
    CATHEDRAL_ENTRANCE_2 = enum.auto()
    CATHEDRAL_ENTRANCE_3 = enum.auto()
    CATHEDRAL_MAIN = enum.auto()
    CATHEDRAL_MAIN_SECRET = enum.auto()
    CATHEDRAL_UPPER = enum.auto()
    CATHEDRAL_UPPER_BACK = enum.auto()
    FORGOTTEN_ANNEX = enum.auto()
    FORGOTTEN_ANNEX_BOOK = enum.auto()
    INITIATION_SITE = enum.auto()
    LAKE_CENTRAL = enum.auto()
    LAKE_EAST = enum.auto()
    LAKE_EAST_TUNNEL = enum.auto()
    LAKE_WEST = enum.auto()
    LOWER_CHAPEL = enum.auto()
    OCEAN = enum.auto()
    OLD_QUARRY_ROAD_LOWER = enum.auto()
    OLD_QUARRY_ROAD_UPPER = enum.auto()
    PATERNOST = enum.auto()
    PATERNOST_BOTTOM = enum.auto()
    PRISON_BLOCK = enum.auto()
    PRISON_CELL_1 = enum.auto()
    PRISON_CELL_3 = enum.auto()
    PRISON_CELL_4 = enum.auto()
    PROTOTYPE_NODE_LOWER = enum.auto()
    PROTOTYPE_NODE_UPPER = enum.auto()
    REFUGE = enum.auto()
    RESERVOIR = enum.auto()
    SKY = enum.auto()
    SKY_CORPSE = enum.auto()
    SPILLWAYS_1 = enum.auto()
    SPILLWAYS_2 = enum.auto()
    SPILLWAYS_3 = enum.auto()
    SPILLWAYS_4 = enum.auto()
    SPILLWAYS_ACCESS_1 = enum.auto()
    SPILLWAYS_ACCESS_2 = enum.auto()
    SPILLWAYS_ACCESS_3 = enum.auto()
    SPILLWAYS_ANCHOR_NODE = enum.auto()
    SPILLWAYS_CORPSE = enum.auto()
    SPILLWAYS_Z = enum.auto()
    VESTRY = enum.auto()
    WASH_EAST = enum.auto()
    WASH_PLATEAU = enum.auto()
    WASH_WEST = enum.auto()
    WINDMILL_101 = enum.auto()
    WINDMILL_102 = enum.auto()
    WINDMILL_103 = enum.auto()
    VIVARY = enum.auto()

    def oceanless(self) -> str:
        """Returns the "oceanless" name for this region.

        To handle the fact that plinths require locations to be reached without using the Ocean, the world contains two
        copies of each region: a normal one and one that's only reachable without using the ocean. It's always possible
        to move from the oceanless region to the normal region, but the opposite is only possible at sync points. All
        Ocean-based entrances are only defined between the normal regions.

        Oceanless regions can generally be ignored except when dealing with rules for plinths.
        """
        return f"{self} w/o ocean"

    def bloom(self) -> str:
        """Returns the "bloom" name for this region.

        Bloom regions track where blooms can be carried. Instead of representing all regions, which would significantly
        increase region count, bloom regions only capture starts and ends of shortcuts and other key locations
        (Paternost, Refuge, etc.).
        """
        return f"{self} w/ bloom"


class Shortcut(enum.StrEnum):
    # Two-way shortcuts.
    START_ROOM_PIPE = "Start Room Pipe",
    LAKE_PIPE = "Lake Elymere Pipe",
    WEST_OF_START_PIPE = "West of Start Pipe",
    ACCESS_ELEVATOR_PIPE = "Access Elevator Pipe",
    FAR_WEST_OF_START_PIPE = "Far West of Start Pipe",
    SPILLWAYS_PIPE = "Spillways Pipe",

    # One-way shortcuts.
    START_ROOM_BOOK = "Start Room Book"
    LOCKER_5_BOOK = "Locker 5 Book"
    CATHEDRAL_BACK_BOOK = "Back of Cathedral Book"
    UPPER_RIGHT_PRISON_CELL_BOOK = "Upper-Right Prison Cell Book"
    WINDMILL_101_BOOK = "Windmill 101 Book"
    WINDMILL_102_BOOK = "Windmill 102 Book"
    WINDMILL_103_BOOK = "Windmill 103 Book"
    INITIATION_SITE_BOOK = "Initiation Site Book"
    FORGOTTEN_ANNEX_BOOK = "Forgotten Annex Book"

    def oceanless(self) -> str:
        """Returns the "oceanless" name for this shortcut."""
        return f"{self} w/o ocean"

    def bloom(self) -> str:
        """Returns the "bloom" name for this shortcut."""
        return f"{self} w/ bloom"


class WarpDestination(enum.StrEnum):
    START_ROOM = "Start Room Warp Destination"
    CATHEDRAL_UPPER = "Upper Cathedral Warp Destination"
    CATHEDRAL_BACK = "Back of Cathedral Warp Destination"
    PRISON_CELL3 = "Lower-Right Prison Cell Warp Destination"
    SKY_LAB = "Tetsa's Lab Warp Destination"
    FORGOTTEN_ANNEX = "Forgotten Annex Warp Destination"

    def oceanless(self) -> str:
        """Returns the "oceanless" name for this warp destination."""
        return f"{self} w/o ocean"

    def bloom(self) -> str:
        """Returns the "bloom" name for this warp destination."""
        return f"{self} w/ bloom"


def GetEntranceName(src: Region, dst: Region, variant: Callable[[Region], str] = lambda r: r) -> str:
    """Returns the name of an entrance between two regions."""
    return f"{variant(src)} -> {variant(dst)}"
