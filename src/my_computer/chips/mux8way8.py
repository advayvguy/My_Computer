from my_computer.chips.mux4way8 import mux4way8
from my_computer.chips.mux8 import mux8

def mux8way8(a, b, c, d, e, f, g, h, sel0, sel1, sel2):
    return mux8(
        mux4way8(a, b, c, d, sel0, sel1),
        mux4way8(e, f, g, h, sel0, sel1),
        sel2
    )
