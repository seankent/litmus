###########
# imports #
###########
from litmus.handle import Handle
from litmus.logic import Logic
import cocotb.triggers


#############
# Testbench #
#############
class Testbench:

    ############
    # __init__ #
    ############
    def __init__(self):
        """
        Constructs a testbench.
        """
        self._components = {}
        self._nets = {}
        self._conns = {}
        self._ties = {}

    #######
    # add #
    #######
    def add(self, name, component):
        """
        Adds a component.

        Args:
            name (str): The component name, used as the prefix in port paths, e.g. "dut".
            component (Component): The component to add.
        """
        if name in self._components:
            raise ValueError(f"Duplicate component name '{name}'.")

        for sig in component.inputs():
            if sig in component.outputs():
                raise ValueError(f"{name}: '{sig}' is both an input and an output.")

        self._components[name] = component

    #######
    # net #
    #######
    def net(self, net, width):
        """
        Adds a net.

        Args:
            net (str): The net name, e.g. "rd_valid".
            width (int): The width in bits.
        """
        if net in self._nets:
            raise ValueError(f"Duplicate net '{net}'.")

        self._nets[net] = Handle(width)

    ########
    # conn #
    ########
    def conn(self, path, net):
        """
        Connects a port to a net.

        Args:
            path (str): The port as <component>.<port>, e.g. "dut.rd_valid".
            net (str): The net name.
        """
        name, sig = path.split(".", 1)

        if name not in self._components:
            raise ValueError(f"{path}: unknown component '{name}'.")

        if sig in self._components[name].outputs():
            width = self._components[name].outputs()[sig]
        elif sig in self._components[name].inputs():
            width = self._components[name].inputs()[sig]
        else:
            raise ValueError(f"{path}: '{name}' has no port '{sig}'.")

        if net not in self._nets:
            raise ValueError(f"{path}: unknown net '{net}'.")

        if width != len(self._nets[net]):
            raise ValueError(f"{path}: width {width} does not match net '{net}' width {len(self._nets[net])}.")

        if path in self._conns:
            raise ValueError(f"{path}: already connected to '{self._conns[path]}'.")

        self._conns[path] = net

    #######
    # tie #
    #######
    def tie(self, net, value):
        """
        Ties a net to a constant value.

        Args:
            net (str): The net name.
            value (Logic | str): The value, or a literal such as "1'b1".
        """
        if isinstance(value, str):
            value = Logic.from_literal(value)

        if net not in self._nets:
            raise ValueError(f"Unknown net '{net}'.")

        if len(value) != len(self._nets[net]):
            raise ValueError(f"{net}: width {len(value)} does not match net width {len(self._nets[net])}.")

        if net in self._ties:
            raise ValueError(f"{net}: already tied to {self._ties[net]}.")

        self._ties[net] = value

    ########
    # dump #
    ########
    def dump(self):
        """
        Returns each component's dump, e.g. {"monitor": {"log": [...]}}.

        Returns:
            dict: Each component name mapped to its dump.
        """
        dump = {}

        for name in self._components:
            dump[name] = self._components[name].dump()

        return dump

    #######
    # run #
    #######
    async def run(self):
        """
        Runs every component until the first one returns.
        """
        for name in self._components:
            for sig in self._components[name].inputs():
                if f"{name}.{sig}" not in self._conns:
                    raise ValueError(f"{name}.{sig}: input is not connected.")

        for net in self._nets:
            drivers = []

            for path in self._conns:
                if self._conns[path] == net:
                    name, sig = path.split(".", 1)

                    if sig in self._components[name].outputs():
                        drivers.append(path)

            if net in self._ties:
                drivers.append("tie")

            if len(drivers) != 1:
                raise ValueError(f"{net}: expected exactly one driver, got {drivers}.")

        for net in self._ties:
            self._nets[net].set(self._ties[net])

        handles = {}

        for name in self._components:
            handles[name] = {}

        for path in self._conns:
            name, sig = path.split(".", 1)
            handles[name][sig] = self._nets[self._conns[path]]

        coros = []

        for name in self._components:
            coros.append(self._components[name].run(handles[name]))

        await cocotb.triggers.select(*coros)
