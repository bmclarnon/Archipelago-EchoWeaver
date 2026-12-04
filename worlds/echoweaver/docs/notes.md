# Echo Weaver Development Notes

This file contains information for developing the Echo Weaver apworld. It may
be removed once development is further along and the information can be
converted to code comments.

## Locations

Each collectable is a location. While rifts and lore spots also provide
progression (including elevator codes), they're not treated as locations in
v0.1. The major rifts have a lot of dialog for a small amount of progression,
so if we want to keep them as locations, we should consider spawning
collectables or lore terminals at those locations instead for faster pacing.

Key lore (e.g. the elevator code) are not currently randomized, though it'd be
nice to include them eventually (see notes on The Path).

See `map.xcf` (GIMP) for a map of all locations. Locations are labelled `Txx`
where `T` is the vanilla collectable type (**R**emnant, **V**estige,
**D**ewdrop, or **C**alcified Enth) and `xx` is a hex identifier. The map also
has an (early) attempt at dividing the world into regions and assigning names.

See [`locations.py`](../locations.py) for the names of each location (in
progress).

## Progression

1. 20 **Remnants of a Weaver**
2. 12 **Vestiges of an Orator**
3. 4 **Dewdrops of Enessa**
4. ?? **Calcified Enth**: filler item; will be fewer than 50 since abilities
   have been added.
5. The **Glaive**: Without this, the glaive cannot be recalled or found.
   Syncing is not possible. Access to the Ocean is allowed -- like when Ivo is
   holding the glaive.
6. **Glaive recall**: Grants the ability to recall the glaive. This probably
   should be lumped into "The Glaive" since it's unclear where the Glaive would
   start each cycle (in the last sync point? in the player's hand?) and it
   could be *very* annoying when the glaive is dropped. If it's kept as a
   separate ability, the player shouldn't be able to hurl the glaive until
   recall is unlocked, and the glaive shouldn't spin in place as much so it's
   dropped less when grappling. Possibly should be progressive.
7. **Rupture**: Enables the explosion when recalling the glaive. Requires
   Glaive recall. Before this, there's no explosion and walls cannot be broken.
   Possibly should be progressive.
8. **Revelation of Folding**: Allows warping to the glaive. Possibly should
   also enable sync points since without folding, they'd just make the glaive
   harder to re-obtain. Possibly should be progressive.
9. **Revelation of Nexus**: Allows access to the Ocean.
10. **Revelation of Amplification**: Enables Burst and some extra life.
11. **Revelation of Twin Sight**: Gives light in dark rooms. (Logic tricks
    could allow passing through dark rooms without Twin Sight.) Makes the
    Glaive deal more damage. Also changes the Glaive's throw behavior (less
    spinning in place), though we may want to disable spinning in place until
    the Revelation of Twin Sight is obtained to make grappling more consistent.
12. **Revelation of Unbinding**: Enables unbinding, but to prevent it from
    being too powerful, it should only enable Burst and the Enth-powered glaive
    if Amplification and Twin Sight are also unlocked.
13. **Double Jump** (aka Anti-Grav Boost): Enables a second jump in the air or
    off of walls. Also enables jumping off of trees. Unlike the vanilla game,
    the player does not start with this ability.
14. **Wall Jump** (aka Mag Suit): Enables repeateldy jumping off of walls.
    Unlike the vanilla game, the player does not start with this ability.
15. **Glide** (aka Enth Cloak?): Enables slow fall after healing (hold left
    trigger). May also maintain slide-jump velocity. This ability exists but is
    disabled in the vanilla game; if it doesn't unlock interesting movement
    options, we may not want to enable it.
16. **Grapple**: Enables grappling to the glaive and floating enth. Functions
    without the Glaive.
17. **The Path**: (Not implemented yet) Enables completing keypads without
    knowing the code. To make this work despite player knowledge, we'd need to
    (a) hide the keypad buttons when The Path has not been obtained and (b)
    randomize the codes to prevent memorization. Elevator codes could only
    randomize two columns so that the right side (or maybe the left side?)
    still map to floor selection. Since the implementation has little overlap
    with other abilities, this is unlikely to be implemented right away.
18. **Maps**: (v0.2?) Shuffling maps would enable shopsanity. To make the maps
    more useful, they coud be unlock an in-game location tracker (v0.3?). If
    players have trouble finding secret rooms, those locations could also be
    locked behind having the corresponding map (unless a logic trick is
    enabled).

## Goals

The default goal is to reach the Relic Door and break the cycle: power the
pumphouse, mend each major rift, reach the Vivary, and complete the final
gauntlet.

An alternative goal will be to additionally complete each sidequest, achieving
Better with Friends.
