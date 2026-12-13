#############
# Component #
#############
class Component:

    ##########
    # inputs #
    ##########
    def inputs(self):
        """
        Returns the input ports, e.g. {"clk": 1, "a": 8}.

        Returns:
            dict: Each input name mapped to its width in bits.
        """
        return {}

    ###########
    # outputs #
    ###########
    def outputs(self):
        """
        Returns the output ports, e.g. {"y": 8}.

        Returns:
            dict: Each output name mapped to its width in bits.
        """
        return {}

    ########
    # dump #
    ########
    def dump(self):
        """
        Returns what the component recorded during the run, e.g. {"log": [...]}.

        Returns:
            dict: The recorded data, empty if the component records nothing.
        """
        return {}

    #######
    # run #
    #######
    async def run(self, handles):
        """
        Runs the component, returning when it has finished.

        Args:
            handles (dict): Each port name mapped to the Handle it is connected to.
        """
        raise NotImplementedError
