"""Exercise 5 test: 1-0-1 sequence detector.

The test can only see the ports, not the internal state. The model is simple:
remember the last three bits and check whether they are 1, 0, 1.

Directed tests cover the cases that matter (a single match, overlapping
matches, reset in the middle of a pattern) and a seeded random run compares
the hardware with the model cycle by cycle.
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


class DetectorModel:
    """Python's version of what the detector should do."""

    def __init__(self):
        self.history = [0, 0, 0]

    def step(self, rst, din):
        if rst:
            self.history = [0, 0, 0]
        else:
            self.history = self.history[1:] + [din]

    @property
    def found(self):
        return int(self.history == [1, 0, 1])


async def cycle(dut, model, rst, din):
    """Drive one clock cycle and check `found` against the model."""
    dut.rst.value = rst
    dut.din.value = din
    model.step(rst, din)
    await tick(dut)
    got = int(dut.found.value)
    assert got == model.found, f"rst={rst} din={din}: found is {got}, expected {model.found}"
    return got


async def feed(dut, model, bits):
    """Clock in a list of bits, return the `found` value after each one."""
    return [await cycle(dut, model, 0, bit) for bit in bits]


@cocotb.test()
async def test_single_match(dut):
    model = DetectorModel()
    await cycle(dut, model, rst=1, din=0)
    assert await feed(dut, model, [0, 1, 0, 1, 0, 0]) == [0, 0, 0, 1, 0, 0]


@cocotb.test()
async def test_overlapping_matches(dut):
    model = DetectorModel()
    await cycle(dut, model, rst=1, din=0)
    # 1,0,1,0,1 contains 101 twice, sharing the middle 1.
    assert await feed(dut, model, [1, 0, 1, 0, 1]) == [0, 0, 1, 0, 1]


@cocotb.test()
async def test_reset_clears_partial_match(dut):
    model = DetectorModel()
    await cycle(dut, model, rst=1, din=0)
    await feed(dut, model, [1, 0])                   # two thirds of a match...
    await cycle(dut, model, rst=1, din=0)            # ...then reset
    assert await cycle(dut, model, rst=0, din=1) == 0  # this 1 must NOT complete it
    assert await feed(dut, model, [0, 1]) == [0, 1]    # a fresh 1,0,1 does


@cocotb.test()
async def test_random_stream_matches_model(dut):
    rng = random.Random(7)
    model = DetectorModel()
    bins = {"found raised": 0, "overlapping match": 0, "reset right after a 1": 0}
    await cycle(dut, model, rst=1, din=0)

    cycles = 400
    found_log = []
    for _ in range(cycles):
        rst = int(rng.random() < 0.03)
        din = rng.randrange(2)
        if rst and model.history[-1] == 1:
            bins["reset right after a 1"] += 1
        found = await cycle(dut, model, rst, din)
        found_log.append(found)
        if found:
            bins["found raised"] += 1
            if len(found_log) >= 3 and found_log[-3]:
                bins["overlapping match"] += 1

    assert all(count > 0 for count in bins.values()), f"empty bins: {bins}"
    dut._log.info(f"Cycles tested: {cycles}")
    dut._log.info(f"Bins: {bins}")
