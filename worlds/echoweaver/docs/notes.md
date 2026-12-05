# Echo Weaver Development Notes

This file contains information for developing the Echo Weaver apworld. It may
be removed once development is further along and the information can be
converted to code comments.

## Locations

Each collectable is a location. While lore spots also provide progression
(including elevator codes), they're not treated as locations in v0.1. All
rifts have been disabled.

Key lore entries (e.g. elevator codes) are not currently randomized, though
shuffling lore is planned.

See `map.xcf` (GIMP) for a map of all locations. Locations are labelled `Txx`
where `T` is the vanilla collectable type (**R**emnant, **V**estige,
**D**ewdrop, or **C**alcified Enth) and `xx` is a hex identifier. The map also
has labels for the regions used for game logic.

See [`locations.py`](../locations.py) for the names of each location.

## Progression

1. 20 **Remnants of a Weaver**
2. 12 **Vestiges of an Orator**
3. 4 **Dewdrops of Enessa**
4. ?? **Calcified Enth**: filler item; will be fewer than 50 since abilities
   have been added.
5. The **Glaive**: Without this, the glaive cannot be recalled or found.
   Access to the Ocean is allowed without the glaive.
6. **Rupture**: Enables the explosion when recalling the glaive. Requires
   Glaive recall. Before this, there's no explosion and walls cannot be broken.
   Likely will be progressive in the future.
7. **Revelation of Folding**: Allows warping to the glaive, including sync
   points Possibly should
   also enable sync points since without folding, they'd just make the glaive
   harder to re-obtain. Possibly should be progressive.
8. **Revelation of Nexus**: Allows access to the Ocean.
9. **Revelation of Amplification**: Enables Burst and some extra life.
10. **Revelation of Twin Sight**: Gives light in dark rooms. (Logic tricks
    allow passing through some dark rooms without Twin Sight.) Also Makes the
    Glaive deal more damage and slightly changes the Glaive's throw behavior
    (less spinning in place).
11. **Revelation of Unbinding**: Enables unbinding, but to prevent it from
    being too powerful, it only enables Burst and the Enth-powered glaive if
    Amplification and Twin Sight are also unlocked.
12. **Double Jump** (aka Anti-Grav Boost): Enables a second jump in the air or
    off of walls. Also enables jumping off of trees. Unlike the vanilla game,
    the player does not start with this ability.
13. **Wall Jump** (aka Mag Suit): Enables repeateldy jumping off of walls.
    Unlike the vanilla game, the player does not start with this ability.
14. **Glide** (aka Enth Cloak): Enables slow fall after healing (hold left
    trigger). May also maintain slide-jump velocity. This ability exists but is
    disabled in the vanilla game; if it doesn't unlock interesting movement
    options, we may not want to enable it.
15. **Grapple**: Enables grappling to the glaive and floating enth. Functions
    without the Glaive.
16. **The Path**: Enables completing keypads without knowing the code. Without
    The Path, all keypad buttons are white. To prevent memorization, keypad
    solutions are randomized.
17. **Maps**: (v0.2?) Shuffling maps would enable shopsanity. To make the maps
    more useful, they coud be unlock an in-game location tracker (v0.3?). If
    players have trouble finding secret rooms, those locations could also be
    locked behind having the corresponding map (unless a logic trick is
    enabled).

## Goals

The default goal is to reach the Relic Door and break the cycle: power the
pumphouse, mend each major rift, reach the Vivary, and complete the final
gauntlet.

An alternative goal is to additionally complete each NPC sidequest, achieving
Better with Friends.
