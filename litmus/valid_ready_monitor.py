###########
# imports #
###########
from litmus.machine import Machine
import cocotb.utils


#####################
# ValidReadyMonitor #
#####################
class ValidReadyMonitor(Machine):

    ############
    # __init__ #
    ############
    def __init__(self, payload):
        """
        Constructs a ValidReadyMonitor.

        Args:
            payload (dict): Each payload signal mapped to its width in bits, e.g. {"wr_data": 8}.
        """
        for sig in payload:
            if type(payload[sig]) is not int:
                raise ValueError(f"{sig}: width must be an int.")

            if payload[sig] < 1:
                raise ValueError(f"{sig}: width must be at least 1.")

        self._payload = payload

        self._inputs = {"clk": 1, "valid": 1, "ready": 1}

        for sig in self._payload:
            self._inputs[f"txn.{sig}"] = self._payload[sig]

        self._log = []

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, e.g. {"clk": 1, "valid": 1, "ready": 1, "txn.wr_data": 8}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return dict(self._inputs)

    ########
    # step #
    ########
    def step(self, inputs):
        """
        Records the transaction at a rising clock edge if valid and ready are both high.

        Args:
            inputs (dict): Each input name mapped to its Logic value sampled at the edge.
        """
        if inputs["valid"] and inputs["ready"]:
            txn = {}

            for sig in self._payload:
                txn[sig] = inputs[f"txn.{sig}"]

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
