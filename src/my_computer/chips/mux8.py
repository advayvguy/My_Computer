from my_computer.chips.mux import mux

def mux8(t1, t2, select):
    return (
        mux(t1[0], t2[0], select),
        mux(t1[1], t2[1], select),
        mux(t1[2], t2[2], select),
        mux(t1[3], t2[3], select),
        mux(t1[4], t2[4], select),
        mux(t1[5], t2[5], select),
        mux(t1[6], t2[6], select),
        mux(t1[7], t2[7], select)
    )