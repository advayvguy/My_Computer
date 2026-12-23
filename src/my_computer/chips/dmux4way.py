from my_computer.gates.and_gate import and_gate
from my_computer.gates.not_gate import not_gate

def dmux4way(i, sel0, sel1):
    return (
        and_gate(i, and_gate(not_gate(sel0), not_gate(sel1))),
        and_gate(i, and_gate(sel0, not_gate(sel1))),
        and_gate(i, and_gate(not_gate(sel0), sel1)),
        and_gate(i, and_gate(sel0, sel1))
    )
