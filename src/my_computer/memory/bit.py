from my_computer.memory.dff import DFF
from my_computer.memory.chips import Mux
from my_computer.memory.wire import Wire

class Bit:
    def __init__(self, load, data, clk, q, q_bar, clr_bar=None):
        d = Wire()
        self.mux = Mux(q, data, load, d)
        self.dff = DFF(d, clk, q, q_bar, clr_bar)
