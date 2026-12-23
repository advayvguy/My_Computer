from my_computer.memory.chips import DMux8Way
from my_computer.memory.chips import Mux8Way8
from my_computer.memory.wire import Wire
from my_computer.memory.register8 import Register8

class Ram8:
    def __init__(self, load, data, address, clk, out, clr_bar=None):
        d = tuple(Wire() for i in range(8))
        m = tuple(tuple(Wire() for j in range(8)) for i in range(8))

        #dmux - i, address, outputs
        #mux - self, options, address, out
        self.dmux = DMux8Way(load, address, d)
        self.mux = Mux8Way8(m, address, out)

        #we make the register connections
        #register 8 - self, load, data, clk, q, q_bar, clr_bar=None
        self.registers = tuple(Register8(d[i], data, clk, m[i], tuple(Wire() for j in range(8)), clr_bar) for i in range(8))