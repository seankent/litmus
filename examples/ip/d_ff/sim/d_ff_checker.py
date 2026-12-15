###########
# imports #
###########
import litmus


##############
# DffChecker #
##############
class DffChecker:

    ############
    # __init__ #
    ############
    def __init__(self, width = 8, reset_value = 0):
        """
        """
        self.width = width
        self.reset_value = reset_value

    #########
    # check #
    #########
    def check(self, dump):
        """
        """
        failures = []

        q_expected = None

        for entry in dump["monitor"]["log"]:
            rst = entry["txn"]["rst"]
            en = entry["txn"]["en"]
            d = entry["txn"]["d"]
            q = entry["txn"]["q"]

            if q_expected is not None and q != q_expected:
                failures.append(f"@ {entry['time']} ns: expected {q_expected}, got {q}")

            if rst:
                q_expected = litmus.Logic.from_int(self.reset_value, self.width)
            elif en:
                q_expected = d

        return failures
