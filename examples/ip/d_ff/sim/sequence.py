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
    Send("write", {"d": "8'ha0"}),
    Send("write", {"d": "8'ha1"}),
    Send("write", {"d": "8'ha2"}),
    Send("write", {"d": "8'ha3"}),
    Delay(1),
    Send("write", {"d": "8'hb0"}),
    Delay(1),
    Send("write", {"d": "8'hb1"}),
    Delay(1),
    Send("write", {"d": "8'hb2"}),
    Delay(1),
    Send("write", {"d": "8'hb3"}),
])
