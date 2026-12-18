# SPDX-License-Identifier: MIT
# Copyright (c) 2026 The Archipelago-EchoWeaver Authors

import collections
from collections.abc import Callable, Sequence
import functools
import itertools
import math
import random
from typing import overload

_EXIT = -1
_WALL = -2

_DEFAULT_KEYPAD = {
    1: [_EXIT, 2, 4, _EXIT],
    2: [_EXIT, 3, 5, 1],
    3: [_EXIT, _EXIT, 6, 2],
    4: [1, 5, 7, _EXIT],
    5: [2, 6, 8, 4],
    6: [3, _EXIT, 9, 5],
    7: [4, 8, _WALL, _EXIT],
    8: [5, 9, 0, 7],
    9: [6, _EXIT, _WALL, 8],
    0: [8, _WALL, _EXIT, _WALL],
}

_UNDERLAKE_ELEVATOR_KEYPAD = {
    1: [_WALL, 2, 4, _WALL],
    2: [_WALL, 3, 5, 1],
    3: [_WALL, _EXIT, 6, 2],
    4: [1, 5, 7, _WALL],
    5: [2, 6, 8, 4],
    6: [3, _WALL, 9, 5],
    7: [4, 8, _WALL, _WALL],
    8: [5, 9, 0, 7],
    9: [6, _EXIT, _WALL, 8],
    0: [8, _WALL, _WALL, _WALL],
}

_CHURCH_ELEVATOR_KEYPAD = {
    1: [_WALL, 2, 4, _WALL],
    2: [_WALL, 3, 5, 1],
    3: [_WALL, _EXIT, 6, 2],
    4: [1, 5, 7, _WALL],
    5: [2, 6, 8, 4],
    6: [3, _EXIT, 9, 5],
    7: [4, 8, 10, _WALL],
    8: [5, 9, 11, 7],
    9: [6, _EXIT, 12, 8],
    10: [7, 11, 13, _WALL],
    11: [8, 12, 14, 10],
    12: [9, _EXIT, 15, 11],
    13: [10, 14, _WALL, _WALL],
    14: [11, 15, 0, 13],
    15: [12, _EXIT, _WALL, 14],
    0: [14, _WALL, _WALL, _WALL],
}

_BIG_KEYPAD = {
    1: [_EXIT, 2, 6, _EXIT],
    2: [_EXIT, 3, 7, 1],
    3: [_EXIT, 4, 8, 2],
    4: [_EXIT, 5, 9, 3],
    5: [_EXIT, _EXIT, 10, 4],
    6: [1, 7, 11, _EXIT],
    7: [2, 8, 12, 6],
    8: [3, 9, 13, 7],
    9: [4, 10, 14, 8],
    10: [5, _EXIT, 15, 9],
    11: [6, 12, 16, _EXIT],
    12: [7, 13, 17, 11],
    13: [8, 14, 18, 12],
    14: [9, 15, 19, 13],
    15: [10, _EXIT, 20, 14],
    16: [11, 17, 21, _EXIT],
    17: [12, 18, 22, 16],
    18: [13, 19, 23, 17],
    19: [14, 20, 24, 18],
    20: [15, _EXIT, 25, 19],
    21: [16, 22, _WALL, _EXIT],
    22: [17, 23, 26, 21],
    23: [18, 24, 27, 22],
    24: [19, 25, 28, 23],
    25: [20, _EXIT, _WALL, 24],
    26: [22, 27, _EXIT, _WALL],
    27: [23, 28, _EXIT, 26],
    28: [24, _WALL, _EXIT, 27],
}

_IMAGES = [
    0b1000_0100,  # Zero
    0b1001_0101,  # One
    0b1000_0001,  # Two
    0b0010_0001,  # Three
    0b0000_0110,  # Four
    0b1001_0100,  # Five
    0b0101_0000,  # Six
    0b1000_0001,  # Seven
    0b0110_1000,  # Eight
    0b0001_1001,  # Nine
    0b0000_0000,  # Ten
    0b0001_0110,  # Eleven
    0b0100_0000,  # Start
    0b0000_1001,  # NineClosed
    0b1000_0100,  # SimpleStraight
    0b0101_0000,  # SimpleTurn
]


def get_frequencies(rng: random.Random) -> list[list[int]]:
    """Returns randomized solutions for the Tetsa's Lab frequency puzzle."""
    return [rng.choices(range(10), k=4) for _ in range(3)]


