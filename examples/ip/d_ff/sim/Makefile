LITMUS_ROOT = $(PWD)/../../../..

include $(LITMUS_ROOT)/examples/ip/d_ff/deps.mk

TOPLEVEL = d_ff
COMPILE_ARGS += -Pd_ff.WIDTH=8 -Pd_ff.RESET_VALUE=0

include $(LITMUS_ROOT)/examples/mk/sim.mk
