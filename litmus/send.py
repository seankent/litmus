###########
# imports #
###########
from litmus.item import Item
from litmus.logic import Logic


########
# Send #
########
class Send(Item):

    ############
    # __init__ #
    ############
    def __init__(self, itf, txn):
        """
        Constructs a Send item.

        Args:
            itf (str): The interface name, e.g. "write".
            txn (dict): Each signal mapped to a Logic or a Verilog literal, e.g. {"wr_data": "8'ha0"}.
        """
        self._itf = itf
        self._txn = {}

        for sig in txn:
            if isinstance(txn[sig], str):
                self._txn[sig] = Logic.from_literal(txn[sig])
            elif isinstance(txn[sig], Logic):
                self._txn[sig] = txn[sig]
            else:
                raise TypeError(f"{sig}: expected a Verilog literal or a Logic, got {type(txn[sig]).__name__}.")

    #######
    # itf #
    #######
    @property
    def itf(self):
        """
        Returns the interface name, e.g. "write".

        Returns:
            str: The interface name.
        """
        return self._itf

    #######
    # txn #
    #######
    @property
    def txn(self):
        """
        Returns the transaction, e.g. {"wr_data": 8'b10100000}.

        Returns:
            dict: Each signal mapped to its Logic value.
        """
        return dict(self._txn)

    ###########
    # __str__ #
    ###########
    def __str__(self):
        """
        Returns the interface and transaction, e.g. write{wr_data = 8'b10100000}.

        Returns:
            str: The interface and transaction.
        """
        txt = ""

        for sig in self._txn:
            if txt != "":
                txt += ", "

            txt += f"{sig} = {self._txn[sig]}"

        return f"{self._itf}{{{txt}}}"

    ############
    # __repr__ #
    ############
    def __repr__(self):
        """
        Returns the constructor call, e.g. Send('write', {'wr_data': 8'b10100000}).

        Returns:
            str: The constructor call.
        """
        return f"Send({self._itf!r}, {self._txn!r})"
