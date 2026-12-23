from my_computer.gates.not_gate import not_gate
from my_computer.gates.and_gate import and_gate
from my_computer.gates.or_gate import or_gate


def xor_gate(a, b):
    return or_gate(
        and_gate(not_gate(a), b),
        and_gate(a, not_gate(b))
    )