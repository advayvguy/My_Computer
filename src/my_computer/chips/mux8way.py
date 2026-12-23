from my_computer.chips.mux import mux

def mux4way(a, b, c, d, sel0, sel1):
    return (
        mux(
            mux(a, b, sel0),
            mux(c, d, sel0),
            sel1
        )
    )

def mux8way(a, b, c, d, e, f, g, h, sel0, sel1, sel2):
    return mux(
        mux4way(a, b, c, d, sel0, sel1),
        mux4way(e, f, g, h, sel0, sel1),
        sel2
    )