###########
# imports #
###########
import litmus


################
# DffTestbench #
################
class DffTestbench(litmus.Testbench):

    ############
    # __init__ #
    ############
    def __init__(self, top, sequence, width = 8, drain = 0):
        """
        """
        super().__init__()

        self.add("clock", litmus.Clock(period = 10))

        self.add("dut", litmus.Dut(
            top = top,
            inputs = {
                "clk": 1,
                "rst": 1,
                "en": 1,
                "d": width,
            },
            outputs = {"q": width},
        ))

        self.add("seq", litmus.Sequencer(
            interfaces = {
                "reset": {"rst": 1},
                "write": {
                    "valid": 1,
                    "d": width,
                },
            },
            sequence = sequence,
            drain = drain,
        ))

        self.add("monitor", litmus.Monitor(
            interface = {
                "rst": 1,
                "en": 1,
                "d": width,
                "q": width,
            },
        ))

        self.net("clk", 1)
        self.net("rst", 1)
        self.net("en", 1)
        self.net("d", width)
        self.net("q", width)

        self.conn("clock.clk", "clk")

        self.conn("dut.clk", "clk")
        self.conn("dut.rst", "rst")
        self.conn("dut.en", "en")
        self.conn("dut.d", "d")
        self.conn("dut.q", "q")

        self.conn("seq.clk", "clk")
        self.conn("seq.reset.rst", "rst")
        self.conn("seq.write.valid", "en")
        self.conn("seq.write.d", "d")

        self.conn("monitor.clk", "clk")
        self.conn("monitor.rst", "rst")
        self.conn("monitor.en", "en")
        self.conn("monitor.d", "d")
        self.conn("monitor.q", "q")