def get_keypads(rng: random.Random) -> dict[int, tuple[list[list[int]], list[tuple[int, int]]]]:
    """Returns randomized solutions for the keypad puzzles."""
    return {
        # Assembly elevator
        0: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 4),
        # Church elevator
        1: _generate_church_elevator_keycode(rng),
        # Initiation Site lockbox
        2: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 6),
        # Lake center tower (unused?)
        3: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 4),
        # Prison cell 1
        4: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 4),
        # Underlake elevator
        5: _generate_keycode(rng, _UNDERLAKE_ELEVATOR_KEYPAD, lambda code: len(code) == 4, exits=[3, 9]),
        # Vos's locker
        6: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 1),
        # The church elevator summon code must be distinct from the floor codes.
        # Avoid the possible overlaps: (1, 2, 3), (4, 5, 6), and (7, 8, 9).
        8: _generate_keycode(
            rng, _DEFAULT_KEYPAD,
            lambda code: len(code) == 3 and (code[0] not in {1, 3, 7} or code[2] != code[0] + 2)
        ),
        # Small Great Loom Control terminal
        100: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) == 5),
        # West of start lockbox and last Tower of Initiating door
        106: _generate_keycode(rng, _DEFAULT_KEYPAD, lambda code: len(code) > 1 and code[0] == 0),
        # Tower of Proving door
        200: _generate_keycode(rng, _BIG_KEYPAD, lambda code: len(code) == 10),
        # Spillways door
        201: _generate_keycode(rng, _BIG_KEYPAD, lambda code: len(code) == 14),
        # Big Great Loom Control terminal
        202: _generate_keycode(rng, _BIG_KEYPAD, lambda code: len(code) == 16),
    }


def get_pumphouse_code(rng: random.Random) -> list[int]:
    # Any code is valid so long as it requires at least one pipe to be turned from the initial orientation.
    initial = [180, 0, 0, 90]
    code = initial
    while code == initial:
        code = rng.choices([-90, 0, 90, 180], k=4)
    return code


def _expand_symmetries(digits: list[int]) -> collections.defaultdict[int, set[tuple[int, int]]]:
    def reverse_bits(x: int) -> int:
        return (
            ((x & 1) << 7) | ((x & 2) << 5) | ((x & 4) << 3) | ((x & 8) << 1) |
            ((x & 16) >> 1) | ((x & 32) >> 3) | ((x & 64) >> 5) | ((x & 128) >> 7)
        )

    result = collections.defaultdict(set)
    for index, digit in enumerate(digits):
        result[digit].add((index, 0))  # Identity
        result[(digit >> 2) | ((digit & 0x3) << 6)].add((index, 1))  # R90
        result[(digit >> 4) | ((digit & 0xf) << 4)].add((index, 2))  # R180
        result[(digit >> 6) | ((digit & 0x3f) << 2)].add((index, 3))  # R270
        reversed = reverse_bits(digit)
        result[(reversed >> 6) | ((reversed & 0x3f) << 2)].add((index, 4))  # S
        result[reversed].add((index, 5))  # SR90
        result[(reversed >> 2) | ((reversed & 0x3) << 6)].add((index, 6))  # SR180
        result[(reversed >> 4) | ((reversed & 0xf) << 4)].add((index, 7))  # SR270
    return result


_BUTTON_OPTIONS = _expand_symmetries(_IMAGES)


def _move_random_to_end[T](rng: random.Random, items: list[T]) -> None:
    if len(items) > 1:
        pos = rng.randrange(len(items))
        items[pos], items[-1] = items[-1], items[pos]


class _CodeView(Sequence[int]):
    """Adapts _random_dfs's internal code representation to a Sequence[int]."""

    def __init__(self, code: list[list[int]]):
        self._code = code

    @overload
    def __getitem__(self, index: int) -> int: ...

    @overload
    def __getitem__(self, index: slice) -> Sequence[int]: ...

    def __getitem__(self, index: int | slice) -> int | Sequence[int]:
        if isinstance(index, slice):
            return [x[-1] for x in reversed(self._code)]
        return self._code[-1 - index][-1]

    def __len__(self) -> int:
        return len(self._code)


def _random_dfs(
    rng: random.Random,
    keypad: dict[int, list[int]],
    goal: Callable[[Sequence[int]], bool],
    *,
    exits: list[int] = [],
    exclude: set[int] = set(),
) -> list[int]:
    """Generates a random sequence satisfying `goal` that ends at an exit."""
    code = [exits if exits else [k for k, v in keypad.items() if _EXIT in v]]
    # Move a random element to the end of the list so that the DFS proceeds
    # in a random order.
    _move_random_to_end(rng, code[-1])
    while code and not goal(_CodeView(code)):
        used = set(_CodeView(code)) | exclude
        next = [x for x in keypad[code[-1][-1]] if x >= 0 and x not in used]
        if next:
            code.append(next)
            _move_random_to_end(rng, code[-1])
        else:
            code[-1].pop()
            while code and not code[-1]:
                code.pop()
                if code:
                    code[-1].pop()
            if code:
                _move_random_to_end(rng, code[-1])
    if not code:
        ValueError("no valid path exists")
    return list(_CodeView(code))


