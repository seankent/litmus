###########
# imports #
###########
from litmus.item import Item


#########
# Delay #
#########
class Delay(Item):

    ############
    # __init__ #
    ############
    def __init__(self, cycles):
        """
        Constructs a Delay item.

        Args:
            cycles (int): The number of cycles to wait, at least 1.
        """
        if cycles < 1:
            raise ValueError(f"Delay must be at least 1 cycle, got {cycles}.")

        self._cycles = cycles

    ##########
    # cycles #
    ##########
    @property
    def cycles(self):
        """
        Returns the number of cycles to wait.

        Returns:
            int: The number of cycles.
        """
        return self._cycles

    ###########
    # __str__ #
    ###########
    def __str__(self):
        """
        Returns the delay, e.g. delay(2).

        Returns:
            str: The delay.
        """
        return f"delay({self._cycles})"

    ############
    # __repr__ #
    ############
    def __repr__(self):
        """
        Returns the constructor call, e.g. Delay(2).

        Returns:
            str: The constructor call.
        """
        return f"Delay({self._cycles!r})"
