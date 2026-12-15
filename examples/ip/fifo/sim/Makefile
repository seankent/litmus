LITMUS_ROOT = $(PWD)/../../../..

include $(LITMUS_ROOT)/examples/ip/fifo/deps.mk

TOPLEVEL = fifo
COMPILE_ARGS += -Pfifo.WIDTH=8 -Pfifo.DEPTH=4

include $(LITMUS_ROOT)/examples/mk/sim.mk
