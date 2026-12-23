"""Exhaustive RAM tests. Nothing here repeats the other RAM test files.

A RAM can hold far too many different contents to try them all, so these
tests cover every situation, every move between situations, and the standard
test that chip makers use to find faulty memory.
"""

from collections import deque
from itertools import product

import pytest
from memory_helpers import get_number, make_wires, set_number, settle
from ram_helper import Ram

from my_computer.memory.clock import Clock
from my_computer.memory.ram8 import Ram8
from my_computer.memory.ram64 import Ram64
from my_computer.memory.ram256 import Ram256
from my_computer.memory.register8 import Register8
from my_computer.memory.wire import Wire


def every_ordered_pair(size):
    """Visits numbers so that each one is followed once by every other."""
    for first in range(size):
        yield first
        for second in range(first + 1, size):
            yield first
            yield second
    yield 0


def test_every_ordered_pair_really_covers_everything():
    order = list(every_ordered_pair(8))
    assert set(zip(order, order[1:])) == set(product(range(8), repeat=2))


# ---------------- every situation, and every move out of it ----------------
#
# Two addresses are watched, each holding 0 or 255. A situation is:
#   (load, data, clear, address, clock, what is stored in both addresses)
# From each one we try all 16 settings of the inputs, and a clock tick.

TICK = "tick"
ACTIONS = [TICK] + list(product((0, 1), repeat=4))


def next_situation(situation, action):
    load, data, clr_bar, where, clock, stored = situation
    if action == TICK:
        clock = 1 - clock
        if clock == 1 and load and clr_bar:
            stored = (data, stored[1]) if where == 0 else (stored[0], data)
    else:
        load, data, clr_bar, where = action
        if clr_bar == 0:
            stored = (0, 0)
    return (load, data, clr_bar, where, clock, stored)


def way_to_something_new(start, tried):
    """The shortest list of actions that ends in one not tried yet."""
    waiting, seen = deque([(start, [])]), {start}
    while waiting:
        situation, path = waiting.popleft()
        for action in ACTIONS:
            if (situation, action) not in tried:
                return path + [action]
        for action in ACTIONS:
            after = next_situation(situation, action)
            if after not in seen:
                seen.add(after)
                waiting.append((after, path + [action]))
    return None


@pytest.mark.parametrize("kind, addresses", [
    (Ram8, (0, 7)),
    (Ram8, (3, 4)),
    (Ram64, (7, 8)),            # next to each other, in different blocks
    (Ram64, (5, 61)),           # same place in different blocks
    (Ram256, (63, 64)),
])
def test_every_situation_and_every_action(kind, addresses):
    ram = Ram(kind)
    situation, tried = (0, 0, 1, 0, 0, (0, 0)), set()
    ram.point_at(addresses[0])

    while (path := way_to_something_new(situation, tried)) is not None:
        for action in path:
            tried.add((situation, action))
            if action == TICK:
                ram.clock.tick()
            else:
                load, data, clr_bar, where = action
                ram.load.set(load)
                set_number(ram.data, 255 * data)
                ram.clr_bar.set(clr_bar)
                set_number(ram.address, addresses[where])
                settle()
            before, situation = situation, next_situation(situation, action)
            where, stored = situation[3], situation[5]
            assert get_number(ram.out) == 255 * stored[where], (
                f"{action} in situation {before}")

    situations = {situation for situation, _ in tried}
    assert len(situations) == 80
    assert len(tried) == 80 * len(ACTIONS)


# ---------------- every move between addresses ----------------

@pytest.mark.parametrize("kind", [Ram8, Ram64, Ram256])
def test_reading_after_every_other_address(kind):
    """Moving from any address straight to any other shows the right byte."""
    ram = Ram(kind)
    numbers = [(address * 5 + 1) % 256 for address in range(ram.size)]
    ram.fill(numbers)
    for address in every_ordered_pair(ram.size):
        assert ram.read(address) == numbers[address]


def test_writing_straight_after_every_other_address():
    """Load stays on, and the address changes between writes."""
    ram, expected = Ram(Ram8), [0] * 8
    ram.load.set(1)
    for step, address in enumerate(every_ordered_pair(8)):
        number = (step * 37 + 1) % 256
        set_number(ram.address, address)
        set_number(ram.data, number)
        ram.cycle()
        expected[address] = number
    ram.load.set(0)
    settle()
    assert ram.read_all() == expected


# ---------------- every change of a byte ----------------

