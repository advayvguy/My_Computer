'''
alu design ->
input parametets- a, b, opcode
output- out, zero flag, negative flag, carry flag, overflow flag
8 operations and 4 flags
'''
from my_computer.arithmetic.add8 import add8
from my_computer.arithmetic.sub8 import sub8

from my_computer.chips.and8 import and8
from my_computer.chips.or8 import or8
from my_computer.chips.xor8 import xor8
from my_computer.chips.not8 import not8

from my_computer.chips.or8way import or8way
from my_computer.chips.mux8way8 import mux8way8
from my_computer.chips.mux8way import mux8way

from my_computer.gates.and_gate import and_gate
from my_computer.gates.or_gate import or_gate
from my_computer.gates.not_gate import not_gate

def shift_right(a):
    b = (0, a[0], a[1], a[2], a[3], a[4], a[5], a[6])
    return b, a[7]


def alu8(a, b, op):
    #op = 000 -> add
    output_0, carry_0 = add8(a, b)
    
    #op = 001 -> subtract
    output_1, carry_1 = sub8(a, b)

    #op = 010 -> and
    output_2 = and8(a, b)

    #op = 011 -> or
    output_3 = or8(a, b)

    #op = 100 -> xor 
    output_4 = xor8(a, b)

    #op = 101 -> not 
    output_5 = not8(a)

    #op = 110 -> shift left 
    output_6, carry_6 = add8(a, a)

    #op = 111 -> shift right
    output_7, carry_7 = shift_right(a)

    output = mux8way8(
        output_0,
        output_1,
        output_2,
        output_3,
        output_4,
        output_5,
        output_6,
        output_7,
        op[2],
        op[1],
        op[0]
    )

    #flags
    
    #zero
    Z = not_gate(or8way(output))

    #sign
    S = output[0]

    #carry 
    C = mux8way(
        carry_0,
        carry_1,
        0,
        0,
        0,
        0,
        carry_6,
        carry_7,
        op[2],
        op[1],
        op[0]
    )

    #overflow
    #overflow for addition
    t1 = not_gate(or_gate(a[0], b[0]))
    t2 = and_gate(a[0], b[0])
    o1 = or_gate(and_gate(t1, output[0]), and_gate(t2, not_gate(output[0])))

    #overflow for subtraction
    t3 = not_gate(or_gate(b[0], output[0]))
    t4 = and_gate(b[0], output[0])
    o2 = or_gate(and_gate(a[0], t3), and_gate(not_gate(a[0]), t4))

    V = mux8way(
        o1, 
        o2,
        0,
        0,
        0,
        0,
        0,
        0,
        op[2],
        op[1],
        op[0]
    )

    return output, Z, S, C, V
    