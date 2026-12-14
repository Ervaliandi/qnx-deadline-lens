# Devpost submission text (copy-paste)

## Project name
QNX Deadline Lens

## Tagline
A host tool that proves your QNX 8.0 build is real — and that its timing stays in budget.

## Category
Developer Tooling & Host Tools

## Description
Embedded reviews die on two questions: does this really build for QNX, and will it miss its deadlines in the field? QNX Deadline Lens answers both.

It is a host-based developer tool (Linux/macOS/Windows) for software targeting QNX 8.0 (QNX Everywhere, SDP 8.0) on QEMU, Raspberry Pi 5, aarch64 and x86_64. First, it scans a project tree for genuine QNX build evidence — qcc toolchain references, QNX headers such as sys/neutrino.h and sys/dispatch.h, native APIs including MsgReceive, ChannelCreate, name_attach, pulses and TimerCreate, plus buildfiles and target configuration — and scores the connection. Merely naming QNX in a README does not pass: toolchain/build evidence plus API/header evidence is required. Second, it analyzes scheduling/timing logs (CSV) in QEMU/target capture format, reporting per-thread execution mean/max, jitter, utilization, headroom and deadline misses, and flagging duplicate priorities and rate-monotonic utilization risk. It emits Markdown/HTML reports, a JSON summary, and CI exit codes (0 pass, 2 fail).

The repo includes an example QNX 8.0 target application — a real-time sensor service using QNX native message passing, timer pulses and SCHED_FIFO priorities — with a qcc Makefile for aarch64 and x86_64, sample timing logs in QEMU-capture format (one passing, one with an injected deadline miss), automated tests, and a codelab tutorial.

Evidence of QNX use: examples/qnx-target-app/sensor_service.c (sys/neutrino.h, name_attach, MsgReceive/MsgReply, TimerCreate, SCHED_FIFO), examples/qnx-target-app/Makefile (qcc -Vgcc_ntoaarch64le / -Vgcc_ntox86_64, SDP 8.0), src/qnx_deadline_lens/cli.py (QNX evidence patterns and timing analysis), docs/CODELAB.md (tutorial).

Build/run: host tool — python3 -m pip install -e . then qnx-deadline-lens examples/qnx-target-app --timing examples/logs/qemu-pass.csv --out report.md --html report.html. Target app — install free QNX SDP 8.0 via QNX Everywhere, source qnxsdp-env.sh, make in examples/qnx-target-app, run on QEMU or Raspberry Pi 5. QNX version 8.0; toolchain qcc (SDP 8.0); targets QEMU/Raspberry Pi 5/aarch64/x86_64.

Built new during the hackathon submission period.

## Built with
Python, QNX SDP 8.0, qcc, QNX native IPC, POSIX scheduling, pytest, Markdown/HTML

## Links needed at submit time
- Public repo URL (GitHub/GitLab/Bitbucket, MIT license visible in About)
- YouTube demo video URL (<3 min, public)
- Codelab URL: repo docs/CODELAB.md (bonus prize field)
