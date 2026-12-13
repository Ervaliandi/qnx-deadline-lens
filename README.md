# QNX Deadline Lens

A host tool that proves your QNX 8.0 build is real — and that its timing stays in budget.

QNX Deadline Lens scans a project for genuine QNX evidence and analyzes timing CSV logs for jitter, utilization, headroom, and deadline misses. It writes Markdown, HTML, and JSON reports and uses CI-friendly exit codes (0 for pass, 2 for fail). The included example `sensor_service.c` uses QNX native IPC with `SCHED_FIFO` POSIX scheduling.

The project archive `qnx-deadline-lens.zip` in this repository contains the source, examples, tests, and codelab. Download and extract it to run the tool.

## Build and run

Target: QNX 8.0 with QNX SDP 8.0 and the `qcc` toolchain (aarch64 / x86_64), on QEMU or Raspberry Pi 5. The host tool itself runs on Windows, macOS, or Linux.

```bash
pip install -e .
qnx-deadline-lens examples/qnx-target-app --timing examples/logs/qemu-pass.csv --out report.md
```

## Built with

- Python
- QNX SDP 8.0
- qcc
- QNX native IPC
- POSIX scheduling
- pytest

## Category

Developer Tooling & Host Tools

## Demo

https://youtu.be/ZJjvGHy_KY8

## License

MIT — see `LICENSE`.
