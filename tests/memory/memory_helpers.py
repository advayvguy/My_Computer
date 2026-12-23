"""Small helpers shared by the memory tests. Most significant bit first."""

from my_computer.memory.event_queue import event_queue
from my_computer.memory.wire import Wire


def make_wires(count):
    return tuple(Wire() for _ in range(count))


def to_bits(number, width=8):
    return tuple((number >> i) & 1 for i in range(width - 1, -1, -1))


def set_number(wires, number):
    """Put a number on a group of wires. Does not settle."""
    for wire, bit in zip(wires, to_bits(number, len(wires))):
        wire.set(bit)


def get_number(wires):
    number = 0
    for wire in wires:
        number = number * 2 + wire.get()
    return number


def settle():
    event_queue.settle()


class Recorder:
    """Connects to a wire and remembers every value it changes to."""

    def __init__(self, wire):
        self.wire = wire
        self.values = []
        wire.connect(self)

    def update(self):
        self.values.append(self.wire.get())
