from itertools import product

import pytest
from memory_helpers import settle

from my_computer.memory.gates import And, Nand, Nand3, Nor, Not, Or, Xor
from my_computer.memory.wire import Wire

# outputs in counting order of the inputs: 00, 01, 10, 11
TRUTH_TABLES = [
    (Not, 1, (1, 0)),
    (Nand, 2, (1, 1, 1, 0)),
    (And, 2, (0, 0, 0, 1)),
    (Or, 2, (0, 1, 1, 1)),
    (Nor, 2, (1, 0, 0, 0)),
    (Xor, 2, (0, 1, 1, 0)),
    (Nand3, 3, (1, 1, 1, 1, 1, 1, 1, 0)),
]
every_gate = pytest.mark.parametrize("gate, size, table", TRUTH_TABLES)


@every_gate
def test_output_is_right_as_soon_as_it_is_created(gate, size, table):
    for inputs, expected in zip(product((0, 1), repeat=size), table):
        out = Wire()
        gate(*[Wire(value) for value in inputs], out)
        assert out.get() == expected
        settle()


@every_gate
def test_every_change_from_any_inputs_to_any_others(gate, size, table):
    answers = dict(zip(product((0, 1), repeat=size), table))
    wires, out = [Wire() for _ in range(size)], Wire()
    gate(*wires, out)
    for before, after in product(answers, repeat=2):
        for inputs in (before, after):
            for wire, value in zip(wires, inputs):
                wire.set(value)
            settle()
            assert out.get() == answers[inputs]


@every_gate
def test_output_is_a_plain_0_or_1(gate, size, table):
    out = Wire()
    gate(*[Wire() for _ in range(size)], out)
    assert type(out.get()) is int


@every_gate
def test_inputs_are_not_changed(gate, size, table):
    for inputs in product((0, 1), repeat=size):
        wires = [Wire(value) for value in inputs]
        gate(*wires, Wire())
        assert tuple(wire.get() for wire in wires) == inputs


def test_both_inputs_can_be_the_same_wire():
    a, out = Wire(), Wire()
    Nand(a, a, out)
    for value in (0, 1, 0):
        a.set(value)
        settle()
        assert out.get() == 1 - value


def test_a_change_travels_down_a_chain():
    wires = [Wire() for _ in range(11)]
    for i in range(10):
        Not(wires[i], wires[i + 1])
    settle()
    for value in (1, 0, 1):
        wires[0].set(value)
        settle()
        assert [w.get() for w in wires] == [(value + i) % 2 for i in range(11)]


def test_a_chain_built_backwards_still_settles():
    a, b, middle, d, out = Wire(), Wire(), Wire(), Wire(), Wire()
    Nand(middle, d, out)
    Nand(a, b, middle)
    for va, vb, vd in product((0, 1), repeat=3):
        a.set(va)
        b.set(vb)
        d.set(vd)
        settle()
        assert out.get() == 1 - ((1 - (va & vb)) & vd)
