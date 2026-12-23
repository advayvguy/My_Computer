from my_computer.chips.mux8 import mux8

def mux4way8(a, b, c, d, sel0, sel1):
    return (
        mux8(
            mux8(a, b, sel0),
            mux8(c, d, sel0),
            sel1
        )
    )