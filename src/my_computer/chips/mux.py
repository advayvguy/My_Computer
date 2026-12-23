from my_computer.gates.and_gate import and_gate
from my_computer.gates.or_gate import or_gate
from my_computer.gates.not_gate import not_gate


def mux(a, b, select):
    return or_gate(
        and_gate(a, not_gate(select)),
        and_gate(b, select)
    )