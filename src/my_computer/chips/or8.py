from my_computer.gates.or_gate import or_gate

def or8(t1, t2):
    return (
        or_gate(t1[0],t2[0]),
        or_gate(t1[1],t2[1]),
        or_gate(t1[2],t2[2]),
        or_gate(t1[3],t2[3]),
        or_gate(t1[4],t2[4]),
        or_gate(t1[5],t2[5]),
        or_gate(t1[6],t2[6]),
        or_gate(t1[7],t2[7]),
    )