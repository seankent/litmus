###########
# imports #
###########
from litmus import Delay
from litmus import Send
from litmus import Sequence

############
# sequence #
############
sequence = Sequence()

sequence.chain([
    Send("reset", {"rst": "1'b1"}),
    Send("reset", {"rst": "1'b0"}),
    Send("write", {"wr_data": "8'ha0"}),
    Send("write", {"wr_data": "8'ha1"}),
    Send("write", {"wr_data": "8'ha2"}),
    Send("write", {"wr_data": "8'ha3"}),
    Delay(1),
    Send("write", {"wr_data": "8'ha4"}),
    Send("write", {"wr_data": "8'ha5"}),
    Send("write", {"wr_data": "8'ha6"}),
    Send("write", {"wr_data": "8'ha7"}),
    Delay(2),
    Send("write", {"wr_data": "8'ha8"}),
    Send("write", {"wr_data": "8'ha9"}),
    Send("write", {"wr_data": "8'haa"}),
    Send("write", {"wr_data": "8'hab"}),
    Delay(1),
    Send("write", {"wr_data": "8'hac"}),
    Send("write", {"wr_data": "8'had"}),
    Send("write", {"wr_data": "8'hae"}),
    Send("write", {"wr_data": "8'haf"}),
])
