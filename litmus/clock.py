###########
# imports #
###########
from litmus.component import Component
from litmus.logic import Logic
import cocotb.triggers


#########
# Clock #
#########
class Clock(Component):

    ############
    # __init__ #
    ############
    def __init__(self, period = 10, unit = "ns"):
        """
        Constructs a clock.

        Args:
            period (int): The clock period.
            unit (str): The unit of the period, e.g. "ns".
        """
        self._period = period
        self._unit = unit

    ###########
    # outputs #
    ###########
    def outputs(self):
        """
        Returns the output ports, {"clk": 1}.

        Returns:
            dict: Each output name mapped to its width in bits.
        """
        return {"clk": 1}

    #######
    # run #
    #######
    async def run(self, handles):
        """
        Drives the clock.

        Args:
            handles (dict): Each port name mapped to the Handle it is connected to.
        """
        handles["clk"].set(Logic("0"))

        await cocotb.triggers.Timer(self._period, unit = self._unit)

        while True:
            handles["clk"].set(Logic("1"))

            await cocotb.triggers.Timer(self._period / 2, unit = self._unit)

            handles["clk"].set(Logic("0"))

            await cocotb.triggers.Timer(self._period / 2, unit = self._unit)
