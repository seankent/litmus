import cocotb
import sequence
from d_ff_testbench import DffTestbench
from d_ff_checker import DffChecker

@cocotb.test(timeout_time = 10, timeout_unit = "us")
async def test(top):
    tb = DffTestbench(top, sequence.sequence, width = 8, drain = 5)
    await tb.run()
    print(tb.dump())
    failures = DffChecker(width = 8, reset_value = 0).check(tb.dump())
    assert failures == []
