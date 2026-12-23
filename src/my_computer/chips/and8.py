from my_computer.gates.and_gate import and_gate

def and8(t1, t2):
    return (
        and_gate(t1[0], t2[0]),
        and_gate(t1[1], t2[1]),
        and_gate(t1[2], t2[2]),
        and_gate(t1[3], t2[3]),
        and_gate(t1[4], t2[4]),
        and_gate(t1[5], t2[5]),
        and_gate(t1[6], t2[6]),
        and_gate(t1[7], t2[7])
    )