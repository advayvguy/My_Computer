from my_computer.chips.mux import mux
from my_computer.memory.gates import And, Gate, Not
from my_computer.memory.wire import Wire
from my_computer.arithmetic.add8 import add8
from my_computer.arithmetic.inc8 import inc8


class Mux(Gate):
    def __init__(self, a, b, select, out):
        super().__init__(mux, [a, b, select], out)

class Mux8:
    def __init__(self, a, b, select, out):
        for i in range(8):
            Mux(a[i], b[i], select, out[i])

class Mux4Way8:
    def __init__(self, options, address, out):
        first = tuple(Wire() for _ in range(8))
        second = tuple(Wire() for _ in range(8))

        Mux8(options[0], options[1], address[1], first)
        Mux8(options[2], options[3], address[1], second)
        Mux8(first, second, address[0], out)

class Mux8Way8:
    def __init__(self, options, address, out):
        first = tuple(Wire() for _ in range(8))
        second = tuple(Wire() for _ in range(8))

        Mux4Way8(options[0:4], address[1:3], first)
        Mux4Way8(options[4:8], address[1:3], second)
        Mux8(first, second, address[0], out)

class DMux:
    def __init__(self, i, select, a, b):
        not_select = Wire()

        Not(select, not_select)
        And(i, not_select, a)
        And(i, select, b)

class DMux4Way:
    def __init__(self, i, address, outputs):
        first = Wire()
        second = Wire()

        DMux(i, address[0], first, second)
        DMux(first, address[1], outputs[0], outputs[1])
        DMux(second, address[1], outputs[2], outputs[3])

class DMux8Way:
    def __init__(self, i, address, outputs):
        first = Wire()
        second = Wire()

        DMux(i, address[0], first, second)
        DMux4Way(first, address[1:3], outputs[0:4])
        DMux4Way(second, address[1:3], outputs[4:8])

#out = a + 1, 255 goes back to 0
class Inc8(Gate):
    def __init__(self, a, out):
        super().__init__(inc8, a, out)

    def update(self):
        values = tuple(wire.get() for wire in self.inputs)
        for wire, value in zip(self.out, self.function(values)):
            wire.set(int(value))

#out = a + b, a, b and out are tuples of 8 wires
class Add8(Gate):
    def __init__(self, a, b, out, carry_out):
        self.carry_out = carry_out
        super().__init__(add8, a + b, out)

    def update(self):
        values = tuple(wire.get() for wire in self.inputs)
        result, carry = self.function(values[0:8], values[8:16])
        for wire, value in zip(self.out, result):
            wire.set(int(value))
        self.carry_out.set(int(carry))