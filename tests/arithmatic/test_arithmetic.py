import pytest

from my_computer.arithmetic.half_adder import half_adder


def test_half_adder():
    assert half_adder(0, 0) == (0, 0)
    assert half_adder(0, 1) == (1, 0)
    assert half_adder(1, 0) == (1, 0)
    assert half_adder(1, 1) == (0, 1)

from my_computer.arithmetic.full_adder import full_adder


def test_full_adder():
    assert full_adder(0, 0, 0) == (0, 0)
    assert full_adder(0, 0, 1) == (1, 0)
    assert full_adder(0, 1, 0) == (1, 0)
    assert full_adder(0, 1, 1) == (0, 1)
    assert full_adder(1, 0, 0) == (1, 0)
    assert full_adder(1, 0, 1) == (0, 1)
    assert full_adder(1, 1, 0) == (0, 1)
    assert full_adder(1, 1, 1) == (1, 1)

from my_computer.arithmetic.add8 import add8


def test_add8():
    assert add8(
        (0, 0, 0, 0, 0, 0, 0, 1),
        (0, 0, 0, 0, 0, 0, 0, 1)
    ) == ((0, 0, 0, 0, 0, 0, 1, 0), 0)

    assert add8(
        (0, 0, 0, 0, 0, 0, 0, 1),
        (0, 0, 0, 0, 0, 0, 1, 0)
    ) == ((0, 0, 0, 0, 0, 0, 1, 1), 0)

    assert add8(
        (0, 0, 0, 0, 1, 1, 1, 1),
        (0, 0, 0, 0, 0, 0, 0, 1)
    ) == ((0, 0, 0, 1, 0, 0, 0, 0), 0)

    assert add8(
        (1, 1, 1, 1, 1, 1, 1, 1),
        (0, 0, 0, 0, 0, 0, 0, 1)
    ) == ((0, 0, 0, 0, 0, 0, 0, 0), 1)

from my_computer.arithmetic.inc8 import inc8


def test_inc8():
    # 0 + 1 = 1
    assert inc8((0, 0, 0, 0, 0, 0, 0, 0)) == (
        0, 0, 0, 0, 0, 0, 0, 1
    )

    # 1 + 1 = 2
    assert inc8((0, 0, 0, 0, 0, 0, 0, 1)) == (
        0, 0, 0, 0, 0, 0, 1, 0
    )

    # 7 + 1 = 8
    assert inc8((0, 0, 0, 0, 0, 1, 1, 1)) == (
        0, 0, 0, 0, 1, 0, 0, 0
    )

    # 15 + 1 = 16
    assert inc8((0, 0, 0, 0, 1, 1, 1, 1)) == (
        0, 0, 0, 1, 0, 0, 0, 0
    )

    # 255 + 1 = 0 (8-bit overflow)
    assert inc8((1, 1, 1, 1, 1, 1, 1, 1)) == (
        0, 0, 0, 0, 0, 0, 0, 0
    )

from my_computer.arithmetic.sub8 import sub8


def test_sub8():
    # 5 - 3 = 2
    assert sub8(
        (0, 0, 0, 0, 0, 1, 0, 1),
        (0, 0, 0, 0, 0, 0, 1, 1)
    ) == ((0, 0, 0, 0, 0, 0, 1, 0), 1)

    # 3 - 5 = -2 (wrapped to 254)
    assert sub8(
        (0, 0, 0, 0, 0, 0, 1, 1),
        (0, 0, 0, 0, 0, 1, 0, 1)
    ) == ((1, 1, 1, 1, 1, 1, 1, 0), 0)

    # 5 - 5 = 0
    assert sub8(
        (0, 0, 0, 0, 0, 1, 0, 1),
        (0, 0, 0, 0, 0, 1, 0, 1)
    ) == ((0, 0, 0, 0, 0, 0, 0, 0), 1)

    # 0 - 1 = -1 (wrapped to 255)
    assert sub8(
        (0, 0, 0, 0, 0, 0, 0, 0),
        (0, 0, 0, 0, 0, 0, 0, 1)
    ) == ((1, 1, 1, 1, 1, 1, 1, 1), 0)

    # 255 - 1 = 254
    assert sub8(
        (1, 1, 1, 1, 1, 1, 1, 1),
        (0, 0, 0, 0, 0, 0, 0, 1)
    ) == ((1, 1, 1, 1, 1, 1, 1, 0), 1)