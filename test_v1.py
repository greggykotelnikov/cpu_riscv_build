import cocotb
from cocotb.triggers import Timer
import itertools

@cocotb.test()
async def test_alu_ops(dut):
    for a, b, op in itertools.product([0, 1], [0, 1], range(4)):
        dut.a.value = a
        dut.b.value = b
        dut.op.value = op
        await Timer(1, "ns")

        if op == 0:
            exp = a & b
        elif op == 1:
            exp = a | b
        elif op == 2:
            exp = a ^ b
        else:
            exp = 1 - a   # 1-bit NOT

        got = int(dut.result.value)
        assert got == exp, f"op={op} a={a} b={b}: got {got}, expected {exp}"