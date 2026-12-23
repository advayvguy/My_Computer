import random

import pytest
from memory_helpers import get_number, make_wires, set_number, settle

from my_computer.memory.clock import Clock
from my_computer.memory.ram8 import Ram8
from my_computer.memory.wire import Wire


class Ram:
    """A Ram8 with all its wires, and simple ways to use it."""

    def __init__(self):
        self.load, self.clk, self.clr_bar = Wire(), Wire(), Wire(1)
        self.data, self.address, self.out = (
            make_wires(8), make_wires(3), make_wires(8)
        )
        self.clock = Clock([self.clk])
        Ram8(self.load, self.data, self.address, self.clk, self.out,
             self.clr_bar)
        settle()

    def write(self, address, number):
        set_number(self.address, address)
        set_number(self.data, number)
        self.load.set(1)
        self.clock.tick()
        self.clock.tick()
        self.load.set(0)
        settle()

    def read(self, address):
        set_number(self.address, address)
        settle()
        return get_number(self.out)

    def read_all(self):
        return [self.read(address) for address in range(8)]


@pytest.fixture
def ram():
    return Ram()


def test_starts_empty(ram):
    assert ram.read_all() == [0] * 8


def test_each_address_has_its_own_register(ram):
    numbers = [1, 11, 21, 31, 41, 51, 61, 71]
    for address, number in enumerate(numbers):
        ram.write(address, number)
    assert ram.read_all() == numbers


@pytest.mark.parametrize("address", range(8))
def test_writing_one_address_leaves_the_others_alone(ram, address):
    expected = [100 + n for n in range(8)]
    for n, number in enumerate(expected):
        ram.write(n, number)
    for number in (0, 255, 170, 85):
        ram.write(address, number)
        expected[address] = number
        assert ram.read_all() == expected


@pytest.mark.parametrize("address", range(8))
def test_every_number_in_every_address(ram, address):
    for number in range(256):
        ram.write(address, number)
        assert ram.read(address) == number


def test_nothing_is_stored_when_load_is_0(ram):
    ram.write(3, 99)
    set_number(ram.data, 255)
    for address in range(8):
        set_number(ram.address, address)
        ram.clock.tick()
        ram.clock.tick()
    assert ram.read_all() == [0, 0, 0, 99, 0, 0, 0, 0]


def test_reading_needs_no_clock(ram):
    ram.write(2, 20)
    ram.write(5, 50)
    before = ram.clock.current_state
    assert [ram.read(2), ram.read(5), ram.read(2)] == [20, 50, 20]
    assert ram.clock.current_state == before


def test_out_shows_old_value_before_the_edge_and_new_after(ram):
    ram.write(6, 10)
    set_number(ram.address, 6)
    set_number(ram.data, 77)
    ram.load.set(1)
    settle()
    assert get_number(ram.out) == 10
    ram.clock.tick()
    assert get_number(ram.out) == 77


def test_only_the_address_at_the_edge_is_written(ram):
    set_number(ram.data, 42)
    ram.load.set(1)
    for address in range(8):            # clock low
        set_number(ram.address, address)
        settle()
    set_number(ram.address, 4)
    ram.clock.tick()
    for address in range(8):            # clock high
        set_number(ram.address, address)
        settle()
    ram.load.set(0)
    settle()
    assert ram.read_all() == [0, 0, 0, 0, 42, 0, 0, 0]


def test_clear_empties_every_address(ram):
    for address in range(8):
        ram.write(address, 255)
    ram.clr_bar.set(0)
    settle()
    assert ram.read_all() == [0] * 8
    ram.clr_bar.set(1)
    settle()
    assert ram.read_all() == [0] * 8
    ram.write(1, 9)
    assert ram.read(1) == 9


def test_two_rams_are_separate():
    first, second = Ram(), Ram()
    first.write(0, 1)
    second.write(0, 2)
    assert (first.read(0), second.read(0)) == (1, 2)


@pytest.mark.parametrize("seed", range(4))
def test_random_steps_against_a_plain_list(ram, seed):
    rng = random.Random(seed)
    expected, address = [0] * 8, 0
    for _ in range(2000):
        action = rng.random()
        if action < 0.01:
            ram.clr_bar.set(0)
            settle()
            ram.clr_bar.set(1)
            settle()
            expected = [0] * 8
        elif action < 0.5:
            address = rng.randrange(8)
            ram.load.set(rng.randrange(2))
            set_number(ram.address, address)
            set_number(ram.data, rng.randrange(256))
            settle()
        else:
            ram.clock.tick()
            if ram.clock.current_state == 1 and ram.load.get() == 1:
                expected[address] = get_number(ram.data)
        assert get_number(ram.out) == expected[address]
    ram.load.set(0)
    settle()
    assert ram.read_all() == expected
