# Echo Weaver Development Notes

This file contains information for developing the Echo Weaver apworld. It may
be removed once development is further along and the information can be
converted to code comments.

## Locations

Each collectable is a location. While lore spots also provide progression
(including elevator codes), they're not treated as locations in v0.3. All
rifts have been disabled.

Key lore entries (e.g. elevator codes) are not currently randomized, though
shuffling lore is planned.

See `map.xcf` (GIMP) for a map of all locations. Locations are labelled `Txx`
where `T` is the vanilla collectable type (**R**emnant, **V**estige,
**D**ewdrop, or **C**alcified Enth) and `xx` is a hex identifier. The map also
has labels for the regions used for game logic. The map may be slightly out of
date; when in doubt, the code is the source of truth.

See [`locations.py`](../locations.py) for the names of each location.

## Progression

1. 20 **Remnants of a Weaver**
2. 12 **Vestiges of an Orator**
3. 4 **Dewdrops of Enessa**
4. ?? **Calcified Enth**: filler item; will be fewer than 52 since abilities
   have been added.
5. The **Glaive**: Without this, the glaive cannot be recalled or found.
   Access to the Ocean is allowed without the glaive. Having touched the
   glaive halves damage received.
6. **Revelation of Folding**: Allows warping to the glaive, including sync
   points. First progressive upgrade for the glaive.
7. **Rupture**: Enables the explosion when recalling the glaive. Before this,
   there's no explosion and walls cannot be broken. Second progressive upgrade
   for the glaive.
8. **Revelation of Nexus**: Allows access to the Ocean.
9. **Revelation of Amplification**: Enables Burst and some extra life.
10. **Revelation of Twin Sight**: Gives light in dark rooms. (Logic tricks
    allow passing through some dark rooms without Twin Sight.) Also makes the
    Glaive deal more damage and slightly changes the Glaive's throw behavior
    (less spinning in place).
11. **Revelation of Unbinding**: Enables unbinding, but to prevent it from
    being too powerful, it only enables Burst and the Enth-powered glaive if
    Amplification and Twin Sight are also unlocked.
12. **Double Jump**: Enables a second jump in the air or off of walls. Also
    enables jumping off of trees. Unlike the vanilla game, the player does not
    start with this ability.
13. **Wall Jump**: Enables repeateldy jumping off of walls.  Unlike the vanilla
    game, the player does not start with this ability.
14. **Glide**: Enables slow fall after healing (hold left trigger). May also
    maintain slide-jump velocity. This ability exists but is disabled in the
    vanilla game. Glide is currently ignored by logic rules.
15. **Grapple**: Enables grappling to the glaive and floating enth. Functions
    without the Glaive.
16. **The Path**: Enables completing keypads without knowing the code. Without
    The Path, all keypad buttons are white. To prevent memorization, keypad
    solutions are randomized.
17. **Maps**: Maps are progressive; the first map shows all rooms in a region
    and the second shows all remaining collectables. The per-region maps can
    optionally be replaced with a single map to use up fewer item slots.

## Goals

- (Default) Reach the Relic Door and break the cycle: power the pumphouse, mend
each major rift, reach the Vivary, and complete the final gauntlet.

- Reach the Relic Door, break the cycle, and additionally complete each NPC
sidequest, achieving Better with Friends.

- Find N seed collectables and return them to Ivo. It's not necessary mend
major rifts, reach the Vivary, or complete the gauntlet.
