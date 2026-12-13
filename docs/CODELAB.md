# QNX Deadline Lens — Codelab

Prove your QNX 8.0 build is real, and check that its timing stays in budget.

## What you need

- QNX 8.0 with QNX SDP 8.0 and the `qcc` toolchain (aarch64 / x86_64)
- A QNX target: QEMU or Raspberry Pi 5
- Python on your host (Windows, macOS, or Linux)

## Step 1 — Get the project

Download `qnx-deadline-lens.zip` from this repository and extract it. It contains the host tool source, the example QNX target app (`sensor_service.c`, using QNX native IPC with `SCHED_FIFO` POSIX scheduling), timing logs, and tests.

## Step 2 — Install the host tool

```bash
pip install -e .
```

## Step 3 — Scan for QNX evidence and analyze timing

```bash
qnx-deadline-lens examples/qnx-target-app --timing examples/logs/qemu-pass.csv --out report.md
```

The tool scans the project for genuine QNX evidence (not just README mentions) and analyzes the timing CSV for jitter, utilization, headroom, and deadline misses.

## Step 4 — Read the report

Open `report.md` (Markdown, HTML, and JSON output are supported). Check the evidence score and the timing headroom: average latency can look fine while jitter eats the deadline budget.

## Step 5 — Use it in CI

Exit code `0` means pass and `2` means fail, so a timing regression or missing QNX evidence can fail your pipeline automatically. Try the fail log in `examples/logs/` and watch the exit code change.

## Step 6 — Run the tests

```bash
pytest
```

## Next steps

Capture timing logs from your own QNX target on QEMU or Raspberry Pi 5 and feed them to the tool the same way.
