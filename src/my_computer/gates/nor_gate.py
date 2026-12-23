from my_computer.gates.or_gate import or_gate
from my_computer.gates.not_gate import not_gate

def nor_gate(a, b):
    return not_gate(or_gate(a, b))