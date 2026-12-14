# QNX Deadline Lens

**A host tool that proves your QNX 8.0 build is real — and that its timing stays in budget.**

Built for the QNX Global Hackathon (Developer Tooling & Host Tools). Runs on Linux/macOS/Windows hosts; supports software targeting **QNX 8.0 (QNX Everywhere, SDP 8.0)** on **QEMU, Raspberry Pi 5, aarch64 and x86_64**.

## Why
Two questions kill embedded reviews: *"Does this really build for QNX?"* and *"Will it miss its deadlines in the field?"* Deadline Lens answers both in one CI-friendly report.

## What it does
1. **Evidence scan** — walks your project tree and finds genuine QNX connection: `qcc` toolchain references, QNX headers (`sys/neutrino.h`, `sys/dispatch.h`), native APIs (`MsgSend`, `ChannelCreate`, `name_attach`, pulses, `TimerCreate`), buildfiles and target configuration. A README that merely says "QNX" scores low; toolchain + API/header evidence is required for a genuine-connection pass.
2. **Timing analysis** — parses scheduling logs (CSV: `thread,priority,period_us,exec_us,jitter_us,deadline_us`) in QEMU/target capture format, then reports per-thread exec mean/max, jitter, utilization, headroom, deadline misses, duplicate-priority and rate-monotonic (69%) risks.
3. **Reports + CI gate** — Markdown and HTML reports, JSON summary, exit code `0` pass / `2` fail.

## Quick start (host)
```bash
python3 -m pip install -e .          # or just use PYTHONPATH=src
qnx-deadline-lens examples/qnx-target-app --timing examples/logs/qemu-pass.csv --out report.md --html report.html
echo $?                              # 0 = pass
qnx-deadline-lens examples/qnx-target-app --timing examples/logs/qemu-deadline-miss.csv --out report2.md
echo $?                              # 2 = deadline miss caught
```

## Building the example target app for QNX 8.0
1. Install free QNX SDP 8.0 via QNX Everywhere, then `source ~/qnx800/qnxsdp-env.sh`.
2. `cd examples/qnx-target-app && make` — builds with `qcc -Vgcc_ntoaarch64le` and `qcc -Vgcc_ntox86_64`.
3. Run on QEMU (aarch64 virt or x86_64) or Raspberry Pi 5; instrument your loops to emit the CSV timing format above.

Toolchain: QNX SDP 8.0 `qcc`. QNX version: 8.0. Targets: QEMU, Raspberry Pi 5, aarch64, x86_64.

## Repository layout
Source lives directly in this repo — no archive to unpack:
- `src/qnx_deadline_lens/` — the host tool (CLI + analysis)
- `tests/` — test suite
- `examples/qnx-target-app/` — example QNX 8.0 target app (`sensor_service.c`, Makefile)
- `examples/logs/` — sample QEMU timing logs (pass + deadline-miss)
- `docs/` — codelab, demo script, Devpost text

## Tests
```bash
python3 -m pytest tests/ -q
```

## License
MIT — see LICENSE.
