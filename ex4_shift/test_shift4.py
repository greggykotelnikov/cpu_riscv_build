"""Exercise 4 test: 4-bit shift register.

State coverage again: 16 possible values of q. Instead of hoping random bits
visit them all, the test feeds a "de Bruijn sequence": 16 bits chosen so that
every possible 4-bit pattern appears exactly once as a window. Feeding it
twice guarantees the register passes through all 16 states.
"""
import cocotb
from cocotb.triggers import Timer


async def tick(dut):
    """One clock cycle: clk low, then high (the rising edge), then settle.

    Set the inputs BEFORE calling this. When it returns, the outputs show
    the circuit's state AFTER the rising edge.
    """
    dut.clk.value = 0
    await Timer(5, "ns")
    dut.clk.value = 1
    await Timer(5, "ns")

DEBRUIJN = [int(c) for c in "0000100110101111"]


class ShiftModel:
    """Python's version of what the shift register should do."""

    def __init__(self):
        self.q = 0

    def step(self, rst, en, din):
        if rst:
            self.q = 0
        elif en:
            self.q = ((self.q << 1) | din) & 0xF


async def cycle(dut, model, rst, en, din):
    """Drive one clock cycle and check the register against the model."""
    dut.rst.value = rst
    dut.en.value = en
    dut.din.value = din
    model.step(rst, en, din)
    await tick(dut)
    got = int(dut.q.value)
    assert got == model.q, f"rst={rst} en={en} din={din}: q is {got:04b}, expected {model.q:04b}"
    return got


@cocotb.test()
async def test_visits_every_state(dut):
    model = ShiftModel()
    await cycle(dut, model, rst=1, en=0, din=0)

    seen = set()
    for bit in DEBRUIJN + DEBRUIJN:
        seen.add(await cycle(dut, model, rst=0, en=1, din=bit))

    assert len(seen) == 16, f"only saw {len(seen)} of the 16 states: {sorted(seen)}"
    dut._log.info(f"Coverage: {len(seen)}/16 states visited in {2 * len(DEBRUIJN)} cycles")


@cocotb.test()
async def test_hold_and_reset(dut):
    model = ShiftModel()
    await cycle(dut, model, rst=1, en=0, din=0)
    await cycle(dut, model, rst=0, en=1, din=1)
    assert await cycle(dut, model, rst=0, en=1, din=1) == 0b0011

    for _ in range(3):  # en=0: nothing moves, even though din is 1
        assert await cycle(dut, model, rst=0, en=0, din=1) == 0b0011

    assert await cycle(dut, model, rst=1, en=1, din=1) == 0   # reset beats enable
    assert await cycle(dut, model, rst=0, en=1, din=1) == 0b0001
