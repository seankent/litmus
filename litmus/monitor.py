###########
# imports #
###########
from litmus.machine import Machine
import cocotb.utils


###########
# Monitor #
###########
class Monitor(Machine):

    ############
    # __init__ #
    ############
    def __init__(self, interface):
        """
        Constructs a Monitor.

        Args:
            interface (dict): Each signal mapped to its width in bits, e.g. {"valid": 1, "ready": 1, "wr_data": 8}.
        """
        for sig in interface:
            if type(interface[sig]) is not int:
                raise ValueError(f"{sig}: width must be an int.")

            if interface[sig] < 1:
                raise ValueError(f"{sig}: width must be at least 1.")

        if "valid" in interface:
            if interface["valid"] != 1:
                raise ValueError("valid: width must be 1.")

        if "ready" in interface:
            if interface["ready"] != 1:
                raise ValueError("ready: width must be 1.")

            if "valid" not in interface:
                raise ValueError("ready without valid.")

        if "clk" in interface:
            raise ValueError("'clk' is reserved for the clock.")

        self._interface = dict(interface)

        self._inputs = {"clk": 1}

        for sig in self._interface:
            self._inputs[sig] = self._interface[sig]

        self._log = []

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, e.g. {"clk": 1, "valid": 1, "ready": 1, "wr_data": 8}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return dict(self._inputs)

    ########
    # step #
    ########
    def step(self, inputs):
        """
        Records the transaction at a rising clock edge if the handshake completes.

        Args:
            inputs (dict): Each input name mapped to its Logic value sampled at the edge.
        """
        txn = {}

        for sig in self._interface:
            if sig not in {"valid", "ready"}:
                txn[sig] = inputs[sig]

        if "ready" in self._interface:
            if inputs["valid"]:
                if inputs["ready"]:
                    self._log.append({"time": cocotb.utils.get_sim_time("ns"), "txn": txn})

        elif "valid" in self._interface:
            if inputs["valid"]:
                self._log.append({"time": cocotb.utils.get_sim_time("ns"), "txn": txn})

        else:
            self._log.append({"time": cocotb.utils.get_sim_time("ns"), "txn": txn})

    ########
    # dump #
    ########
    def dump(self):
        """
        Returns the recorded transactions, e.g. {"log": [{"time": 20, "txn": {...}}]}.

        Returns:
            dict: The log of recorded transactions.
        """
        return {"log": self._log}
