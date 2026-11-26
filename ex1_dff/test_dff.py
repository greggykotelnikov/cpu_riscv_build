"""Exercise 1 test: D flip-flop.

A flip-flop copies d to q ONLY on the rising clock edge. Between edges q must
hold its value, however much d wiggles. So the test checks two things each
cycle: q has NOT changed before the edge, and q equals d after the edge.

(A circuit that simply wired q to d would pass a test that only looked after
the edge. The "before the edge" check is what catches it.)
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


@cocotb.test()
async def test_dff_changes_only_on_clock_edge(dut):
    dut.clk.value = 0
    dut.d.value = 0
    await tick(dut)  # start from a known state: q = 0
    old_q = int(dut.q.value)
    assert old_q == 0, f"q should be 0 after clocking in d=0, got {old_q}"

    bins = {"0 -> 1": 0, "1 -> 0": 0, "stays 0": 0, "stays 1": 0}
    d_values = [1, 1, 0, 0, 1, 0, 1, 1, 0, 1, 0, 0]

    for cycle, new_d in enumerate(d_values):
        dut.d.value = new_d
        await Timer(1, "ns")
        before = int(dut.q.value)
        assert before == old_q, f"cycle {cycle}: q changed to {before} before the clock edge"

        await tick(dut)
        after = int(dut.q.value)
        assert after == new_d, f"cycle {cycle}: after the edge q is {after}, expected {new_d}"

        key = f"{old_q} -> {new_d}" if old_q != new_d else f"stays {new_d}"
        bins[key] += 1
        old_q = new_d

    assert all(count > 0 for count in bins.values()), f"empty bins: {bins}"
    dut._log.info(f"Cycles tested: {len(d_values)}")
    dut._log.info(f"Bins: {bins}")
