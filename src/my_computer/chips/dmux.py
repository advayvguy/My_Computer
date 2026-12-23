from my_computer.gates.and_gate import and_gate
from my_computer.gates.not_gate import not_gate

def dmux(i, select):
    return (and_gate(not_gate(select), i), and_gate(select, i))