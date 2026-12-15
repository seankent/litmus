###########
# imports #
###########
from cocotb.handle import ArrayObject
from cocotb.handle import Immediate
from cocotb.types import LogicArray
from litmus.component import Component
from litmus.logic import Logic
import cocotb.triggers


#######
# Dut #
#######
class Dut(Component):

    ############
    # __init__ #
    ############
    def __init__(self, top, inputs, outputs):
        """
        Constructs a component that connects to signals on the DUT.

        Args:
            top (HierarchyObject): The cocotb DUT handle.
            inputs (dict): Each signal to write mapped to its width in bits, e.g. {"clk": 1, "d": 8}.
            outputs (dict): Each signal to read mapped to its width in bits, e.g. {"q": 8, "u_ctrl.state": 4}.
        """
        for sig in inputs:
            if sig in outputs:
                raise ValueError(f"'{sig}' is listed as both an input and an output.")

        self._inputs = dict(inputs)
        self._outputs = dict(outputs)
        self._objs = {}

        for sig in self._inputs:
            self._objs[sig] = self.resolve(top, sig)

            if self.width(self._objs[sig]) != self._inputs[sig]:
                raise ValueError(f"'{sig}' is declared {self._inputs[sig]} bits, but the DUT signal is {self.width(self._objs[sig])}.")

        for sig in self._outputs:
            self._objs[sig] = self.resolve(top, sig)

            if self.width(self._objs[sig]) != self._outputs[sig]:
                raise ValueError(f"'{sig}' is declared {self._outputs[sig]} bits, but the DUT signal is {self.width(self._objs[sig])}.")

    ###########
    # resolve #
    ###########
    def resolve(self, top, sig):
        """
        Returns the simulator object for a signal name, e.g. "u_ctrl.state".

        Args:
            top (HierarchyObject): The cocotb DUT handle.
            sig (str): The signal name, as a dotted path for internal signals.

        Returns:
            SimHandleBase: The simulator object.
        """
        obj = top

        for part in sig.split("."):
            obj = getattr(obj, part)

        return obj

    #########
    # width #
    #########
    def width(self, obj):
        """
        Returns the width in bits of a simulator object, summed over elements for an unpacked array.

        Args:
            obj (SimHandleBase): The simulator object.

        Returns:
            int: The width in bits.
        """
        if isinstance(obj, ArrayObject):
            width = 0

            for elem in obj:
                width += self.width(elem)

            return width
        else:
            return len(obj)

    ########
    # read #
    ########
    def read(self, obj):
        """
        Returns the value of a simulator object, flattening an unpacked array as if it were packed.

        Args:
            obj (SimHandleBase): The simulator object.

        Returns:
            Logic: The value.
        """
        if isinstance(obj, ArrayObject):
            binstr = ""

            for elem in obj:
                binstr += self.read(elem).binstr

            return Logic(binstr)
        else:
            return Logic(str(obj.value).lower())

    #########
    # write #
    #########
    def write(self, obj, value):
        """
        Writes a value to a simulator object, splitting it across an unpacked array as if it were packed.

        Args:
            obj (SimHandleBase): The simulator object.
            value (Logic): The value.
        """
        if isinstance(obj, ArrayObject):
            i = 0

            for elem in obj:
                self.write(elem, Logic(value.binstr[i:i + self.width(elem)]))
                i += self.width(elem)
        else:
            obj.value = Immediate(LogicArray(value.binstr))

    #########
    # watch #
    #########
    def watch(self, obj):
        """
        Returns triggers that fire on a change of a simulator object, one per element for an unpacked array.

        Args:
            obj (SimHandleBase): The simulator object.

        Returns:
            list: The ValueChange triggers.
        """
        triggers = []

        if isinstance(obj, ArrayObject):
            for elem in obj:
                triggers += self.watch(elem)
        else:
            triggers.append(cocotb.triggers.ValueChange(obj))

        return triggers

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, e.g. {"clk": 1, "d": 8}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return dict(self._inputs)

    ###########
    # outputs #
    ###########
    def outputs(self):
        """
        Returns the output ports, e.g. {"q": 8}.

        Returns:
            dict: Each output name mapped to its width in bits.
        """
        return dict(self._outputs)

    ########
    # sync #
    ########
    def sync(self, handles):
        """
        Writes each input's handle value to the DUT if it differs, then sets each output's handle from the DUT.

        Args:
            handles (dict): Each port name mapped to the Handle it is connected to.
        """
        for sig in self._inputs:
            if self.read(self._objs[sig]) != handles[sig].get():
                self.write(self._objs[sig], handles[sig].get())

        for sig in self._outputs:
            handles[sig].set(self.read(self._objs[sig]))

    #######
    # run #
    #######
    async def run(self, handles):
        """
        Keeps the DUT and the handles in sync, resyncing on any input or output change.

        Args:
            handles (dict): Each port name mapped to the Handle it is connected to.
        """
        await cocotb.triggers.ReadWrite()

        self.sync(handles)

        while True:
            triggers = []

            for sig in self._inputs:
                triggers.append(handles[sig].change())

            for sig in self._outputs:
                triggers += self.watch(self._objs[sig])

            await cocotb.triggers.First(*triggers)

            self.sync(handles)
