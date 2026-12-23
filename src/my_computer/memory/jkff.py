from my_computer.memory.dff import DFF
from my_computer.memory.gates import And, Not, Or
from my_computer.memory.wire import Wire

class JKFF:
    def __init__(self, j, k, clk, q, q_bar, clr_bar=None):
        #we define some other wires
        k_bar = Wire()
        top = Wire()
        bottom = Wire()
        d = Wire()

        Not(k, k_bar)
        And(q_bar, j, top)
        And(q, k_bar, bottom)
        Or(top, bottom, d)

        DFF(d, clk, q, q_bar, clr_bar)