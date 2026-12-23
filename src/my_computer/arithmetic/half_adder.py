from my_computer.gates.xor_gate import xor_gate
from my_computer.gates.and_gate import and_gate

def half_adder(a, b):
    sum = xor_gate(a, b)
    carry = and_gate(a, b)

    return (sum, carry)