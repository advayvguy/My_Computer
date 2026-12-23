from my_computer.gates.nand_gate import nand_gate
from my_computer.gates.not_gate import not_gate

def or_gate(a, b):
    return nand_gate(not_gate(a), not_gate(b))