from my_computer.chips.mux import mux
from my_computer.chips.dmux import dmux
from my_computer.chips.not8 import not8
from my_computer.chips.or8 import or8
from my_computer.chips.and8 import and8
from my_computer.chips.mux8 import mux8

def test_mux_truth_table():
    # Select = 0 -> output A
    assert mux(0, 0, 0) == 0
    assert mux(0, 1, 0) == 0
    assert mux(1, 0, 0) == 1
    assert mux(1, 1, 0) == 1

    # Select = 1 -> output B
    assert mux(0, 0, 1) == 0
    assert mux(0, 1, 1) == 1
    assert mux(1, 0, 1) == 0
    assert mux(1, 1, 1) == 1

def test_dmux_truth_table():
    # Select = 0 -> input goes to output A
    assert dmux(0, 0) == (0, 0)
    assert dmux(1, 0) == (1, 0)

    # Select = 1 -> input goes to output B
    assert dmux(0, 1) == (0, 0)
    assert dmux(1, 1) == (0, 1)

def test_not8():
    assert not8((0, 0, 0, 0, 0, 0, 0, 0)) == (1, 1, 1, 1, 1, 1, 1, 1)

    assert not8((1, 1, 1, 1, 1, 1, 1, 1)) == (0, 0, 0, 0, 0, 0, 0, 0)

    assert not8((0, 1, 0, 1, 1, 0, 1, 0)) == (1, 0, 1, 0, 0, 1, 0, 1)


def test_or8():
    assert or8((0, 0, 0, 0, 0, 0, 0, 0),
               (0, 0, 0, 0, 0, 0, 0, 0)) == (0, 0, 0, 0, 0, 0, 0, 0)

    assert or8((1, 1, 1, 1, 1, 1, 1, 1),
               (0, 0, 0, 0, 0, 0, 0, 0)) == (1, 1, 1, 1, 1, 1, 1, 1)

    assert or8((0, 1, 0, 1, 0, 1, 0, 1),
               (1, 0, 1, 0, 1, 0, 1, 0)) == (1, 1, 1, 1, 1, 1, 1, 1)

    assert or8((0, 0, 1, 1, 0, 0, 1, 1),
               (0, 1, 0, 1, 0, 1, 0, 1)) == (0, 1, 1, 1, 0, 1, 1, 1)


def test_and8():
    assert and8((0, 0, 0, 0, 0, 0, 0, 0),
                (0, 0, 0, 0, 0, 0, 0, 0)) == (0, 0, 0, 0, 0, 0, 0, 0)

    assert and8((1, 1, 1, 1, 1, 1, 1, 1),
                (1, 1, 1, 1, 1, 1, 1, 1)) == (1, 1, 1, 1, 1, 1, 1, 1)

    assert and8((1, 0, 1, 0, 1, 0, 1, 0),
                (1, 1, 0, 0, 1, 1, 0, 0)) == (1, 0, 0, 0, 1, 0, 0, 0)

    assert and8((0, 1, 0, 1, 0, 1, 0, 1),
                (1, 0, 1, 0, 1, 0, 1, 0)) == (0, 0, 0, 0, 0, 0, 0, 0)

def test_mux8():
    a = (0, 1, 0, 1, 1, 0, 1, 0)
    b = (1, 0, 1, 0, 0, 1, 0, 1)

    # Select = 0 -> output A
    assert mux8(a, b, 0) == a

    # Select = 1 -> output B
    assert mux8(a, b, 1) == b

from my_computer.chips.or8way import or8way


def test_or8way():
    assert or8way((0, 0, 0, 0, 0, 0, 0, 0)) == 0
    assert or8way((1, 0, 0, 0, 0, 0, 0, 0)) == 1
    assert or8way((0, 1, 0, 0, 0, 0, 0, 0)) == 1
    assert or8way((0, 0, 0, 0, 0, 0, 0, 1)) == 1
    assert or8way((1, 1, 1, 1, 1, 1, 1, 1)) == 1
    assert or8way((0, 0, 1, 0, 0, 0, 1, 0)) == 1

