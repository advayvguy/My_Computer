import random

import pytest
from memory_helpers import get_number, make_wires, set_number, settle, to_bits

from my_computer.memory.clock import Clock
from my_computer.memory.program_counter import ProgramCounter
from my_computer.memory.rom import Rom8, Rom64, Rom256

EMPTY = (0,) * 16
ADDRESS_BITS = {Rom8: 3, Rom64: 6, Rom256: 8}


class Rom:
    """A ROM of any size with all its wires."""

    def __init__(self, kind, program):
        self.size = 2 ** ADDRESS_BITS[kind]
        self.address = make_wires(ADDRESS_BITS[kind])
        self.out = make_wires(16)
        self.rom = kind(program, self.address, self.out)
        settle()

    @property
    def instruction(self):
        return tuple(wire.get() for wire in self.out)

    def read(self, address):
        set_number(self.address, address)
        settle()
        return self.instruction

    def read_all(self):
        return tuple(self.read(address) for address in range(self.size))


def random_program(length, seed=1):
    rng = random.Random(seed)
    return tuple(to_bits(rng.randrange(2 ** 16), 16) for _ in range(length))


@pytest.fixture(params=[Rom8, Rom64, Rom256],
                ids=["Rom8", "Rom64", "Rom256"])
def kind(request):
    return request.param


@pytest.fixture
def size(kind):
    return 2 ** ADDRESS_BITS[kind]


# ---------------- reading, on every size ----------------

def test_shows_the_first_instruction_as_soon_as_it_is_built(kind, size):
    program = random_program(size)
    assert Rom(kind, program).instruction == program[0]


@pytest.mark.parametrize("seed", range(3))
def test_every_address_gives_its_own_instruction(kind, size, seed):
    program = random_program(size, seed)
    assert Rom(kind, program).read_all() == program


def test_each_address_can_hold_its_own_address(kind, size):
    program = tuple(to_bits(address, 16) for address in range(size))
    rom = Rom(kind, program)
    for address in range(size):
        rom.read(address)
        assert get_number(rom.out) == address


def test_random_jumps_between_addresses(kind, size):
    program, rng = random_program(size), random.Random(2)
    rom = Rom(kind, program)
    for _ in range(500):
        address = rng.randrange(size)
        assert rom.read(address) == program[address]


def test_each_of_the_16_bits_is_separate(kind, size):
    """One 1 in each instruction, moving along. Finds swapped halves."""
    program = tuple(to_bits(1 << (n % 16), 16) for n in range(size))
    assert Rom(kind, program).read_all() == program


@pytest.mark.parametrize("number", [0x0000, 0xFFFF, 0xFF00, 0x00FF, 0xAAAA])
def test_the_same_pattern_everywhere(kind, size, number):
    program = (to_bits(number, 16),) * size
    assert Rom(kind, program).read_all() == program


def test_a_single_different_instruction_is_seen_only_at_its_address(kind, size):
    for special in {0, 1, size // 2 - 1, size // 2, size - 1}:
        program = [EMPTY] * size
        program[special] = (1,) * 16
        assert Rom(kind, tuple(program)).read_all() == tuple(program)


def test_address_is_most_significant_bit_first(kind, size):
    program = random_program(size)
    rom = Rom(kind, program)
    rom.read(0)
    rom.address[0].set(1)
    settle()
    assert rom.instruction == program[size // 2]
    rom.address[0].set(0)
    rom.address[-1].set(1)
    settle()
    assert rom.instruction == program[1]


def test_reading_never_changes_the_program(kind, size):
    program = random_program(size)
    rom = Rom(kind, program)
    assert rom.read_all() == rom.read_all() == program


def test_two_roms_are_separate(kind, size):
    first = Rom(kind, random_program(size, seed=1))
    second = Rom(kind, random_program(size, seed=2))
    assert first.read_all() == random_program(size, seed=1)
    assert second.read_all() == random_program(size, seed=2)


# ---------------- length of the program, on Rom256 ----------------

@pytest.mark.parametrize(
    "length", [0, 1, 7, 8, 9, 15, 63, 64, 65, 128, 255, 256])
def test_unused_addresses_are_all_zeros(length):
    program = random_program(length)
    expected = program + (EMPTY,) * (256 - length)
    assert Rom(Rom256, program).read_all() == expected


@pytest.mark.parametrize("length", [257, 300, 1000])
def test_a_program_that_is_too_long_is_refused(length):
    with pytest.raises(ValueError):
        Rom(Rom256, random_program(length))


def test_a_list_works_as_well_as_a_tuple():
    program = random_program(10)
    assert Rom(Rom256, list(program)).read_all()[:10] == program


def test_changing_the_list_afterwards_does_not_change_the_rom():
    program = list(random_program(10))
    original = tuple(program)
    rom = Rom(Rom256, program)
    program[3] = (1,) * 16
    program.clear()
    assert rom.read_all()[:10] == original


# ---------------- connected to the program counter ----------------

class Computer:
    """A program counter whose output is the ROM's address."""

    def __init__(self, program):
        self.data, self.address = make_wires(8), make_wires(8)
        self.load, self.inc, self.reset, clk = make_wires(4)
        self.out = make_wires(16)
        self.clock = Clock([clk])
        ProgramCounter(self.data, self.load, self.inc, self.reset, clk,
                       self.address)
        Rom256(program, self.address, self.out)
        self.inc.set(1)
        settle()

    @property
    def instruction(self):
        return tuple(wire.get() for wire in self.out)

    def cycle(self):
        self.clock.tick()
        self.clock.tick()


def test_program_counter_steps_through_the_whole_rom_and_wraps():
    program = random_program(256)
    computer = Computer(program)
    for cycle in range(300):
        assert computer.instruction == program[cycle % 256]
        computer.cycle()


def test_new_instruction_appears_on_the_rising_edge():
    program = random_program(4)
    computer = Computer(program)
    computer.clock.tick()
    assert computer.instruction == program[1]
    computer.clock.tick()
    assert computer.instruction == program[1]


def test_jumping_shows_the_instruction_at_the_new_address():
    program = random_program(256)
    computer = Computer(program)
    for address in (200, 3, 64, 63, 255, 0):
        set_number(computer.data, address)
        computer.load.set(1)
        computer.cycle()
        assert computer.instruction == program[address]
        computer.load.set(0)
        computer.cycle()
        assert computer.instruction == program[(address + 1) % 256]


def test_reset_shows_the_first_instruction():
    program = random_program(20)
    computer = Computer(program)
    for _ in range(7):
        computer.cycle()
    computer.reset.set(1)
    settle()
    assert computer.instruction == program[0]
