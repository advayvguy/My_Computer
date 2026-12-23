
import pytest

from my_computer.arithmetic.alu8 import alu8


# --------------------------------------------------
# Helpers
# --------------------------------------------------

def to_bits(value):
    """Convert an integer into an 8-bit MSB-first tuple."""
    return tuple((value >> i) & 1 for i in range(7, -1, -1))


def to_int(bits):
    """Convert an 8-bit MSB-first tuple into an integer."""
    return int("".join(map(str, bits)), 2)


def to_signed(value):
    """Interpret an 8-bit integer as signed two's complement."""
    return value if value < 128 else value - 256


def opcode_bits(op):
    """Convert a 3-bit opcode into an MSB-first tuple."""
    return to_bits(op)[5:]


# --------------------------------------------------
# Reference ALU
# --------------------------------------------------

def expected_alu(a, b, op):
    carry = 0
    overflow = 0

    if op == 0:          # ADD
        total = a + b
        result = total & 0xFF
        carry = int(total > 255)

        sa = to_signed(a)
        sb = to_signed(b)
        sr = to_signed(result)

        overflow = int(
            sa + sb != sr
        )

    elif op == 1:        # SUB
        result = (a - b) & 0xFF
        carry = int(a >= b)

        sa = to_signed(a)
        sb = to_signed(b)
        sr = to_signed(result)

        overflow = int(
            sa - sb != sr
        )

    elif op == 2:        # AND
        result = a & b

    elif op == 3:        # OR
        result = a | b

    elif op == 4:        # XOR
        result = a ^ b

    elif op == 5:        # NOT
        result = (~a) & 0xFF

    elif op == 6:        # SHL
        carry = (a >> 7) & 1
        result = (a << 1) & 0xFF

    elif op == 7:        # SHR
        carry = a & 1
        result = a >> 1

    zero = int(result == 0)
    negative = (result >> 7) & 1

    return (
        to_bits(result),
        zero,
        negative,
        carry,
        overflow
    )


# --------------------------------------------------
# Exhaustive tests
# --------------------------------------------------

@pytest.mark.parametrize("op", range(8))
def test_alu8_exhaustive(op):
    """
    Test every possible pair of 8-bit inputs
    for each of the eight ALU operations.

    65,536 input pairs per operation.
    """

    for a in range(256):
        for b in range(256):

            actual = alu8(
                to_bits(a),
                to_bits(b),
                opcode_bits(op)
            )

            expected = expected_alu(a, b, op)

            assert actual == expected, (
                f"\nOpcode: {op:03b}"
                f"\nA: {a:08b} ({a})"
                f"\nB: {b:08b} ({b})"
                f"\nExpected: {expected}"
                f"\nActual:   {actual}"
            )


# --------------------------------------------------
# Addition overflow tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected_overflow",
    [
        (127, 1, 1),
        (100, 50, 1),
        (127, 127, 1),
        (128, 255, 1),
        (128, 128, 1),
        (255, 255, 0),
        (10, 20, 0),
        (50, 30, 0),
        (255, 1, 0),
        (128, 0, 0),
        (0, 0, 0),
    ]
)
def test_add_overflow(a, b, expected_overflow):
    result = alu8(to_bits(a), to_bits(b), (0, 0, 0))
    assert result[4] == expected_overflow


# --------------------------------------------------
# Subtraction overflow tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected_overflow",
    [
        (127, 255, 1),
        (100, 200, 1),
        (127, 128, 1),
        (128, 1, 1),
        (128, 127, 1),
        (10, 20, 0),
        (20, 10, 0),
        (255, 1, 0),
        (0, 128, 1),
        (0, 0, 0),
    ]
)
def test_sub_overflow(a, b, expected_overflow):
    result = alu8(to_bits(a), to_bits(b), (0, 0, 1))
    assert result[4] == expected_overflow


# --------------------------------------------------
# Carry tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "a, b, expected_carry",
    [
        (255, 1, 1),
        (200, 100, 1),
        (128, 128, 1),
        (100, 100, 0),
        (0, 0, 0),
    ]
)
def test_add_carry(a, b, expected_carry):
    result = alu8(to_bits(a), to_bits(b), (0, 0, 0))
    assert result[3] == expected_carry


@pytest.mark.parametrize(
    "a, b, expected_carry",
    [
        (10, 5, 1),
        (5, 10, 0),
        (255, 0, 1),
        (0, 255, 0),
        (100, 100, 1),
    ]
)
def test_sub_carry(a, b, expected_carry):
    result = alu8(to_bits(a), to_bits(b), (0, 0, 1))
    assert result[3] == expected_carry


# --------------------------------------------------
# Shift tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "a, expected_result, expected_carry",
    [
        (0b00000000, 0b00000000, 0),
        (0b00000001, 0b00000010, 0),
        (0b00000011, 0b00000110, 0),
        (0b01000000, 0b10000000, 0),
        (0b10000000, 0b00000000, 1),
        (0b11111111, 0b11111110, 1),
    ]
)
def test_shift_left(a, expected_result, expected_carry):
    result = alu8(to_bits(a), to_bits(0), (1, 1, 0))

    assert to_int(result[0]) == expected_result
    assert result[3] == expected_carry


