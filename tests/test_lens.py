
import sys; sys.path.insert(0,"src")
from qnx_deadline_lens.cli import scan_evidence, analyze_timing, main
def test_evidence_finds_genuine_qnx():
    ev=scan_evidence("examples/qnx-target-app")
    assert ev["genuine_qnx_connection"] and ev["score"]>=60, ev
def test_timing_pass():
    tm=analyze_timing("examples/logs/qemu-pass.csv")
    assert tm["verdict"] in ("PASS","WARN") and tm["misses"]==0, tm
def test_timing_miss_fails():
    tm=analyze_timing("examples/logs/qemu-deadline-miss.csv")
    assert tm["verdict"]=="FAIL" and tm["misses"]>=1, tm
def test_cli_exit_codes(tmp_path):
    assert main(["examples/qnx-target-app","--timing","examples/logs/qemu-pass.csv","--out",str(tmp_path/"r.md")])==0
    assert main(["examples/qnx-target-app","--timing","examples/logs/qemu-deadline-miss.csv","--out",str(tmp_path/"r2.md")])==2
