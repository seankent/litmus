###############
# FifoChecker #
###############
class FifoChecker:

    #########
    # check #
    #########
    def check(self, dump):
        """
        """
        failures = []

        wr_log = dump["wr_monitor"]["log"]
        rd_log = dump["rd_monitor"]["log"]

        if len(wr_log) != len(rd_log):
            failures.append(f"rd_monitor: expected {len(wr_log)} entries, got {len(rd_log)}")

        for i in range(min(len(wr_log), len(rd_log))):
            wr_data = wr_log[i]["txn"]["wr_data"]
            rd_data = rd_log[i]["txn"]["rd_data"]

            if rd_data != wr_data:
                failures.append(f"rd_monitor[{i}] @ {rd_log[i]['time']} ns: expected {wr_data}, got {rd_data}")

        return failures
