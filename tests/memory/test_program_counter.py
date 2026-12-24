import random
from itertools import product

import pytest
from memory_helpers import Recorder, get_number, make_wires, set_number, settle

from my_computer.memory.clock import Clock
from my_computer.memory.program_counter import ProgramCounter


class Counter:
    """A ProgramCounter with all its wires, and simple ways to use it."""

    def __init__(self):
        self.data, self.out = make_wires(8), make_wires(8)
        self.load, self.inc, self.reset, self.clk = make_wires(4)
        self.clock = Clock([self.clk])
        ProgramCounter(self.data, self.load, self.inc, self.reset, self.clk,
                       self.out)
        settle()

    def inputs(self, data=0, load=0, inc=0, reset=0):
        set_number(self.data, data)
        self.load.set(load)
        self.inc.set(inc)
        self.reset.set(reset)
        settle()

    def cycle(self):
        self.clock.tick()
        self.clock.tick()

    def jump_to(self, address):
        self.inputs(data=address, load=1)
        self.cycle()
        self.inputs()

    @property
    def count(self):
        return get_number(self.out)


@pytest.fixture
def pc():
    return Counter()


def test_starts_at_0(pc):
    assert pc.count == 0


# ---------------- the four rules ----------------

def test_inc_counts_through_every_address_and_wraps_to_0(pc):
    pc.inputs(inc=1)
    for cycle in range(1, 513):
        pc.clock.tick()
        assert pc.count == cycle % 256
        pc.clock.tick()
        assert pc.count == cycle % 256, "changed on the falling edge"


def test_load_can_jump_to_every_address(pc):
    for address in list(range(256)) + list(range(255, -1, -1)):
        pc.jump_to(address)
        assert pc.count == address


@pytest.mark.parametrize("address", [0, 1, 127, 128, 255])
def test_holds_still_when_nothing_is_on(pc, address):
    pc.jump_to(address)
    for number in range(20):
        pc.inputs(data=number * 13)
        pc.cycle()
        assert pc.count == address


@pytest.mark.parametrize("address", [1, 128, 255])
def test_reset_goes_to_0(pc, address):
    pc.jump_to(address)
    pc.inputs(reset=1)
    pc.cycle()
    assert pc.count == 0


# ---------------- several inputs at once ----------------

@pytest.mark.parametrize(
    "load, inc, reset", list(product((0, 1), repeat=3)))
def test_which_input_wins(pc, load, inc, reset):
    """reset beats load, and load beats inc."""
    pc.jump_to(50)
    pc.inputs(data=200, load=load, inc=inc, reset=reset)
    pc.cycle()
    if reset:
        expected = 0
    elif load:
        expected = 200
    elif inc:
        expected = 51
    else:
        expected = 50
    assert pc.count == expected


# ---------------- timing ----------------

@pytest.mark.parametrize("load, expected", [(0, 11), (1, 99)])
def test_changes_only_on_the_rising_edge(pc, load, expected):
    pc.jump_to(10)
    pc.inputs(data=99, load=load, inc=1)
    assert pc.count == 10, "changed before the clock"
    pc.clock.tick()
    assert pc.count == expected
    pc.inputs(data=77, load=1)
    assert pc.count == expected, "changed while the clock was high"
    pc.clock.tick()
    assert pc.count == expected, "changed on the falling edge"


def test_a_pulse_between_edges_does_nothing(pc):
    pc.jump_to(10)
    pc.inputs(data=99, load=1, inc=1)
    pc.inputs()
    pc.cycle()
    assert pc.count == 10


@pytest.mark.parametrize("clock_high", [False, True])
def test_reset_acts_at_once_without_a_clock_edge(pc, clock_high):
    pc.jump_to(123)
    if clock_high:
        pc.clock.tick()
    pc.inputs(reset=1)
    assert pc.count == 0
    pc.inputs(reset=0)
    assert pc.count == 0, "the old address came back"


def test_stays_at_0_while_reset_is_held(pc):
    pc.inputs(data=200, load=1, inc=1, reset=1)
    for _ in range(5):
        pc.cycle()
        assert pc.count == 0


def test_counts_from_0_after_a_reset(pc):
    pc.jump_to(40)
    pc.inputs(reset=1)
    pc.inputs(inc=1)
    for expected in (1, 2, 3):
        pc.cycle()
        assert pc.count == expected


def test_each_bit_changes_at_most_once_per_edge(pc):
    """The ROM reads this address, so it must not flicker."""
    pc.inputs(inc=1)
    recorders = [Recorder(wire) for wire in pc.out]
    for _ in range(256):
        before = [len(recorder.values) for recorder in recorders]
        pc.cycle()
        for recorder, length in zip(recorders, before):
            assert len(recorder.values) - length <= 1


# ---------------- used the way a CPU would ----------------

def test_jump_while_inc_stays_on(pc):
    """inc can be left on all the time, and load turned on to jump."""
    seen = []
    for _ in range(10):
        seen.append(pc.count)
        pc.inputs(data=2, load=int(pc.count == 5), inc=1)
        pc.cycle()
    assert seen == [0, 1, 2, 3, 4, 5, 2, 3, 4, 5]


def test_jump_to_itself_stays_there(pc):
    pc.jump_to(30)
    pc.inputs(data=30, load=1, inc=1)
    for _ in range(5):
        pc.cycle()
        assert pc.count == 30


def test_two_counters_are_separate():
    first, second = Counter(), Counter()
    first.jump_to(10)
    second.jump_to(20)
    assert (first.count, second.count) == (10, 20)


@pytest.mark.parametrize("seed", range(5))
def test_random_steps(pc, seed):
    rng, expected = random.Random(seed), 0
    for step in range(3000):
        if rng.random() < 0.5:
            pc.inputs(data=rng.randrange(256), load=rng.randrange(2),
                      inc=rng.randrange(2), reset=int(rng.random() < 0.1))
            if pc.reset.get():
                expected = 0
        else:
            pc.clock.tick()
            if pc.clock.current_state == 1 and not pc.reset.get():
                if pc.load.get():
                    expected = get_number(pc.data)
                elif pc.inc.get():
                    expected = (expected + 1) % 256
        assert pc.count == expected, f"step {step}"
