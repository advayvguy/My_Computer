"""Every test here runs twice: once on Ram64 and once on Ram256."""

import random

import pytest
from memory_helpers import Recorder, get_number, set_number, settle, to_bits
from ram_helper import Ram

from my_computer.memory.ram8 import Ram8
from my_computer.memory.ram64 import Ram64
from my_computer.memory.ram256 import Ram256
from my_computer.memory.wire import Wire


@pytest.fixture(params=[Ram64, Ram256], ids=["Ram64", "Ram256"])
def kind(request):
    return request.param


@pytest.fixture
def ram(kind):
    return Ram(kind)


def different_numbers(size):
    """A different number for every address (7 shares no factor with 256)."""
    return [(address * 7 + 3) % 256 for address in range(size)]


def interesting_addresses(ram):
    """First, last, single address bits, and both sides of block borders."""
    last = ram.size - 1
    chosen = {0, last}
    for bit in range(ram.bits):
        chosen |= {1 << bit, last - (1 << bit), (1 << bit) - 1}
    return sorted(chosen)


# ---------------- starting state ----------------

def test_starts_empty(ram):
    assert ram.read_all() == [0] * ram.size


@pytest.mark.parametrize("load, data", [(0, 255), (1, 0), (1, 255)])
def test_building_it_with_inputs_already_on_stores_nothing(kind, load, data):
    ram = Ram(kind)
    ram.load.set(load)
    set_number(ram.data, data)
    settle()
    assert ram.read_all() == [0] * ram.size


# ---------------- addressing ----------------

def test_every_address_is_separate(ram):
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    assert ram.read_all() == numbers


def test_order_of_writing_does_not_matter(ram):
    numbers = different_numbers(ram.size)
    addresses = list(range(ram.size))
    random.Random(5).shuffle(addresses)
    for address in addresses:
        ram.write(address, numbers[address])
    assert ram.read_all() == numbers


def test_each_address_can_hold_its_own_address(ram):
    ram.fill(range(ram.size))
    assert ram.read_all() == list(range(ram.size))


def test_a_write_reaches_only_its_own_address(ram):
    for address in interesting_addresses(ram):
        ram.write(address, 255)
        expected = [0] * ram.size
        expected[address] = 255
        assert ram.read_all() == expected, f"writing address {address}"
        ram.write(address, 0)


def test_every_address_bit_matters(ram):
    """Changing any one address bit must lead to a different byte."""
    ram.fill(different_numbers(ram.size))
    for address in interesting_addresses(ram):
        here = ram.read(address)
        for bit in range(ram.bits):
            assert ram.read(address ^ (1 << bit)) != here


def test_address_is_most_significant_bit_first(ram):
    top_only = ram.size // 2
    ram.write(top_only, 111)
    ram.write(1, 222)
    for wire in ram.address:
        wire.set(0)
    ram.address[0].set(1)
    settle()
    assert get_number(ram.out) == 111
    ram.address[0].set(0)
    ram.address[-1].set(1)
    settle()
    assert get_number(ram.out) == 222


def test_neighbours_across_block_borders(ram):
    for border in range(8, ram.size, 8):
        ram.write(border - 1, 0b01010101)
        ram.write(border, 0b10101010)
        assert ram.read(border - 1) == 0b01010101
        assert ram.read(border) == 0b10101010


# ---------------- data ----------------

def test_every_number_in_the_first_and_last_address(ram):
    for address in (0, ram.size - 1):
        for number in range(256):
            ram.write(address, number)
            assert ram.read(address) == number


def test_each_data_bit_is_separate_in_every_block(ram):
    for address in range(0, ram.size, 8):
        for bit in range(8):
            ram.write(address, 1 << bit)
            assert ram.read(address) == 1 << bit
            ram.write(address, 255 - (1 << bit))
            assert ram.read(address) == 255 - (1 << bit)


def test_data_is_most_significant_bit_first(ram):
    ram.write(9, 0b10000010)
    ram.point_at(9)
    assert tuple(wire.get() for wire in ram.out) == to_bits(0b10000010)


@pytest.mark.parametrize("even, odd", [(0x55, 0xAA), (0xAA, 0x55), (0, 255)])
def test_checkerboard_patterns(ram, even, odd):
    numbers = [odd if n % 2 else even for n in range(ram.size)]
    ram.fill(numbers)
    assert ram.read_all() == numbers


def test_everything_can_be_overwritten(ram):
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    opposite = [255 - number for number in numbers]
    ram.fill(opposite)
    assert ram.read_all() == opposite


def test_writing_the_same_number_again_changes_nothing(ram):
    ram.write(5, 77)
    ram.write(5, 77)
    assert ram.read(5) == 77


# ---------------- load ----------------

def test_nothing_is_stored_when_load_is_0(ram):
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    for address in interesting_addresses(ram):
        set_number(ram.address, address)
        set_number(ram.data, 255 - numbers[address])
        ram.cycle()
    assert ram.read_all() == numbers


def test_a_load_pulse_between_edges_stores_nothing(ram):
    ram.write(10, 50)
    ram.point_at(10)
    set_number(ram.data, 99)
    for _ in range(2):                  # once with the clock low, once high
        ram.load.set(1)
        settle()
        ram.load.set(0)
        settle()
        ram.clock.tick()
    assert ram.read(10) == 50


def test_values_survive_many_cycles(ram):
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    for i in range(50):
        set_number(ram.data, i)
        set_number(ram.address, i)
        ram.cycle()
    assert ram.read_all() == numbers


# ---------------- clock edges ----------------

