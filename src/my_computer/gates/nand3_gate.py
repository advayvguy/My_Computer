from my_computer.gates.and_gate import and_gate
from my_computer.gates.nand_gate import nand_gate

def nand3_gate(a, b, c):
    return nand_gate(and_gate(a, b), c)