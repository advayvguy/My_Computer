from my_computer.arithmetic.full_adder import full_adder

#in our convention, s0 is the most significant

def add8(a, b, carry_in=0):
    s7, c7 = full_adder(a[7], b[7], carry_in)
    s6, c6 = full_adder(a[6], b[6], c7)
    s5, c5 = full_adder(a[5], b[5], c6)
    s4, c4 = full_adder(a[4], b[4], c5)
    s3, c3 = full_adder(a[3], b[3], c4)
    s2, c2 = full_adder(a[2], b[2], c3)
    s1, c1 = full_adder(a[1], b[1], c2)
    s0, c_out = full_adder(a[0], b[0], c1)
    s_out = (s0, s1, s2, s3, s4, s5, s6, s7)
    return s_out, c_out