def _cover_keypad(
    rng: random.Random,
    keypad: dict[int, list[int]],
    codes: list[list[int]],
) -> dict[int | None, list[int]]:
    used = set(itertools.chain.from_iterable(codes))
    components = [[c for c in sorted(used) if c != codes[0][0]]]
    if not components[-1]:  # Will be empty if the code has length 1.
        components.pop()
    # Try to add new components that could be about as big as the first code.
    count = math.ceil((len(keypad) - len(used)) / len(codes[0]))
    # Prefer edge nodes but fall back to interior nodes.
    options = [k for k, v in keypad.items() if k not in used and _EXIT in v]
    new_components = rng.sample(options, k=min(count, len(options)))
    used.update(new_components)
    if len(new_components) < count:
        options = [k for k in keypad.keys() if k not in used]
        new_components += rng.sample(options, k=min(count - len(new_components), len(options)))
        used.update(new_components)
    components += [[c] for c in new_components]

    # Encode the current set of components a graph, rooted at None.
    graph: dict[int | None, list[int]] = collections.defaultdict(list)
    for code in codes:
        for i in range(len(code) - 1):
            if code[i + 1] not in graph[code[i]]:
                graph[code[i]].append(code[i + 1])
        graph[code[-1]].append(_EXIT)
    for c in new_components:
        if _EXIT in keypad[c]:
            graph[c].append(_EXIT)
        if _WALL in keypad[c]:
            graph[c].append(_WALL)
    graph[None] = [codes[0][0]] + new_components

    # Expand the graph to cover the full keypad.
    while components:
        # Choose a random component to expand.
        _move_random_to_end(rng, components)
        while True:
            # Choose a random node to expand.
            _move_random_to_end(rng, components[-1])
            c = components[-1][-1]
            options = [x for x in keypad[c] if x >= 0 and x not in used]
            if options:
                # Choose a random direction to expand in.
                x = rng.choice(options)
                graph[c].append(x)
                components[-1].append(x)
                used.add(x)
                break
            else:
                # If c can't be expanded, remove it from future consideration.
                # Remove the entire component once it's empty.
                components[-1].pop()
                if not components[-1]:
                    components.pop()
                    break
    # With the default keypad, it's possible for 0 to not be connected if 8 was
    # the start. Add any remaining isolated nodes.
    if len(used) < len(keypad):
        graph[None] += [c for c in keypad.keys() if c not in used]
    return graph


def _assign_shapes(
    rng: random.Random,
    keypad: dict[int, list[int]],
    graph: dict[int | None, list[int]],
    start: int,
) -> dict[int, int]:
    def transform_constraint(s: int) -> int:
        """Transforms a constraint bitmask to apply to an adjacent cell."""
        return (
            ((s & 1) << 5) | ((s & 2) << 3) | ((s & 4) << 5) | ((s & 8) << 3) |
            ((s & 16) >> 3) | ((s & 32) >> 5) | ((s & 64) >> 3) | ((s & 128) >> 5)
        )

    shapes: dict[int, int] = {}
    to_process: list[tuple[int | None, int]] = [(None, c) for c in graph[None]]
    while to_process:
        parent, c = to_process.pop()
        # Only the start can have one exit.
        fn: Callable[[int], bool] = (lambda s: s.bit_count() == 1) if c == start else (lambda s: s.bit_count() > 1)
        exits = 0
        for i, x in enumerate(keypad[c]):
            mask = 0b11 << (2 * i)
            if x in graph[c]:
                if x < 0:
                    # If this direction leads to an exit, one exit must have an opening.
                    exits |= mask
                else:
                    # If this direction leads to a child, it must have an opening.
                    fn = functools.partial(lambda fn, mask, s: fn(s) and (s & mask) != 0, fn, mask)
                    to_process.append((c, x))
            elif x == parent:
                # If this direction leads to the parent, it must match the parent's opening.
                fn = functools.partial(
                    lambda fn, mask, expected, s: fn(s) and (s & mask) == expected,
                    fn,
                    mask,
                    transform_constraint(shapes[parent]) & mask,
                )
            else:
                # Otherwise, the direction should be a wall. Dead-ends are an
                # exception since the maze must contain only one start tile --
                # and therefore the dead end must use a piece with an opening
                # that opens onto an adjacent wall.
                if c == start or x < 0 or (x in shapes and shapes[x] & transform_constraint(mask) != 0):
                    fn = functools.partial(lambda fn, mask, s: fn(s) and (s & mask) == 0, fn, mask)
        if exits:
            fn = functools.partial(lambda fn, mask, s: fn(s) and (s & mask).bit_count() == 1, fn, exits)

        options = [s for s in _BUTTON_OPTIONS if fn(s)]
        if options:
            shapes[c] = rng.choice(options)
        else:
            # Dead-ends can cause placement to fail due to insufficient valid
            # exits. Make sure we're in this expected failure mode.
            num_exits = len(graph[c]) + (0 if parent is None else 1)
            if _EXIT in graph[c] and _WALL in graph[c]:
                num_exits -= 1
            if num_exits >= 2:
                raise ValueError(f"Failed to find shape for {c}; shapes={shapes}")

            # We handle this case by using a shape with no exits.
            shapes[c] = 0
    return shapes


