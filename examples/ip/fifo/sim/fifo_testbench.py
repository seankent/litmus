###########
# imports #
###########
import litmus


#################
# FifoTestbench #
#################
class FifoTestbench(litmus.Testbench):

    ############
    # __init__ #
    ############
    def __init__(self, top, sequence, width = 8, drain = 0, handshake_stall_dist = litmus.dist.Constant(0), idle_stall_dist = litmus.dist.Constant(0)):
        """
        """
        super().__init__()

        self.add("clock", litmus.Clock(period = 10))

        self.add("dut", litmus.Dut(
            top = top,
            inputs = {
                "clk": 1,
                "rst": 1,
                "wr_valid": 1,
                "wr_data": width,
                "rd_ready": 1,
            },
            outputs = {
                "wr_ready": 1,
                "rd_valid": 1,
                "rd_data": width,
            },
        ))

        self.add("seq", litmus.Sequencer(
            interfaces = {
                "reset": {"rst": 1},
                "write": {
                    "valid": 1,
                    "ready": 1,
                    "wr_data": width,
                },
            },
            sequence = sequence,
            drain = drain,
        ))

        self.add("rd_responder", litmus.ReadyResponder(
            handshake_stall_dist = handshake_stall_dist,
            idle_stall_dist = idle_stall_dist,
        ))

        self.add("wr_monitor", litmus.Monitor(
            interface = {
                "valid": 1,
                "ready": 1,
                "wr_data": width,
            },
        ))

        self.add("rd_monitor", litmus.Monitor(
            interface = {
                "valid": 1,
                "ready": 1,
                "rd_data": width,
            },
        ))

        self.net("clk", 1)
        self.net("rst", 1)
        self.net("wr_valid", 1)
        self.net("wr_ready", 1)
        self.net("wr_data", width)
        self.net("rd_valid", 1)
        self.net("rd_ready", 1)
        self.net("rd_data", width)

        self.conn("clock.clk", "clk")

        self.conn("dut.clk", "clk")
        self.conn("dut.rst", "rst")
        self.conn("dut.wr_valid", "wr_valid")
        self.conn("dut.wr_ready", "wr_ready")
        self.conn("dut.wr_data", "wr_data")
        self.conn("dut.rd_valid", "rd_valid")
        self.conn("dut.rd_ready", "rd_ready")
        self.conn("dut.rd_data", "rd_data")

        self.conn("seq.clk", "clk")
        self.conn("seq.reset.rst", "rst")
        self.conn("seq.write.valid", "wr_valid")
        self.conn("seq.write.ready", "wr_ready")
        self.conn("seq.write.wr_data", "wr_data")

        self.conn("rd_responder.clk", "clk")
        self.conn("rd_responder.valid", "rd_valid")
        self.conn("rd_responder.ready", "rd_ready")

        self.conn("wr_monitor.clk", "clk")
        self.conn("wr_monitor.valid", "wr_valid")
        self.conn("wr_monitor.ready", "wr_ready")
        self.conn("wr_monitor.wr_data", "wr_data")

        self.conn("rd_monitor.clk", "clk")
        self.conn("rd_monitor.valid", "rd_valid")
        self.conn("rd_monitor.ready", "rd_ready")
        self.conn("rd_monitor.rd_data", "rd_data")
