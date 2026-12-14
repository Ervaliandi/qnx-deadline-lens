# QNX SDP 8.0 build (QNX Everywhere). Source the SDP environment first:
#   source ~/qnx800/qnxsdp-env.sh
# Targets: aarch64 (Raspberry Pi 5 / QEMU virt) and x86_64 (QEMU).
CC      = qcc
CFLAGS  = -Wall -O2 -D_QNX_SOURCE
LDFLAGS = -lm
TARGETS = sensor_service_aarch64 sensor_service_x86_64

all: $(TARGETS)
sensor_service_aarch64: sensor_service.c
	$(CC) -Vgcc_ntoaarch64le $(CFLAGS) -o $@ $< $(LDFLAGS)
sensor_service_x86_64: sensor_service.c
	$(CC) -Vgcc_ntox86_64 $(CFLAGS) -o $@ $< $(LDFLAGS)
clean:
	rm -f $(TARGETS)
