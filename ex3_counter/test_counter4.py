"""Exercise 3 test: 4-bit counter.

Coverage here is about STATES: a 4-bit counter has 16 of them, and the first
test checks that the counter really visited every one, including the wrap
from 15 back to 0.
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


class CounterModel:
    """Python's version of what the counter should do."""

    def __init__(self):
        self.count = 0

    def step(self, rst, en):
        if rst:
            self.count = 0
        elif en:
            self.count = (self.count + 1) & 0xF  # & 0xF keeps 4 bits, so 16 becomes 0


async def cycle(dut, model, rst, en):
    """Drive one clock cycle and check the counter against the model."""
    dut.rst.value = rst
    dut.en.value = en
    model.step(rst, en)
    await tick(dut)
    got = int(dut.count.value)
    assert got == model.count, f"rst={rst} en={en}: count is {got}, expected {model.count}"
    return got


@cocotb.test()
async def test_counts_and_wraps(dut):
    model = CounterModel()
    await cycle(dut, model, rst=1, en=0)

    seen = set()
    wraps = 0
    cycles = 40
    for _ in range(cycles):
        before = model.count
        value = await cycle(dut, model, rst=0, en=1)
        seen.add(value)
        if before == 15 and value == 0:
            wraps += 1

    assert len(seen) == 16, f"only saw {len(seen)} of the 16 states: {sorted(seen)}"
    assert wraps >= 1, "the counter never wrapped from 15 to 0"
    dut._log.info(f"Coverage: {len(seen)}/16 states visited, {wraps} wraps in {cycles} cycles")


@cocotb.test()
async def test_hold_and_reset(dut):
    model = CounterModel()
    await cycle(dut, model, rst=1, en=0)
    for _ in range(5):
        await cycle(dut, model, rst=0, en=1)
    assert int(dut.count.value) == 5

    for _ in range(4):  # en=0: the count must hold
        assert await cycle(dut, model, rst=0, en=0) == 5

    assert await cycle(dut, model, rst=1, en=0) == 0  # reset while count != 0
    for _ in range(3):
        await cycle(dut, model, rst=0, en=1)
    assert int(dut.count.value) == 3
    assert await cycle(dut, model, rst=1, en=1) == 0  # reset beats enable
