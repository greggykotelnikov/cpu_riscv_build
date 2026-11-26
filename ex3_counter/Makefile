# Run the test with:   make
# Remove build files:  make clean
#
# These variable names are for cocotb 2.x. For cocotb 1.x use TOPLEVEL and
# MODULE instead of COCOTB_TOPLEVEL and COCOTB_TEST_MODULES.
# Check the docs for the version you installed.

SIM ?= verilator
TOPLEVEL_LANG ?= verilog

VERILOG_SOURCES += $(shell pwd)/counter4.v

COCOTB_TOPLEVEL = counter4
COCOTB_TEST_MODULES = test_counter4

# Optional and NOT verified - check the cocotb and Verilator docs first:
# WAVES = 1                    # write a waveform file to open in Surfer

include $(shell cocotb-config --makefiles)/Makefile.sim
