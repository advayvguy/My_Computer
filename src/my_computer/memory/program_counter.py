#program counter
#reset -> out = 0
#inc -> out = out + 1
#load -> out = data

from my_computer.memory.wire import Wire
from my_computer.memory.register8 import Register8
from my_computer.memory.chips import Inc8
from my_computer.memory.chips import Mux8
from my_computer.memory.gates import Or, Not

class ProgramCounter:
    def __init__(self, data, load, inc, reset, clk, out):
        #lets make the wires first
        i = tuple(Wire() for i in range(8))
        d = tuple(Wire() for i in range(8))
        l = Wire()
        reset_bar = Wire()
        self.Not = Not(reset, reset_bar)

        #self, load, data, clk, q, q_bar, clr_bar=None
        self.or_gate = Or(load, inc, l)
        self.register = Register8(l, d, clk, out, tuple(Wire() for i in range(8)), reset_bar)
        self.inc8 = Inc8(out, i)
        self.mux = Mux8(i, data, load, d)