from my_computer.arithmetic.half_adder import half_adder
from my_computer.gates.or_gate import or_gate

def full_adder(a, b, carry_in):
    s_int, c_int1 = half_adder(a, b)
    s_out, c_int2 = half_adder(s_int, carry_in)
    c_out = or_gate(c_int1, c_int2)
    return s_out, c_out 