def test_a_byte_can_change_from_every_number_to_every_other():
    """All 65,536 changes, on the register that every RAM is made of."""
    load, clk, data, q = Wire(1), Wire(), make_wires(8), make_wires(8)
    clock = Clock([clk])
    Register8(load, data, clk, q, make_wires(8))
    for number in every_ordered_pair(256):
        set_number(data, number)
        clock.tick()
        assert get_number(q) == number
        clock.tick()


# ---------------- March C- ----------------

@pytest.mark.parametrize("kind, pattern", [
    *product([Ram8, Ram64], [0b00000000, 0b01010101, 0b00110011, 0b00001111]),
    (Ram256, 0b00000000),
])
def test_march_c_minus(kind, pattern):
    """The classic factory test for memory chips.

    It walks up and down the addresses, reading each byte just before
    replacing it with its opposite. That finds bits that are stuck, bits that
    only change one way, addresses that overlap, and bytes that disturb
    bytes before or after them.
    """
    ram, opposite = Ram(kind), 255 - pattern
    up, down = range(ram.size), range(ram.size - 1, -1, -1)

    for address in up:
        ram.write(address, pattern)
    for order, old, new in [
        (up, pattern, opposite),
        (up, opposite, pattern),
        (down, pattern, opposite),
        (down, opposite, pattern),
    ]:
        for address in order:
            assert ram.read(address) == old, f"address {address}"
            ram.write(address, new)
    assert ram.read_all() == [pattern] * ram.size


# ---------------- RAMs wired straight to each other ----------------

@pytest.mark.parametrize("kind", [Ram8, Ram64, Ram256])
def test_two_rams_wired_in_a_circle_swap_on_every_edge(kind):
    """Each RAM's output is the other's data, so both must use old values."""
    clk, wires_a, wires_b = Wire(), make_wires(8), make_wires(8)
    a = Ram(kind, clk, data=wires_b, out=wires_a)
    b = Ram(kind, clk, data=wires_a, out=wires_b)
    last = a.size - 1
    a.point_at(last)
    b.point_at(last)

    # Nothing outside can set the data, so put the first byte in by hand.
    set_number(wires_b, 0b11001010)
    a.load.set(1)
    settle()
    a.clock.tick()
    a.load.set(0)
    set_number(wires_b, 0)
    settle()
    a.clock.tick()
    assert (get_number(wires_a), get_number(wires_b)) == (0b11001010, 0)

    a.load.set(1)
    b.load.set(1)
    for turn in range(6):
        a.clock.tick()
        expected = (0, 0b11001010) if turn % 2 == 0 else (0b11001010, 0)
        assert (get_number(wires_a), get_number(wires_b)) == expected
        a.clock.tick()


def test_a_ram_wired_to_itself_keeps_its_values():
    """Storing its own output again and again must not change it."""
    wires = make_wires(8)
    ram = Ram(Ram8, data=wires, out=wires)
    ram.load.set(1)
    for address in range(8):
        ram.point_at(address)
        set_number(wires, address * 30 + 7)     # put in by hand once
        for _ in range(4):
            ram.cycle()
            assert get_number(wires) == address * 30 + 7
    ram.load.set(0)
    settle()
    assert ram.read_all() == [address * 30 + 7 for address in range(8)]


# ---------------- used the way a program would ----------------

@pytest.mark.parametrize("kind", [Ram64, Ram256])
def test_fibonacci(kind):
    ram = Ram(kind)
    ram.write(0, 0)
    ram.write(1, 1)
    for address in range(2, 14):
        ram.write(address, ram.read(address - 1) + ram.read(address - 2))
    assert [ram.read(n) for n in range(14)] == [
        0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233]


@pytest.mark.parametrize("kind", [Ram8, Ram64])
def test_sorting_in_place(kind):
    ram = Ram(kind)
    size = min(ram.size, 16)
    numbers = [(n * 91 + 17) % 256 for n in range(size)]
    ram.fill(numbers)
    for end in range(size - 1, 0, -1):
        for n in range(end):
            left, right = ram.read(n), ram.read(n + 1)
            if left > right:
                ram.write(n, right)
                ram.write(n + 1, left)
    assert [ram.read(n) for n in range(size)] == sorted(numbers)


def test_primes_using_the_whole_ram256():
    """One byte per number: 1 means prime. Uses every address."""
    ram = Ram(Ram256)
    for number in range(2, 256):
        ram.write(number, 1)
    for number in range(2, 16):
        if ram.read(number) == 1:
            for multiple in range(number * number, 256, number):
                if ram.read(multiple) == 1:
                    ram.write(multiple, 0)
    primes = [number for number in range(256) if ram.read(number) == 1]
    assert primes[:10] == [2, 3, 5, 7, 11, 13, 17, 19, 23, 29]
    assert len(primes) == 54 and primes[-1] == 251