from my_computer.chips.mux4way8 import mux4way8


def test_mux4way8():
    a = (0, 0, 0, 0, 0, 0, 0, 0)
    b = (1, 1, 1, 1, 1, 1, 1, 1)
    c = (0, 1, 0, 1, 0, 1, 0, 1)
    d = (1, 0, 1, 0, 1, 0, 1, 0)

    assert mux4way8(a, b, c, d, 0, 0) == a
    assert mux4way8(a, b, c, d, 1, 0) == b
    assert mux4way8(a, b, c, d, 0, 1) == c
    assert mux4way8(a, b, c, d, 1, 1) == d

from my_computer.chips.mux8way8 import mux8way8


def test_mux8way8():
    a = (0, 0, 0, 0, 0, 0, 0, 0)
    b = (1, 1, 1, 1, 1, 1, 1, 1)
    c = (0, 1, 0, 1, 0, 1, 0, 1)
    d = (1, 0, 1, 0, 1, 0, 1, 0)
    e = (0, 0, 1, 1, 0, 0, 1, 1)
    f = (1, 1, 0, 0, 1, 1, 0, 0)
    g = (0, 1, 1, 0, 0, 1, 1, 0)
    h = (1, 0, 0, 1, 1, 0, 0, 1)

    assert mux8way8(a, b, c, d, e, f, g, h, 0, 0, 0) == a
    assert mux8way8(a, b, c, d, e, f, g, h, 1, 0, 0) == b
    assert mux8way8(a, b, c, d, e, f, g, h, 0, 1, 0) == c
    assert mux8way8(a, b, c, d, e, f, g, h, 1, 1, 0) == d
    assert mux8way8(a, b, c, d, e, f, g, h, 0, 0, 1) == e
    assert mux8way8(a, b, c, d, e, f, g, h, 1, 0, 1) == f
    assert mux8way8(a, b, c, d, e, f, g, h, 0, 1, 1) == g
    assert mux8way8(a, b, c, d, e, f, g, h, 1, 1, 1) == h

from my_computer.chips.dmux4way import dmux4way


def test_dmux4way():
    assert dmux4way(0, 0, 0) == (0, 0, 0, 0)
    assert dmux4way(1, 0, 0) == (1, 0, 0, 0)
    assert dmux4way(1, 1, 0) == (0, 1, 0, 0)
    assert dmux4way(1, 0, 1) == (0, 0, 1, 0)
    assert dmux4way(1, 1, 1) == (0, 0, 0, 1)

from my_computer.chips.dmux8way import dmux8way


def test_dmux8way():
    assert dmux8way(0, 0, 0, 0) == (0, 0, 0, 0, 0, 0, 0, 0)

    assert dmux8way(1, 0, 0, 0) == (1, 0, 0, 0, 0, 0, 0, 0)
    assert dmux8way(1, 1, 0, 0) == (0, 1, 0, 0, 0, 0, 0, 0)
    assert dmux8way(1, 0, 1, 0) == (0, 0, 1, 0, 0, 0, 0, 0)
    assert dmux8way(1, 1, 1, 0) == (0, 0, 0, 1, 0, 0, 0, 0)
    assert dmux8way(1, 0, 0, 1) == (0, 0, 0, 0, 1, 0, 0, 0)
    assert dmux8way(1, 1, 0, 1) == (0, 0, 0, 0, 0, 1, 0, 0)
    assert dmux8way(1, 0, 1, 1) == (0, 0, 0, 0, 0, 0, 1, 0)
    assert dmux8way(1, 1, 1, 1) == (0, 0, 0, 0, 0, 0, 0, 1)

from my_computer.chips.mux8way import mux8way


def test_mux8way():
    # Select each input individually
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 0) == 0
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 0) == 1
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 0) == 0
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 0) == 1
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 0, 0, 1) == 0
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 1, 0, 1) == 1
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 0, 1, 1) == 0
    assert mux8way(0, 1, 0, 1, 0, 1, 0, 1, 1, 1, 1) == 1