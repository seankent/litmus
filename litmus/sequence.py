###########
# imports #
###########
from litmus.directed_acyclic_graph import DirectedAcyclicGraph
from litmus.item import Item
import copy


############
# Sequence #
############
class Sequence:

    ############
    # __init__ #
    ############
    def __init__(self):
        """
        Constructs an empty Sequence.
        """
        self._graph = DirectedAcyclicGraph()

    ###########
    # listify #
    ###########
    def listify(self, us):
        """
        Returns the argument as a list, wrapping a single item, e.g. [u].

        Args:
            us (Item | list | tuple | set): One item or a collection of items.

        Returns:
            list: The items.
        """
        if isinstance(us, (list, tuple, set)):
            return list(us)
        else:
            return [us]

    #######
    # add #
    #######
    def add(self, us):
        """
        Adds one or more items, skipping any already present.

        Args:
            us (Item | list | tuple | set): One item or a collection of items.
        """
        for u in self.listify(us):
            if not isinstance(u, Item):
                raise TypeError(f"Expected an Item, got {type(u).__name__}.")

            if u not in self._graph:
                self._graph.add_vertex(u)

    ########
    # then #
    ########
    def then(self, us, vs):
        """
        Adds an ordering so that every item in us comes before every item in vs, adding any missing items.

        Args:
            us (Item | list | tuple | set): The items that come first.
            vs (Item | list | tuple | set): The items that come after.
        """
        us = self.listify(us)
        vs = self.listify(vs)

        self.add(us)
        self.add(vs)

        for u in us:
            for v in vs:
                self._graph.add_edge(u, v)

    #########
    # chain #
    #########
    def chain(self, us):
        """
        Adds items in order, each coming before the next, e.g. chain([a, b, c]).

        Args:
            us (list): The items, in order.
        """
        us = self.listify(us)

        for u in us:
            self.add(u)

        for i in range(1, len(us)):
            self.then(us[i - 1], us[i])

    #########
    # empty #
    #########
    def empty(self):
        """
        Returns True if the sequence has no items.

        Returns:
            bool: True if the sequence has no items.
        """
        return self._graph.empty()

    #########
    # items #
    #########
    def items(self):
        """
        Returns every item in the sequence.

        Returns:
            list: The items.
        """
        return list(self._graph.vertices())

    #########
    # ready #
    #########
    def ready(self):
        """
        Returns the items with no dependencies left ahead of them.

        Returns:
            list: The ready items.
        """
        return list(self._graph.sources())

    ##########
    # retire #
    ##########
    def retire(self, us):
        """
        Removes one or more ready items.

        Args:
            us (Item | list | tuple | set): One item or a collection of items, each of which must be ready.
        """
        us = self.listify(us)

        for u in us:
            if self._graph.indegree(u) != 0:
                raise ValueError(f"{u} is not eligible to be retired, it still has dependencies.")

        for u in us:
            self._graph.remove_vertex(u)

    ########
    # copy #
    ########
    def copy(self):
        """
        Returns a deep copy of the sequence.

        Returns:
            Sequence: The copy.
        """
        return copy.deepcopy(self)
