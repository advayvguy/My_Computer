from my_computer.gates.not_gate import not_gate

def not8(i):
    return (
        not_gate(i[0]),
        not_gate(i[1]),
        not_gate(i[2]),
        not_gate(i[3]),
        not_gate(i[4]),
        not_gate(i[5]),
        not_gate(i[6]),
        not_gate(i[7])
    )