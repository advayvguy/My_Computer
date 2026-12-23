import random
from itertools import product

import pytest
from memory_helpers import get_number, make_wires, set_number, settle

from my_computer.memory.bit import Bit
from my_computer.memory.chips import Mux8
from my_computer.memory.clock import Clock
from my_computer.memory.register8 import Register8
from my_computer.memory.wire import Wire


# ---------------- Bit ----------------

def build_bit():
    load, data, clk, q, q_bar, clr_bar = *make_wires(5), Wire(1)
    clock = Clock([clk])
    Bit(load, data, clk, q, q_bar, clr_bar)
    settle()
    return load, data, clock, q, q_bar, clr_bar


@pytest.mark.parametrize("old, new, v_load", list(product((0, 1), repeat=3)))
def test_bit_stores_only_when_load_is_1(old, new, v_load):
    load, data, clock, q, q_bar, _ = build_bit()
    load.set(1)
    data.set(old)
    clock.tick()
    clock.tick()
    assert q.get() == old

    load.set(v_load)
    data.set(new)
    settle()
    assert q.get() == old, "changed before the clock"
    clock.tick()
    expected = new if v_load else old
    assert (q.get(), q_bar.get()) == (expected, 1 - expected)


@pytest.mark.parametrize("stored", [0, 1])
def test_bit_holds_for_many_cycles(stored):
    load, data, clock, q, _, _ = build_bit()
    load.set(1)
    data.set(stored)
    clock.tick()
    load.set(0)
    for i in range(50):
        data.set(i % 2)
        clock.tick()
        assert q.get() == stored


def test_a_load_pulse_between_edges_stores_nothing():
    load, data, clock, q, _, _ = build_bit()
    data.set(1)
    for _ in range(2):              # once with the clock low, once high
        load.set(1)
        settle()
        load.set(0)
        settle()
        clock.tick()
        assert q.get() == 0


def test_bit_random_steps():
    rng = random.Random(3)
    load, data, clock, q, q_bar, clr_bar = build_bit()
    expected = 0
    for _ in range(10000):
        action = rng.random()
        if action < 0.05:
            clr_bar.set(1 - clr_bar.get())
            settle()
            if clr_bar.get() == 0:
                expected = 0
        elif action < 0.5:
            load.set(rng.randrange(2))
            data.set(rng.randrange(2))
            settle()
        else:
            clock.tick()
            if clock.current_state and clr_bar.get() and load.get():
                expected = data.get()
        assert (q.get(), q_bar.get()) == (expected, 1 - expected)


# ---------------- Register8 ----------------

def build_register():
    load, clk, clr_bar = Wire(), Wire(), Wire(1)
    data, q, q_bar = make_wires(8), make_wires(8), make_wires(8)
    clock = Clock([clk])
    Register8(load, data, clk, q, q_bar, clr_bar)
    settle()
    return load, data, clock, q, q_bar, clr_bar


def test_register_starts_at_0():
    _, _, _, q, q_bar, _ = build_register()
    assert (get_number(q), get_number(q_bar)) == (0, 255)


def test_register_stores_and_holds_every_number():
    load, data, clock, q, q_bar, _ = build_register()
    for number in range(256):
        load.set(1)
        set_number(data, number)
        clock.tick()
        assert get_number(q) == number
        clock.tick()

        load.set(0)
        set_number(data, 255 - number)
        clock.tick()
        assert get_number(q) == number, "did not hold"
        assert get_number(q_bar) == 255 - number
        clock.tick()


def test_each_bit_of_the_register_is_separate():
    load, data, clock, q, _, _ = build_register()
    load.set(1)
    for i in range(8):
        for wire in data:
            wire.set(0)
        data[i].set(1)
        clock.tick()
        assert [wire.get() for wire in q] == [int(n == i) for n in range(8)]
        clock.tick()


def test_register_clear():
    load, data, clock, q, _, clr_bar = build_register()
    load.set(1)
    set_number(data, 255)
    clock.tick()
    clr_bar.set(0)
    settle()
    assert get_number(q) == 0
    clr_bar.set(1)
    settle()
    assert get_number(q) == 0


def test_register_random_steps():
    rng = random.Random(4)
    load, data, clock, q, q_bar, clr_bar = build_register()
    expected = 0
    for _ in range(4000):
        action = rng.random()
        if action < 0.05:
            clr_bar.set(1 - clr_bar.get())
            settle()
            if clr_bar.get() == 0:
                expected = 0
        elif action < 0.5:
            load.set(rng.randrange(2))
            set_number(data, rng.randrange(256))
            settle()
        else:
            clock.tick()
            if clock.current_state and clr_bar.get() and load.get():
                expected = get_number(data)
        assert get_number(q) == expected
        assert get_number(q_bar) == 255 - expected


def test_two_registers_swap_on_the_same_edge():
    load, clk, swap = Wire(1), Wire(), Wire()
    clock = Clock([clk])
    start_a, start_b, in_a, in_b, a, b = (make_wires(8) for _ in range(6))
    Mux8(start_a, b, swap, in_a)
    Mux8(start_b, a, swap, in_b)
    Register8(load, in_a, clk, a, make_wires(8))
    Register8(load, in_b, clk, b, make_wires(8))

    set_number(start_a, 5)
    set_number(start_b, 200)
    clock.tick()
    clock.tick()
    swap.set(1)
    for expected in ((200, 5), (5, 200), (200, 5)):
        clock.tick()
        assert (get_number(a), get_number(b)) == expected
        clock.tick()
