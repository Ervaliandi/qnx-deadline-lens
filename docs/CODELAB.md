# Codelab: Prove your QNX 8.0 build is real-time ready in 10 minutes

Audience: QNX 8.0 developers (QNX Everywhere / SDP 8.0) shipping to QEMU, Raspberry Pi 5, aarch64 or x86_64.

1. **Get the tool** — clone this repo, `python3 -m pip install -e .` (host: Linux/macOS/Windows, Python 3.9+).
2. **Scan the example target app** — `qnx-deadline-lens examples/qnx-target-app --out report.md`. Open the report: every evidence row names the file and line where `qcc`, `sys/neutrino.h`, `MsgReceive`, `name_attach` and `SCHED_FIFO` live. That table is what reviewers mean by "genuine QNX connection".
3. **Analyze timing** — add `--timing examples/logs/qemu-pass.csv`. Read per-thread headroom: the 1 ms sensor loop uses ~320 us mean, leaving ~650 us of slack.
4. **Catch a miss** — rerun with `qemu-deadline-miss.csv`. Verdict flips to FAIL, exit code 2, and the risk list names the offending thread. Wire that exit code into CI so a timing regression breaks the build, not the product.
5. **Use your own project** — point the scanner at your tree; emit CSV rows from your QNX target/QEMU instrumentation (`thread,priority,period_us,exec_us,jitter_us,deadline_us`) and repeat step 3.
6. **Build for the target** — source the SDP 8.0 environment and `make` in `examples/qnx-target-app` to cross-compile with `qcc` for aarch64/x86_64.

You now have reproducible evidence of both QNX targeting and real-time budget compliance.
