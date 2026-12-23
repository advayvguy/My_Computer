from my_computer.gates.nand_gate import nand_gate

def and_gate(a, b):
    return nand_gate(nand_gate(a,b), 1)