@pytest.mark.parametrize(
    "a, expected_result, expected_carry",
    [
        (0b00000000, 0b00000000, 0),
        (0b00000001, 0b00000000, 1),
        (0b00000011, 0b00000001, 1),
        (0b10000000, 0b01000000, 0),
        (0b11111111, 0b01111111, 1),
        (0b01000000, 0b00100000, 0),
    ]
)
def test_shift_right(a, expected_result, expected_carry):
    result = alu8(to_bits(a), to_bits(0), (1, 1, 1))

    assert to_int(result[0]) == expected_result
    assert result[3] == expected_carry


# --------------------------------------------------
# Logical operation tests
# --------------------------------------------------

@pytest.mark.parametrize(
    "op, a, b, expected",
    [
        (2, 0b11110000, 0b10101010, 0b10100000),
        (2, 0b11111111, 0b00000000, 0b00000000),
        (2, 0b11111111, 0b11111111, 0b11111111),

        (3, 0b11110000, 0b10101010, 0b11111010),
        (3, 0b00000000, 0b00000000, 0b00000000),
        (3, 0b11111111, 0b00000000, 0b11111111),

        (4, 0b11110000, 0b10101010, 0b01011010),
        (4, 0b11111111, 0b11111111, 0b00000000),
        (4, 0b00000000, 0b11111111, 0b11111111),

        (5, 0b00000000, 0, 0b11111111),
        (5, 0b11111111, 0, 0b00000000),
        (5, 0b10101010, 0, 0b01010101),
    ]
)
def test_logical_operations(op, a, b, expected):
    result = alu8(to_bits(a), to_bits(b), opcode_bits(op))

    assert to_int(result[0]) == expected


# --------------------------------------------------
# Flag consistency tests
# --------------------------------------------------

@pytest.mark.parametrize("op", range(8))
def test_zero_and_negative_flags(op):
    for a in range(256):
        for b in [0, 1, 127, 128, 255]:

            result = alu8(
                to_bits(a),
                to_bits(b),
                opcode_bits(op)
            )

            output = to_int(result[0])

            assert result[1] == int(output == 0)
            assert result[2] == ((output >> 7) & 1)


# --------------------------------------------------
# Output structure tests
# --------------------------------------------------

def test_output_structure():
    result = alu8(
        to_bits(10),
        to_bits(20),
        (0, 0, 0)
    )

    assert len(result) == 5
    assert len(result[0]) == 8

    for flag in result[1:]:
        assert flag in (0, 1)


"""
Large deterministic ALU test suite.

Run from the project root:
    uv run pytest tests/arithmatic/test_alu8_stress.py -v

The reference model uses Python arithmetic/bitwise operations independently
of the gate-level implementation being tested.
"""

import random
import pytest

from my_computer.arithmetic.alu8 import alu8

MASK = 0xFF
SIGNED_MIN = -128
SIGNED_MAX = 127

OP_ADD = (0, 0, 0)
OP_SUB = (0, 0, 1)
OP_AND = (0, 1, 0)
OP_OR  = (0, 1, 1)
OP_XOR = (1, 0, 0)
OP_NOT = (1, 0, 1)
OP_SHL = (1, 1, 0)
OP_SHR = (1, 1, 1)

OPERATIONS = [
    ("ADD", OP_ADD), ("SUB", OP_SUB), ("AND", OP_AND), ("OR", OP_OR),
    ("XOR", OP_XOR), ("NOT", OP_NOT), ("SHL", OP_SHL), ("SHR", OP_SHR),
]


def to_bits(value):
    value &= MASK
    return tuple((value >> shift) & 1 for shift in range(7, -1, -1))


def to_int(bits):
    value = 0
    for bit in bits:
        value = (value << 1) | bit
    return value


def to_signed(value):
    value &= MASK
    return value - 256 if value & 0x80 else value

def to_bits(val, width=8):
    """Helper: convert signed/unsigned int to MSB-first tuple of 0/1."""
    val &= (1 << width) - 1
    return tuple((val >> (width - 1 - i)) & 1 for i in range(width))

# Opcodes (MSB-first: op[0], op[1], op[2])
ADD = (0, 0, 0)
SUB = (0, 0, 1)
AND = (0, 1, 0)
OR  = (0, 1, 1)
XOR = (1, 0, 0)
NOT = (1, 0, 1)
SHL = (1, 1, 0)
SHR = (1, 1, 1)

