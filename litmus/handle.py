###########
# imports #
###########
from litmus.logic import Logic
import cocotb.triggers


##########
# Handle #
##########
class Handle:

    ############
    # __init__ #
    ############
    def __init__(self, width = 1):
        """
        Constructs a handle holding an all-x value.

        Args:
            width (int): The width in bits.
        """
        self._value = Logic("x"*width)
        self._change_event = cocotb.triggers.Event()
        self._rising_event = cocotb.triggers.Event()
        self._falling_event = cocotb.triggers.Event()

    ###########
    # __len__ #
    ###########
    def __len__(self):
        """
        Returns the width in bits.

        Returns:
            int: The width in bits.
        """
        return len(self._value)

    #######
    # get #
    #######
    def get(self):
        """
        Returns the current value.

        Returns:
            Logic: The current value.
        """
        return self._value

    #######
    # set #
    #######
    def set(self, value):
        """
        Sets the value, firing change, rising and falling events as they apply.

        Args:
            value (Logic): The new value, which must match the width.
        """
        if len(value) != len(self._value):
            raise ValueError(f"Expected width {len(self._value)}, got {len(value)}.")

        if value == self._value:
            return

        self._value = value

        event = self._change_event
        self._change_event = cocotb.triggers.Event()
        event.set()

        if value == Logic("1"):
            event = self._rising_event
            self._rising_event = cocotb.triggers.Event()
            event.set()

        if value == Logic("0"):
            event = self._falling_event
            self._falling_event = cocotb.triggers.Event()
            event.set()

    ##########
    # change #
    ##########
    def change(self):
        """
        Returns a trigger that fires on the next change of value.

        Returns:
            Trigger: Fires on the next change.
        """
        return self._change_event.wait()

    ##########
    # rising #
    ##########
    def rising(self):
        """
        Returns a trigger that fires on the next change to 1.

        Returns:
            Trigger: Fires on the next change to 1.
        """
        return self._rising_event.wait()

    ###########
    # falling #
    ###########
    def falling(self):
        """
        Returns a trigger that fires on the next change to 0.

        Returns:
            Trigger: Fires on the next change to 0.
        """
        return self._falling_event.wait()
