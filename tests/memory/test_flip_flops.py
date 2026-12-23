import random
from itertools import product

import pytest
from memory_helpers import Recorder, make_wires, settle

from my_computer.memory.clock import Clock
from my_computer.memory.dff import DFF, DLatch
from my_computer.memory.jkff import JKFF
from my_computer.memory.wire import Wire


# ---------------- D latch ----------------

def build_latch():
    d, enable, q, q_bar, clr_bar = Wire(), Wire(), Wire(), Wire(), Wire(1)
    DLatch(d, enable, q, q_bar, clr_bar)
    settle()
    return d, enable, q, q_bar, clr_bar


def test_latch_starts_at_0():
    _, _, q, q_bar, _ = build_latch()
    assert (q.get(), q_bar.get()) == (0, 1)


def test_latch_follows_data_while_enabled():
    d, enable, q, q_bar, _ = build_latch()
    enable.set(1)
    for value in (1, 0, 1, 1, 0):
        d.set(value)
        settle()
        assert (q.get(), q_bar.get()) == (value, 1 - value)


@pytest.mark.parametrize("stored", [0, 1])
def test_latch_holds_while_disabled(stored):
    d, enable, q, q_bar, _ = build_latch()
    d.set(stored)
    enable.set(1)
    settle()
    enable.set(0)
    settle()
    for value in (1, 0, 1, 0):
        d.set(value)
        settle()
        assert (q.get(), q_bar.get()) == (stored, 1 - stored)


@pytest.mark.parametrize("enabled", [0, 1])
def test_latch_clear_wins_over_data(enabled):
    d, enable, q, q_bar, clr_bar = build_latch()
    d.set(1)
    enable.set(1)
    settle()
    enable.set(enabled)
    settle()
    assert q.get() == 1
    clr_bar.set(0)
    settle()
    assert (q.get(), q_bar.get()) == (0, 1)


# ---------------- D flip-flop ----------------

def build_dff(d_start=0):
    d, clk, q, q_bar, clr_bar = Wire(d_start), Wire(), Wire(), Wire(), Wire(1)
    clock = Clock([clk])
    DFF(d, clk, q, q_bar, clr_bar)
    settle()
    return d, clock, q, q_bar, clr_bar


@pytest.mark.parametrize("d_start", [0, 1])
def test_dff_starts_at_0_whatever_the_input(d_start):
    _, _, q, q_bar, _ = build_dff(d_start)
    assert (q.get(), q_bar.get()) == (0, 1)


@pytest.mark.parametrize("old, new", list(product((0, 1), repeat=2)))
def test_dff_changes_only_on_the_rising_edge(old, new):
    d, clock, q, _, _ = build_dff()
    d.set(old)
    clock.tick()
    clock.tick()
    assert q.get() == old

    d.set(new)
    settle()
    assert q.get() == old, "changed while the clock was low"
    clock.tick()
    assert q.get() == new, "did not store on the rising edge"
    d.set(1 - new)
    settle()
    assert q.get() == new, "changed while the clock was high"
    clock.tick()
    assert q.get() == new, "changed on the falling edge"


@pytest.mark.parametrize("clock_high", [False, True])
def test_dff_clear_works_at_once_and_stays_cleared(clock_high):
    d, clock, q, q_bar, clr_bar = build_dff()
    d.set(1)
    clock.tick()
    if not clock_high:
        clock.tick()
    assert q.get() == 1

    clr_bar.set(0)
    settle()
    assert (q.get(), q_bar.get()) == (0, 1)
    for _ in range(4):
        clock.tick()
        assert q.get() == 0, "stored a value while being cleared"

    before = clock.current_state
    clr_bar.set(1)
    settle()
    assert q.get() == 0, "old value came back after the clear"
    if before == 1:
        clock.tick()
        assert q.get() == 0
    clock.tick()
    assert q.get() == 1, "did not work again after the clear"


def test_dff_works_without_a_clear_wire():
    d, clk, q = make_wires(3)
    clock = Clock([clk])
    DFF(d, clk, q, Wire())
    d.set(1)
    clock.tick()
    assert q.get() == 1