# --- 1. ADD (000) ---
@pytest.mark.parametrize("a, b, exp_out, exp_Z, exp_S, exp_C, exp_V", [
    (0,    0,    0,    1, 0, 0, 0),  # Zero + Zero
    (10,   20,   30,   0, 0, 0, 0),  # Normal positive
    (127,  1,    128,  0, 1, 0, 1),  # Signed overflow: +127 + 1 = -128 (V=1, C=0)
    (128,  128,  0,    1, 0, 1, 1),  # Both -128: sum=0 (Z=1, C=1, V=1)
    (255,  1,    0,    1, 0, 1, 0),  # Unsigned carry: -1 + 1 = 0 (Z=1, C=1, V=0)
    (255,  255,  254,  0, 1, 1, 0),  # -1 + -1 = -2 (S=1, C=1, V=0)
    (100,  50,   150,  0, 1, 0, 1),  # +100 + +50 = -106 (S=1, V=1)
])
def test_alu_add(a, b, exp_out, exp_Z, exp_S, exp_C, exp_V):
    out, Z, S, C, V = alu8(to_bits(a), to_bits(b), ADD)
    assert (out, Z, S, C, V) == (to_bits(exp_out), exp_Z, exp_S, exp_C, exp_V)

# --- 2. SUB (001) ---
# Note: Check exp_C for your sub8 convention!
# This assumes carry=1 means NO borrow (standard A + ~B + 1).
# If your sub8 outputs carry=1 on borrow, invert exp_C below.
@pytest.mark.parametrize("a, b, exp_out, exp_Z, exp_S, exp_C, exp_V", [
    (0,    0,    0,    1, 0, 1, 0),  # 0 - 0 = 0
    (42,   42,   0,    1, 0, 1, 0),  # Equality check (Z=1)
    (10,   3,    7,    0, 0, 1, 0),  # Normal positive
    (0,    1,    255,  0, 1, 0, 0),  # Unsigned underflow / borrow (0 - 1 = -1)
    (127,  255,  128,  0, 1, 0, 1),  # Signed overflow: +127 - (-1) = -128 (V=1)
    (128,  1,    127,  0, 0, 1, 1),  # Signed overflow: -128 - 1 = +127 (V=1)
    (128,  128,  0,    1, 0, 1, 0),  # -128 - (-128) = 0
])
def test_alu_sub(a, b, exp_out, exp_Z, exp_S, exp_C, exp_V):
    out, Z, S, C, V = alu8(to_bits(a), to_bits(b), SUB)
    assert (out, Z, S, C, V) == (to_bits(exp_out), exp_Z, exp_S, exp_C, exp_V)

# --- 3. Logic Ops (AND, OR, XOR, NOT) ---
@pytest.mark.parametrize("op, a, b, exp_out, exp_Z, exp_S", [
    (AND, 0xF0, 0x0F, 0x00, 1, 0),  # Disjoint masks -> Z=1
    (AND, 0xAA, 0xFF, 0xAA, 0, 1),  # MSB=1 -> S=1
    (OR,  0x00, 0x00, 0x00, 1, 0),  # Z=1
    (OR,  0xF0, 0x0F, 0xFF, 0, 1),  # S=1
    (XOR, 0x5A, 0x5A, 0x00, 1, 0),  # Self-XOR clears register -> Z=1
    (XOR, 0xFF, 0x00, 0xFF, 0, 1),  # S=1
    (NOT, 0xFF, 0x00, 0x00, 1, 0),  # ~0xFF = 0x00 -> Z=1
    (NOT, 0x00, 0x00, 0xFF, 0, 1),  # ~0x00 = 0xFF -> S=1
    (NOT, 0xAA, 0xFF, 0x55, 0, 0),  # b is ignored
])
def test_alu_logic(op, a, b, exp_out, exp_Z, exp_S):
    out, Z, S, C, V = alu8(to_bits(a), to_bits(b), op)
    assert (out, Z, S, C, V) == (to_bits(exp_out), exp_Z, exp_S, 0, 0)

# --- 4. SHL (110) ---
@pytest.mark.parametrize("a, exp_out, exp_Z, exp_S, exp_C", [
    (0x00, 0x00, 1, 0, 0),  # Zero stays zero
    (0x01, 0x02, 0, 0, 0),  # LSB shifts up
    (0x40, 0x80, 0, 1, 0),  # Shifts into MSB (S=1, C=0)
    (0x80, 0x00, 1, 0, 1),  # MSB shifts out into Carry (Z=1, C=1)
    (0xFF, 0xFE, 0, 1, 1),  # All 1s -> S=1, C=1
])
def test_alu_shl(a, exp_out, exp_Z, exp_S, exp_C):
    out, Z, S, C, V = alu8(to_bits(a), to_bits(0), SHL)
    assert (out, Z, S, C, V) == (to_bits(exp_out), exp_Z, exp_S, exp_C, 0)

# --- 5. SHR (111) ---
@pytest.mark.parametrize("a, exp_out, exp_Z, exp_S, exp_C", [
    (0x00, 0x00, 1, 0, 0),  # Zero stays zero
    (0x01, 0x00, 1, 0, 1),  # LSB shifts out into Carry (Z=1, C=1)
    (0x80, 0x40, 0, 0, 0),  # Logical shift fills MSB with 0 (S=0)
    (0xFF, 0x7F, 0, 0, 1),  # All 1s -> S=0, C=1
])
def test_alu_shr(a, exp_out, exp_Z, exp_S, exp_C):
    out, Z, S, C, V = alu8(to_bits(a), to_bits(0), SHR)
    assert (out, Z, S, C, V) == (to_bits(exp_out), exp_Z, exp_S, exp_C, 0)