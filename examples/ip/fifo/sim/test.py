###########
# imports #
###########
import cocotb
import litmus
import sequence
from fifo_testbench import FifoTestbench
from fifo_checker import FifoChecker


########
# test #
########
@cocotb.test()
async def test(top):
    tb = FifoTestbench(top, sequence.sequence, width = 8, drain = 50,
        handshake_stall_dist = litmus.dist.Choice({0: 40, 2: 30, 4: 30}),
        idle_stall_dist = litmus.dist.Choice({0: 50, 1: 20, 2: 15, 3: 15}),
    )
    await tb.run()
    print(tb.dump())
    failures = FifoChecker().check(tb.dump())
    assert failures == []
