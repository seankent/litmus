###########
# imports #
###########
from litmus.delay import Delay
from litmus.logic import Logic
from litmus.machine import Machine
from litmus.send import Send
from litmus.sequence import Sequence


#############
# Sequencer #
#############
class Sequencer(Machine):

    ############
    # __init__ #
    ############
    def __init__(self, interfaces, sequence = None, drain = 0):
        """
        Constructs a Sequencer.

        Args:
            interfaces (dict): Each interface name mapped to its flow control and payload, e.g.
                {"write": {"flow": "valid-ready", "payload": {"wr_data": 8}}}.
            sequence (Sequence): The items to send.
            drain (int): The cycles to keep running once the sequence is empty.
        """
        for itf in interfaces:
            for key in interfaces[itf]:
                if key not in {"flow", "payload"}:
                    raise ValueError(f"{itf}: unknown key '{key}'.")

            if interfaces[itf]["flow"] not in {"level", "valid-only", "valid-ready"}:
                raise ValueError(f"{itf}: unknown flow '{interfaces[itf]['flow']}'.")

            for sig in interfaces[itf]["payload"]:
                if type(interfaces[itf]["payload"][sig]) is not int:
                    raise ValueError(f"{itf}.{sig}: width must be an int.")

                if interfaces[itf]["payload"][sig] < 1:
                    raise ValueError(f"{itf}.{sig}: width must be at least 1.")

        self._interfaces = interfaces

        self._inputs = {"clk": 1}
        self._outputs = {}

        for itf in self._interfaces:
            if self._interfaces[itf]["flow"] == "valid-ready":
                self._inputs[f"{itf}.ready"] = 1

            if self._interfaces[itf]["flow"] in {"valid-only", "valid-ready"}:
                self._outputs[f"{itf}.valid"] = 1

            for sig in self._interfaces[itf]["payload"]:
                self._outputs[f"{itf}.txn.{sig}"] = self._interfaces[itf]["payload"][sig]

        if sequence is None:
            self._sequence = Sequence()
        else:
            self._sequence = sequence

        self._drain = drain
        self._remaining = {}
        self._last = {}

        for itf in self._interfaces:
            self._last[itf] = {}

            for sig in self._interfaces[itf]["payload"]:
                self._last[itf][sig] = Logic("x" * self._interfaces[itf]["payload"][sig])

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, e.g. {"clk": 1, "write.ready": 1}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return dict(self._inputs)

    ###########
    # outputs #
    ###########
    def outputs(self):
        """
        Returns the output ports, e.g. {"write.valid": 1, "write.txn.wr_data": 8}.

        Returns:
            dict: Each output name mapped to its width in bits.
        """
        return dict(self._outputs)

    ########
    # eval #
    ########
    def eval(self, inputs):
        """
        Returns the outputs, driving each interface's current transaction or its idle values.

        Args:
            inputs (dict): Each input name mapped to its current Logic value.

        Returns:
            dict: Each output name mapped to a Logic value.
        """
        sends = {}

        for u in self._sequence.ready():
            if isinstance(u, Send):
                if u.itf in sends:
                    raise ValueError(f"{u.itf}: more than one send ready at once.")

                for sig in u.txn:
                    if sig not in self._interfaces[u.itf]["payload"]:
                        raise ValueError(f"{u}: '{sig}' is not a payload signal of '{u.itf}'.")

                sends[u.itf] = u

        outputs = {}

        for itf in self._interfaces:
            if self._interfaces[itf]["flow"] in {"valid-only", "valid-ready"}:
                if itf in sends:
                    outputs[f"{itf}.valid"] = Logic("1")
                else:
                    outputs[f"{itf}.valid"] = Logic("0")

            for sig in self._interfaces[itf]["payload"]:
                if itf in sends:
                    if sig in sends[itf].txn:
                        outputs[f"{itf}.txn.{sig}"] = sends[itf].txn[sig]
                    else:
                        outputs[f"{itf}.txn.{sig}"] = Logic("x" * self._interfaces[itf]["payload"][sig])
                else:
                    if self._interfaces[itf]["flow"] == "level":
                        outputs[f"{itf}.txn.{sig}"] = self._last[itf][sig]
                    else:
                        outputs[f"{itf}.txn.{sig}"] = Logic("x" * self._interfaces[itf]["payload"][sig])

        return outputs

    ########
    # step #
    ########
    def step(self, inputs):
        """
        Advances the sequence at a rising clock edge, retiring accepted transactions and counting down delays.

        Args:
            inputs (dict): Each input name mapped to its Logic value sampled at the edge.
        """
        for u in self._sequence.ready():
            if isinstance(u, Send):
                retire = False

                if self._interfaces[u.itf]["flow"] == "valid-ready":
                    if inputs[f"{u.itf}.ready"]:
                        retire = True
                else:
                    retire = True

                if retire:
                    for sig in self._interfaces[u.itf]["payload"]:
                        if sig in u.txn:
                            self._last[u.itf][sig] = u.txn[sig]
                        else:
                            self._last[u.itf][sig] = Logic("x" * self._interfaces[u.itf]["payload"][sig])

                    self._sequence.retire(u)

            elif isinstance(u, Delay):
                if u not in self._remaining:
                    self._remaining[u] = u.cycles

                self._remaining[u] -= 1

                if self._remaining[u] == 0:
                    del self._remaining[u]
                    self._sequence.retire(u)

        if self._sequence.empty():
            self._drain -= 1

    ########
    # done #
    ########
    def done(self):
        """
        Returns True once the sequence is empty and the drain cycles have passed.

        Returns:
            bool: True once the Sequencer has finished.
        """
        if self._sequence.empty():
            if self._drain <= 0:
                return True

        return False
