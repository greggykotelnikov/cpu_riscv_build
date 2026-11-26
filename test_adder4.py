import cocotb
from cocotb.triggers import Timer
import itertools

@cocotb.test()
async def test_adder4_exhaustive(dut):
    for a, b, cin in itertools.product(range(16), range(16), [0, 1]):
        dut.a.value = a
        dut.b.value = b
        dut.cin.value = cin
        await Timer(1, "ns")

        total = a + b + cin
        exp_sum = total & 0xF
        exp_cout = total >> 4

        got_sum = int(dut.sum.value)
        got_cout = int(dut.cout.value)
        assert got_sum == exp_sum, f"sum wrong for a={a} b={b} cin={cin}: got {got_sum}, expected {exp_sum}"
        assert got_cout == exp_cout, f"cout wrong for a={a} b={b} cin={cin}: got {got_cout}, expected {exp_cout}"