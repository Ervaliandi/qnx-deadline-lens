
"""QNX Deadline Lens - host tool for QNX 8.0 projects.

1) Evidence scan: finds genuine QNX build evidence in a project tree
   (qcc toolchain refs, QNX headers/APIs, buildfiles, target config).
2) Timing analysis: parses scheduling logs (CSV) from a QNX target/QEMU
   and flags deadline misses, jitter and risky thread priorities.
Outputs Markdown/HTML reports and CI exit codes (0 pass, 2 fail).
"""
import argparse, csv, html, json, os, re, statistics, sys
from pathlib import Path

QNX_PATTERNS = [
    ("toolchain", re.compile(r"\bqcc\b|QNX_HOST|QNX_TARGET|nto-aarch64|nto-x86_64|qnx-sdp|sdp8|QNX 8\.0", re.I)),
    ("header", re.compile(r"#include\s*[<\"](sys/neutrino\.h|sys/dispatch\.h|sys/siginfo\.h|hw/[^>\"]+|devctl\.h|sys/iofunc\.h)[>\"]")),
    ("api", re.compile(r"\b(MsgSend|MsgReceive|MsgReply|ChannelCreate|ConnectAttach|name_attach|dispatch_create|ThreadCtl|InterruptAttach|ClockPeriod|TimerCreate|pulse)\b")),
    ("buildfile", re.compile(r"(Makefile|common\.mk|qnx\.mk|build\.file|ifs|mkifs)", re.I)),
    ("target", re.compile(r"\b(QEMU|Raspberry Pi 5|aarch64|x86_64|BSP|board support)\b", re.I)),
    ("scheduling", re.compile(r"\b(sched_setscheduler|SCHED_FIFO|SCHED_RR|pthread_setschedparam|priority)\b")),
]
TEXT_EXT = {".c",".h",".cpp",".hpp",".mk",".txt",".md",".sh",".py",".toml",".cfg",".conf",".file",".json",".yaml",".yml",""}

def scan_evidence(root):
    hits=[]; files=0
    for p in sorted(Path(root).rglob("*")):
        if p.is_dir() or ".git" in p.parts: continue
        if p.suffix.lower() not in TEXT_EXT and p.name not in ("Makefile","common.mk"): continue
        try: text=p.read_text(errors="ignore")
        except OSError: continue
        files+=1
        for kind,pat in QNX_PATTERNS:
            for m in pat.finditer(text):
                line=text[:m.start()].count("\n")+1
                hits.append({"kind":kind,"file":str(p.relative_to(root)),"line":line,"match":m.group(0)[:80]})
                break
    kinds=sorted({h["kind"] for h in hits})
    # Genuine-connection score: need toolchain/build + API/header, not just README words
    strong = ("toolchain" in kinds or "buildfile" in kinds) and ("api" in kinds or "header" in kinds)
    score = min(100, len(kinds)*15 + (25 if strong else 0))
    return {"files_scanned":files,"kinds":kinds,"hits":hits,"genuine_qnx_connection":bool(strong),"score":score}

def analyze_timing(csv_path, deadline_us=None):
    rows=[]
    with open(csv_path, newline="") as f:
        for r in csv.DictReader(f):
            try:
                rows.append({"thread":r.get("thread","?"),"priority":int(float(r.get("priority",0))),
                    "period_us":float(r["period_us"]),"exec_us":float(r["exec_us"]),
                    "jitter_us":float(r.get("jitter_us",0)),
                    "deadline_us":float(r.get("deadline_us") or deadline_us or r["period_us"])})
            except (KeyError,ValueError,TypeError): continue
    if not rows: return {"samples":0,"error":"no valid rows (need thread,priority,period_us,exec_us[,jitter_us,deadline_us])"}
    misses=[r for r in rows if r["exec_us"]+r["jitter_us"]>r["deadline_us"]]
    by={}
    for r in rows: by.setdefault(r["thread"],[]).append(r)
    threads=[]
    for name,rs in sorted(by.items()):
        worst=max(rs,key=lambda x:x["exec_us"]+x["jitter_us"])
        threads.append({"thread":name,"priority":rs[0]["priority"],"samples":len(rs),
            "exec_mean_us":round(statistics.mean(x["exec_us"] for x in rs),1),
            "exec_max_us":max(x["exec_us"] for x in rs),
            "jitter_max_us":max(x["jitter_us"] for x in rs),
            "deadline_us":rs[0]["deadline_us"],
            "utilization_pct":round(100*statistics.mean(x["exec_us"] for x in rs)/rs[0]["period_us"],2),
            "misses":sum(1 for x in rs if x["exec_us"]+x["jitter_us"]>x["deadline_us"]),
            "headroom_us":round(worst["deadline_us"]-worst["exec_us"]-worst["jitter_us"],1)})
    total_util=round(sum(t["utilization_pct"] for t in threads),2)
    risks=[]
    if misses: risks.append(f"{len(misses)} deadline miss(es) - worst headroom {min(t['headroom_us'] for t in threads)} us")
    if total_util>69: risks.append(f"total utilization {total_util}% exceeds the 69% rate-monotonic safe bound")
    prios=[t["priority"] for t in threads]
    if len(prios)!=len(set(prios)): risks.append("duplicate thread priorities - ordering is scheduler-dependent")
    for t in threads:
        if t["jitter_max_us"]>0.25*t["deadline_us"]: risks.append(f"{t['thread']}: jitter {t['jitter_max_us']} us is >25% of its deadline")
    return {"samples":len(rows),"misses":len(misses),"miss_rate_pct":round(100*len(misses)/len(rows),2),
            "total_utilization_pct":total_util,"threads":threads,"risks":risks,
            "verdict":"FAIL" if misses else ("WARN" if risks else "PASS")}

