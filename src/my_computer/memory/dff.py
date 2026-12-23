from my_computer.memory.gates import Nand, Nand3
from my_computer.memory.wire import Wire

#D latch and D flip flop
class DLatch:
    def __init__(self, d, enable, q, q_bar, clr_bar):
        set_bar = Wire(1)
        reset_bar = Wire(1)
        q.set(0)
        q_bar.set(1)

        Nand3(d, enable, clr_bar, set_bar)
        Nand(set_bar, enable, reset_bar)
        Nand(set_bar, q_bar, q)
        Nand3(reset_bar, q, clr_bar, q_bar)


class DFF:
    def __init__(self, d, clk, q, q_bar, clr_bar=None):
        if clr_bar is None:
            clr_bar = Wire(1)
        clk_bar = Wire(1)
        middle = Wire()
        middle_bar = Wire()

        Nand(clk, clk, clk_bar)
        DLatch(d, clk_bar, middle, middle_bar, clr_bar)
        DLatch(middle, clk, q, q_bar, clr_bar)