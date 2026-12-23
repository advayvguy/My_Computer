from my_computer.gates.or_gate import or_gate

def or8way(t):
    return or_gate(t[0], or_gate(t[1], or_gate(t[2], or_gate(t[3], or_gate(t[4], or_gate(t[5], or_gate(t[6], t[7])))))))