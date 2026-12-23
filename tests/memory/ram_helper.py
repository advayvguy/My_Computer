"""A RAM of any size with all its wires, shared by the RAM tests."""

from memory_helpers import get_number, make_wires, set_number, settle

from my_computer.memory.clock import Clock
from my_computer.memory.ram8 import Ram8
from my_computer.memory.ram64 import Ram64
from my_computer.memory.ram256 import Ram256
from my_computer.memory.wire import Wire

ADDRESS_BITS = {Ram8: 3, Ram64: 6, Ram256: 8}


class Ram:
    """A RAM with all its wires, and simple ways to use it."""

    def __init__(self, kind, clk=None, with_clear=True, data=None, out=None):
        self.bits = ADDRESS_BITS[kind]
        self.size = 2 ** self.bits
        self.clk = clk or Wire()
        self.load = Wire()
        self.clr_bar = Wire(1) if with_clear else None
        self.data = data or make_wires(8)
        self.address = make_wires(self.bits)
        self.out = out or make_wires(8)
        self.clock = Clock([self.clk])
        kind(self.load, self.data, self.address, self.clk, self.out,
             self.clr_bar)
        settle()

    def point_at(self, address):
        set_number(self.address, address)
        settle()

    def cycle(self):
        self.clock.tick()
        self.clock.tick()

    def write(self, address, number):
        set_number(self.address, address)
        set_number(self.data, number)
        self.load.set(1)
        self.cycle()
        self.load.set(0)
        settle()

    def read(self, address):
        self.point_at(address)
        return get_number(self.out)

    def read_all(self):
        return [self.read(address) for address in range(self.size)]

    def fill(self, numbers):
        for address, number in enumerate(numbers):
            self.write(address, number)

    def clear(self):
        self.clr_bar.set(0)
        settle()
        self.clr_bar.set(1)
        settle()
