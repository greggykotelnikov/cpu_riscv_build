"""Exercise 2 test: 4-bit register with reset and enable.

The test keeps a Python model of the register. Each cycle it drives the same
inputs into the model and into the hardware, then compares q.

The register has too many possible input sequences to try them all, so the
test uses a few hand-picked cycles plus a seeded random run. The seed makes
the "random" run identical every time, so a failure can be reproduced.
"""
import random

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


class RegModel:
    """Python's version of what the register should do."""

    def __init__(self):
        self.q = 0

    def step(self, rst, en, d):
        if rst:
            self.q = 0
        elif en:
            self.q = d


async def cycle(dut, model, rst, en, d, bins=None):
    """Drive one clock cycle and check the hardware against the model."""
    if bins is not None:  # note which situation this cycle is, before the model moves
        if rst and model.q != 0:
            bins["reset while q != 0"] += 1
        if rst and en:
            bins["reset beats enable"] += 1
        if not rst and en and d != model.q:
            bins["load a new value"] += 1
        if not rst and not en and d != model.q:
            bins["hold (en=0, d != q)"] += 1

    dut.rst.value = rst
    dut.en.value = en
    dut.d.value = d
    model.step(rst, en, d)
    await tick(dut)

    got = int(dut.q.value)
    assert got == model.q, f"rst={rst} en={en} d={d}: q is {got}, expected {model.q}"
    return got


@cocotb.test()
async def test_reset_load_hold(dut):
    """Hand-picked cycles: the behaviours described in the skeleton."""
    model = RegModel()
    assert await cycle(dut, model, rst=1, en=0, d=0) == 0   # reset
    assert await cycle(dut, model, rst=0, en=1, d=9) == 9   # load 9
    assert await cycle(dut, model, rst=0, en=0, d=5) == 9   # hold: en=0 ignores d
    assert await cycle(dut, model, rst=0, en=0, d=6) == 9   # still holding
    assert await cycle(dut, model, rst=1, en=1, d=7) == 0   # reset beats enable


@cocotb.test()
async def test_random_cycles(dut):
    rng = random.Random(2024)
    model = RegModel()
    bins = {
        "reset while q != 0": 0,
        "reset beats enable": 0,
        "load a new value": 0,
        "hold (en=0, d != q)": 0,
    }
    await cycle(dut, model, rst=1, en=0, d=0)  # start from reset

    cycles = 300
    for _ in range(cycles):
        rst = int(rng.random() < 0.1)
        en = int(rng.random() < 0.5)
        d = rng.randrange(16)
        await cycle(dut, model, rst, en, d, bins)

    assert all(count > 0 for count in bins.values()), f"empty bins: {bins}"
    dut._log.info(f"Cycles tested: {cycles}")
    dut._log.info(f"Bins: {bins}")