def _remove_extra_walls(rng: random.Random, keypad: dict[int, list[int]], shapes: dict[int, int], start: int) -> None:
    to_process = [c for c in shapes.keys() if c != start]
    while to_process:
        _move_random_to_end(rng, to_process)
        c = to_process.pop()
        shape = shapes[c]

        # The new shape must maintain the connections of the current shape and
        # cannot be the start shape.
        fn = functools.partial(lambda shape, s: (s & shape) == shape and s.bit_count() != 1, shape)
        for i, x in enumerate(keypad[c]):
            mask = 0b11 << (2 * i)
            # If the existing shape has walls in a direction, they must be
            # maintained if (a) the adjacent tile is _WALL or _EXIT, or (b) the
            # adjacent tile has already had its wall removed.
            if shape & mask == 0 and (x <= 0 or (x in shapes and shapes[x] & (0b11 << (2 * (i ^ 2))) != 0)):
                fn = functools.partial(lambda fn, mask, s: fn(s) and (s & mask) == 0, fn, mask)
        shapes[c] = rng.choice(tuple(s for s in _BUTTON_OPTIONS.keys() if fn(s)))


def _generate_keycode(
    rng: random.Random,
    keypad: dict[int, list[int]],
    first_code_fn: collections.abc.Callable[[Sequence[int]], bool],
    *,
    exits: list[int] = [],
    exclude: set[int] = set(),
) -> tuple[list[list[int]], list[tuple[int, int]]]:
    # 1. Generate the keypad solutions.
    # The first solution must satisfy the provided function.
    codes = [_random_dfs(rng, keypad, first_code_fn, exits=[exits[0]] if exits else [], exclude=exclude)]
    # Every subsequent solution must not use the start square and must connect
    # to an existing solution.
    for exit in exits[1:]:
        suffix = _random_dfs(
            rng,
            keypad,
            lambda code: code[0] in itertools.chain.from_iterable(codes),
            exits=[exit],
            exclude=set([codes[0][0]]) | exclude,
        )
        code = next((code for code in reversed(codes) if suffix[0] in code))
        codes.append(code[:code.index(suffix[0])] + suffix)

    # 2. Expand the maze to include the full keypad.
    graph = _cover_keypad(rng, keypad, codes)
    assert len([x for x in itertools.chain.from_iterable(graph.values()) if x >= 0]) == len(keypad)

    # 3. Assign shapes to each keypad button.
    shapes = _assign_shapes(rng, keypad, graph, codes[0][0])
    assert len(shapes) == len(keypad)

    # 4. Make the maze more visually interesting by removing duplicate adjacent
    # walls -- without introducing any new connections.
    _remove_extra_walls(rng, keypad, shapes, codes[0][0])

    # 5. Pick a random image and permutation that satisfies each assigned shape.
    buttons = [rng.choice(tuple(_BUTTON_OPTIONS[shapes[c]])) for c in keypad.keys()]
    return (codes, buttons)


def _generate_church_elevator_keycode(rng: random.Random) -> tuple[list[list[int]], list[tuple[int, int]]]:
    codes, buttons = _generate_keycode(
        rng,
        _CHURCH_ELEVATOR_KEYPAD,
        lambda code: code[0] in {0, 1, 4, 7, 10, 13},
        exits=[3, 6, 9, 12, 15],
        exclude={15},
    )
    # Remove the last code, which is just a place holder to make the shape right.
    codes.pop()
    return (codes, buttons)