@pytest.mark.parametrize("seed", range(5))
def test_dff_random_steps_and_no_flicker(seed):
    rng = random.Random(seed)
    d, clock, q, q_bar, clr_bar = build_dff()
    recorder = Recorder(q)
    expected = 0
    for _ in range(3000):
        before, seen = expected, len(recorder.values)
        action = rng.random()
        if action < 0.1:
            clr_bar.set(1 - clr_bar.get())
            settle()
            if clr_bar.get() == 0:
                expected = 0
        elif action < 0.5:
            d.set(rng.randrange(2))
            settle()
        else:
            clock.tick()
            if clock.current_state == 1 and clr_bar.get() == 1:
                expected = d.get()
        assert (q.get(), q_bar.get()) == (expected, 1 - expected)
        assert len(recorder.values) - seen == (before != expected), "flicker"


@pytest.mark.parametrize("backwards", [False, True])
def test_a_row_of_dffs_moves_one_step_per_cycle(backwards):
    wires, clk = make_wires(9), Wire()
    clock = Clock([clk])
    order = reversed(range(8)) if backwards else range(8)
    for i in order:
        DFF(wires[i], clk, wires[i + 1], Wire())
    rng, expected = random.Random(7), [0] * 8
    for _ in range(300):
        value = rng.randrange(2)
        wires[0].set(value)
        clock.tick()
        expected = [value] + expected[:-1]
        assert [wire.get() for wire in wires[1:]] == expected
        clock.tick()
        assert [wire.get() for wire in wires[1:]] == expected


# ---------------- JK flip-flop ----------------

def build_jk():
    j, k, clk, q, q_bar, clr_bar = *make_wires(5), Wire(1)
    clock = Clock([clk])
    JKFF(j, k, clk, q, q_bar, clr_bar)
    settle()
    return j, k, clock, q, q_bar, clr_bar


def next_jk(q, j, k):
    return {(0, 0): q, (0, 1): 0, (1, 0): 1, (1, 1): 1 - q}[(j, k)]


@pytest.mark.parametrize("start, vj, vk", list(product((0, 1), repeat=3)))
def test_jk_truth_table(start, vj, vk):
    j, k, clock, q, q_bar, _ = build_jk()
    j.set(start)
    k.set(1 - start)
    clock.tick()
    clock.tick()
    assert q.get() == start

    j.set(vj)
    k.set(vk)
    settle()
    assert q.get() == start, "changed before the clock"
    clock.tick()
    expected = next_jk(start, vj, vk)
    assert (q.get(), q_bar.get()) == (expected, 1 - expected)
    clock.tick()
    assert q.get() == expected, "changed on the falling edge"


def test_jk_toggles_at_half_the_clock_speed():
    j, k, clock, q, _, _ = build_jk()
    j.set(1)
    k.set(1)
    seen = []
    for _ in range(8):
        clock.tick()
        seen.append(q.get())
    assert seen == [1, 1, 0, 0, 1, 1, 0, 0]


@pytest.mark.parametrize("seed", range(5))
def test_jk_random_steps_and_no_flicker(seed):
    rng = random.Random(seed)
    j, k, clock, q, q_bar, clr_bar = build_jk()
    recorder = Recorder(q)
    expected = 0
    for _ in range(3000):
        before, seen = expected, len(recorder.values)
        action = rng.random()
        if action < 0.1:
            clr_bar.set(1 - clr_bar.get())
            settle()
            if clr_bar.get() == 0:
                expected = 0
        elif action < 0.5:
            j.set(rng.randrange(2))
            k.set(rng.randrange(2))
            settle()
        else:
            clock.tick()
            if clock.current_state == 1 and clr_bar.get() == 1:
                expected = next_jk(expected, j.get(), k.get())
        assert (q.get(), q_bar.get()) == (expected, 1 - expected)
        assert len(recorder.values) - seen == (before != expected), "flicker"
