###########
# imports #
###########
from litmus.machine import Machine
from litmus.logic import Logic
from litmus import dist


##################
# ReadyResponder #
##################
class ReadyResponder(Machine):

    ############
    # __init__ #
    ############
    def __init__(self, handshake_stall_dist = dist.Constant(0), idle_stall_dist = dist.Constant(0)):
        """
        Constructs a ReadyResponder.

        Args:
            handshake_stall_dist (Dist): The cycles to hold ready low after a handshake, 0 for none.
            idle_stall_dist (Dist): The cycles to hold ready low after an idle cycle, 0 for none.
        """
        self._handshake_stall_dist = handshake_stall_dist
        self._idle_stall_dist = idle_stall_dist
        self._cnt = idle_stall_dist.sample()

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, {"clk": 1, "valid": 1}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return {"clk": 1, "valid": 1}

    ###########
    # outputs #
    ###########
    def outputs(self):
        """
        Returns the output ports, {"ready": 1}.

        Returns:
            dict: Each output name mapped to its width in bits.
        """
        return {"ready": 1}

    ########
    # eval #
    ########
    def eval(self, inputs):
        """
        Returns ready high unless a stall is in progress.

        Args:
            inputs (dict): Each input name mapped to its current Logic value.

        Returns:
            dict: Each output name mapped to a Logic value.
        """
        outputs = self.default()

        if self._cnt <= 0:
            outputs["ready"] = Logic("1")
        else:
            outputs["ready"] = Logic("0")

        return outputs

    ########
    # step #
    ########
    def step(self, inputs):
        """
        Counts down the current stall, or samples a new one at a rising clock edge.

        Args:
            inputs (dict): Each input name mapped to its Logic value sampled at the edge.
        """
        if self._cnt > 0:
            self._cnt -= 1
        else:
            if inputs["valid"]:
                self._cnt = self._handshake_stall_dist.sample()
            else:
                self._cnt = self._idle_stall_dist.sample()