def test_out_changes_on_the_rising_edge_only(ram):
    address = ram.size - 2
    ram.write(address, 10)
    ram.point_at(address)
    set_number(ram.data, 77)
    ram.load.set(1)
    settle()
    assert get_number(ram.out) == 10, "changed before the clock"
    ram.clock.tick()
    assert get_number(ram.out) == 77, "not stored on the rising edge"
    set_number(ram.data, 88)
    settle()
    assert get_number(ram.out) == 77, "changed while the clock was high"
    ram.clock.tick()
    assert get_number(ram.out) == 77, "changed on the falling edge"
    ram.clock.tick()
    assert get_number(ram.out) == 88, "next rising edge was missed"


def test_only_the_address_at_the_edge_is_written(ram):
    set_number(ram.data, 42)
    ram.load.set(1)
    for address in interesting_addresses(ram):      # clock low
        ram.point_at(address)
    ram.point_at(20)
    ram.clock.tick()
    for address in interesting_addresses(ram):      # clock high
        ram.point_at(address)
    ram.load.set(0)
    settle()
    expected = [0] * ram.size
    expected[20] = 42
    assert ram.read_all() == expected


def test_a_new_address_can_be_written_every_cycle(ram):
    ram.load.set(1)
    for address in range(ram.size):
        set_number(ram.address, address)
        set_number(ram.data, 255 - address)
        ram.cycle()
    ram.load.set(0)
    assert ram.read_all() == [255 - n for n in range(ram.size)]


# ---------------- reading ----------------

def test_reading_needs_no_clock(ram):
    ram.write(3, 30)
    ram.write(ram.size - 3, 60)
    recorder = Recorder(ram.clk)
    for _ in range(3):
        assert ram.read(3) == 30
        assert ram.read(ram.size - 3) == 60
    assert recorder.values == []


def test_reading_works_with_the_clock_high_too(ram):
    ram.write(3, 30)
    ram.write(40, 40)
    ram.clock.tick()
    assert ram.clk.get() == 1
    assert [ram.read(3), ram.read(40)] == [30, 40]


def test_reading_changes_nothing(ram):
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    assert ram.read_all() == ram.read_all() == numbers


def test_out_ignores_data_when_not_writing(ram):
    ram.write(7, 70)
    ram.point_at(7)
    for number in (0, 255, 85):
        set_number(ram.data, number)
        settle()
        assert get_number(ram.out) == 70


# ---------------- clear ----------------

@pytest.mark.parametrize("clock_high", [False, True])
def test_clear_empties_every_address_at_once(ram, clock_high):
    ram.fill([255] * ram.size)
    if clock_high:
        ram.clock.tick()
    ram.clr_bar.set(0)
    settle()
    assert ram.read_all() == [0] * ram.size
    ram.clr_bar.set(1)
    settle()
    assert ram.read_all() == [0] * ram.size, "values came back"


def test_writes_are_ignored_while_clear_is_held(ram):
    ram.clr_bar.set(0)
    for address in interesting_addresses(ram):
        ram.write(address, 255)
    assert ram.read_all() == [0] * ram.size
    ram.clr_bar.set(1)
    settle()
    assert ram.read_all() == [0] * ram.size


def test_works_normally_after_a_clear(ram):
    ram.fill([255] * ram.size)
    ram.clear()
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    assert ram.read_all() == numbers


def test_works_without_a_clear_wire(kind):
    ram = Ram(kind, with_clear=False)
    numbers = different_numbers(ram.size)
    ram.fill(numbers)
    assert ram.read_all() == numbers


# ---------------- several RAMs ----------------

def test_two_rams_on_one_clock_are_separate(kind):
    clk = Wire()
    first, second = Ram(kind, clk), Ram(kind, clk)
    for ram, number in ((first, 11), (second, 22)):
        set_number(ram.address, 9)
        set_number(ram.data, number)
        ram.load.set(1)
    first.cycle()                       # one clock drives both
    first.load.set(0)
    second.load.set(0)
    settle()
    assert (first.read(9), second.read(9)) == (11, 22)


def test_copying_from_one_ram_to_another(kind):
    clk = Wire()
    source, target = Ram(kind, clk), Ram(kind, clk)
    for address in range(16):
        source.write(address, address * 10)
    for address in range(16):
        target.write(address, source.read(address))
    assert [target.read(n) for n in range(16)] == [n * 10 for n in range(16)]


# ---------------- size ----------------

def test_it_is_built_from_exactly_as_much_memory_as_it_needs(kind):
    """The clock reaches every stored bit, so its connections show the size.

    More than expected means blocks that no address can reach.
    """
    per_byte = len(Ram(Ram8).clk.component_list) / 8
    ram = Ram(kind)
    assert len(ram.clk.component_list) / per_byte == ram.size


# ---------------- everything at once ----------------

@pytest.mark.parametrize("seed", range(4))
def test_random_steps_against_a_plain_list(ram, seed):
    rng = random.Random(seed)
    expected, address = [0] * ram.size, 0
    for step in range(1000):
        action = rng.random()
        if action < 0.003:
            ram.clear()
            expected = [0] * ram.size
        elif action < 0.5:
            address = rng.randrange(ram.size)
            ram.load.set(rng.randrange(2))
            set_number(ram.address, address)
            set_number(ram.data, rng.randrange(256))
            settle()
        else:
            ram.clock.tick()
            if ram.clock.current_state == 1 and ram.load.get() == 1:
                expected[address] = get_number(ram.data)
        assert get_number(ram.out) == expected[address], f"step {step}"
    ram.load.set(0)
    settle()
    assert ram.read_all() == expected
