###########
# imports #
###########
from litmus.component import Component
from litmus.logic import Logic
import cocotb.triggers

###########
# Machine #
###########
class Machine(Component):

    #########
    # clock #
    #########
    def clock(self):
        """
        Returns the name of the clock input, e.g. "clk".

        Returns:
            str: The clock input's name.
        """
        return "clk"

    ###########
    # default #
    ###########
    def default(self):
        """
        Returns every output at x, e.g. {"y": 8'bxxxxxxxx}.

        Returns:
            dict: Each output name mapped to an all-x Logic of its width.
        """
        outputs = {}

        for sig in self.outputs():
            outputs[sig] = Logic("x" * self.outputs()[sig])

        return outputs

    ########
    # eval #
    ########
    def eval(self, inputs):
        """
        Returns the outputs for the current inputs, without changing any state.

        Args:
            inputs (dict): Each input name mapped to its current Logic value.

        Returns:
            dict: Each output name mapped to a Logic value.
        """
        return self.default()

    ########
    # step #
    ########
    def step(self, inputs):
        """
        Advances the state at a rising clock edge.

        Args:
            inputs (dict): Each input name mapped to its Logic value sampled at the edge.
        """
        pass

    ########
    # done #
    ########
    def done(self):
        """
        Returns True once the machine has finished, which ends the run.

        Returns:
            bool: True once the machine has finished.
        """
        return False

    #######
    # run #
    #######
    async def run(self, handles):
        """
        Runs the machine, evaluating on input changes and stepping on each rising clock edge until done.

        Args:
            handles (dict): Each port name mapped to the Handle it is connected to.
        """
        if self.clock() not in self.inputs():
            raise ValueError(f"clock '{self.clock()}' is not an input.")

        await cocotb.triggers.ReadWrite()

        while True:
            inputs = {}

            for sig in self.inputs():
                inputs[sig] = handles[sig].get()

            outputs = self.eval(inputs)

            if outputs.keys() != self.outputs().keys():
                for sig in outputs:
                    if sig not in self.outputs():
                        raise ValueError(f"eval returned unknown output '{sig}'.")

                for sig in self.outputs():
                    if sig not in outputs:
                        raise ValueError(f"eval did not return output '{sig}'.")

            for sig in outputs:
                handles[sig].set(outputs[sig])

            triggers = []

            for sig in self.inputs():
                if sig != self.clock():
                    triggers.append(handles[sig].change())

            edge = handles[self.clock()].rising()
            triggers.append(edge)

            trigger = await cocotb.triggers.First(*triggers)

            if trigger is edge:
                inputs = {}

                for sig in self.inputs():
                    inputs[sig] = handles[sig].get()

                self.step(inputs)

                await cocotb.triggers.ReadWrite()

                if self.done():
                    return
