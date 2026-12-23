import pytest

from my_computer.gates.and_gate import and_gate
from my_computer.gates.or_gate import or_gate
from my_computer.gates.not_gate import not_gate
from my_computer.gates.nand_gate import nand_gate
from my_computer.gates.nor_gate import nor_gate
from my_computer.gates.xor_gate import xor_gate


def test_and():
    assert and_gate(0, 0) == 0
    assert and_gate(0, 1) == 0
    assert and_gate(1, 0) == 0
    assert and_gate(1, 1) == 1


def test_or():
    assert or_gate(0, 0) == 0
    assert or_gate(0, 1) == 1
    assert or_gate(1, 0) == 1
    assert or_gate(1, 1) == 1


def test_not():
    assert not_gate(0) == 1
    assert not_gate(1) == 0


def test_nand():
    assert nand_gate(0, 0) == 1
    assert nand_gate(0, 1) == 1
    assert nand_gate(1, 0) == 1
    assert nand_gate(1, 1) == 0


def test_nor():
    assert nor_gate(0, 0) == 1
    assert nor_gate(0, 1) == 0
    assert nor_gate(1, 0) == 0
    assert nor_gate(1, 1) == 0


def test_xor():
    assert xor_gate(0, 0) == 0
    assert xor_gate(0, 1) == 1
    assert xor_gate(1, 0) == 1
    assert xor_gate(1, 1) == 0
