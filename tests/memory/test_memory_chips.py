import random
from itertools import product

import pytest
from memory_helpers import get_number, make_wires, set_number, settle

from my_computer.memory.chips import (
    DMux, DMux4Way, DMux8Way, Mux, Mux4Way8, Mux8, Mux8Way8,
)
from my_computer.memory.wire import Wire


def test_mux_truth_table():
    a, b, select, out = make_wires(4)
    Mux(a, b, select, out)
    for va, vb, vs in product((0, 1), repeat=3):
        a.set(va)
        b.set(vb)
        select.set(vs)
        settle()
        assert out.get() == (vb if vs else va)


def test_mux8_picks_the_whole_byte():
    a, b, select, out = make_wires(8), make_wires(8), Wire(), make_wires(8)
    Mux8(a, b, select, out)
    for number in range(256):
        set_number(a, number)
        set_number(b, 255 - number)
        for choice, expected in ((0, number), (1, 255 - number)):
            select.set(choice)
            settle()
            assert get_number(out) == expected


wide_muxes = pytest.mark.parametrize(
    "mux, ways, address_size", [(Mux4Way8, 4, 2), (Mux8Way8, 8, 3)]
)


def build_mux(mux, ways, address_size):
    options = tuple(make_wires(8) for _ in range(ways))
    address, out = make_wires(address_size), make_wires(8)
    mux(options, address, out)
    return options, address, out


@wide_muxes
def test_wide_mux_every_address_with_random_bytes(mux, ways, address_size):
    options, address, out = build_mux(mux, ways, address_size)
    rng = random.Random(1)
    for _ in range(100):
        numbers = [rng.randrange(256) for _ in range(ways)]
        for wires, number in zip(options, numbers):
            set_number(wires, number)
        for chosen in range(ways):
            set_number(address, chosen)
            settle()
            assert get_number(out) == numbers[chosen]


@wide_muxes
def test_wide_mux_ignores_options_that_are_not_chosen(mux, ways, address_size):
    options, address, out = build_mux(mux, ways, address_size)
    for chosen in range(ways):
        set_number(address, chosen)
        for i in range(ways):
            set_number(options[i], 0)
        set_number(options[chosen], 0b10100101)
        settle()
        for other in range(ways):
            if other != chosen:
                set_number(options[other], 255)
                settle()
                assert get_number(out) == 0b10100101


@wide_muxes
def test_wide_mux_output_follows_the_chosen_option(mux, ways, address_size):
    options, address, out = build_mux(mux, ways, address_size)
    for chosen in range(ways):
        set_number(address, chosen)
        for number in (0, 255, 1, 128, 85, 170):
            set_number(options[chosen], number)
            settle()
            assert get_number(out) == number


def test_dmux_truth_table():
    i, select, a, b = make_wires(4)
    DMux(i, select, a, b)
    for vi, vs in product((0, 1), repeat=2):
        i.set(vi)
        select.set(vs)
        settle()
        assert (a.get(), b.get()) == ((0, vi) if vs else (vi, 0))


@pytest.mark.parametrize(
    "dmux, ways, address_size", [(DMux4Way, 4, 2), (DMux8Way, 8, 3)]
)
def test_wide_dmux_every_move_between_addresses(dmux, ways, address_size):
    i, address, outputs = Wire(), make_wires(address_size), make_wires(ways)
    dmux(i, address, outputs)
    for before, after, value in product(range(ways), range(ways), (0, 1)):
        for chosen in (before, after):
            i.set(value)
            set_number(address, chosen)
            settle()
            expected = [value if n == chosen else 0 for n in range(ways)]
            assert [wire.get() for wire in outputs] == expected