def render_md(ev, tm, project):
    L=[f"# QNX Deadline Lens report - {project}","",
       f"**QNX evidence score: {ev['score']}/100** | genuine QNX connection: **{ev['genuine_qnx_connection']}** | files scanned: {ev['files_scanned']}","",
       "## QNX build evidence","| Kind | File | Line | Match |","|---|---|---|---|"]
    L+=[f"| {h['kind']} | `{h['file']}` | {h['line']} | `{h['match']}` |" for h in ev["hits"]] or ["| - | no evidence found | - | - |"]
    if tm:
        L+=["",f"## Timing analysis - verdict: **{tm.get('verdict','?')}**",
            f"Samples: {tm.get('samples',0)} | deadline misses: {tm.get('misses',0)} ({tm.get('miss_rate_pct',0)}%) | total utilization: {tm.get('total_utilization_pct',0)}%","",
            "| Thread | Prio | Samples | Exec mean/max (us) | Jitter max (us) | Deadline (us) | Util % | Misses | Headroom (us) |",
            "|---|---|---|---|---|---|---|---|---|"]
        L+=[f"| {t['thread']} | {t['priority']} | {t['samples']} | {t['exec_mean_us']}/{t['exec_max_us']} | {t['jitter_max_us']} | {t['deadline_us']} | {t['utilization_pct']} | {t['misses']} | {t['headroom_us']} |" for t in tm.get("threads",[])]
        if tm.get("risks"): L+=["","### Risks"]+[f"- {r}" for r in tm["risks"]]
    L+=["","Generated by QNX Deadline Lens (host tool for QNX 8.0 / QNX Everywhere, targets: QEMU, Raspberry Pi 5, aarch64, x86_64)."]
    return "\n".join(L)+"\n"

def render_html(md):
    body=html.escape(md)
    return f"<!doctype html><html><head><meta charset='utf-8'><title>QNX Deadline Lens</title><style>body{{font-family:system-ui;margin:2rem;background:#0b1020;color:#e8ecf8}}pre{{white-space:pre-wrap;background:#141b33;padding:1.5rem;border-radius:12px}}</style></head><body><pre>{body}</pre></body></html>"

def main(argv=None):
    ap=argparse.ArgumentParser(prog="qnx-deadline-lens",description="Prove a QNX 8.0 build is real and its timing stays in budget.")
    ap.add_argument("project",help="project directory to scan for QNX evidence")
    ap.add_argument("--timing",help="CSV scheduling log from QNX target/QEMU")
    ap.add_argument("--out",default="report.md",help="Markdown report path")
    ap.add_argument("--html",help="also write HTML report here")
    ap.add_argument("--json",action="store_true",help="print JSON summary")
    a=ap.parse_args(argv)
    ev=scan_evidence(a.project)
    tm=analyze_timing(a.timing) if a.timing else None
    md=render_md(ev,tm,a.project)
    Path(a.out).write_text(md)
    if a.html: Path(a.html).write_text(render_html(md))
    summary={"evidence_score":ev["score"],"genuine_qnx_connection":ev["genuine_qnx_connection"],
             "kinds":ev["kinds"],"timing_verdict":(tm or {}).get("verdict"),"report":a.out}
    print(json.dumps(summary,indent=2) if a.json else md)
    if not ev["genuine_qnx_connection"]: return 2
    if tm and tm.get("verdict")=="FAIL": return 2
    return 0

if __name__=="__main__": sys.exit(main())
