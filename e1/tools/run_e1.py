"""Study E1 runner: 6 tasks x 3 arms (english, terse, d8), one run at a time, in the pre-registered order.

Usage: python3 e1/tools/run_e1.py DTV8_DIR WORK_DIR [--only T1:d8] [--pilot]
Each run: fresh copy of e1/project into WORK_DIR/project, then
  dtv8.py WORK_DIR/project --ask TASK --rounds 4 --consensus --json --off <non-roster> --set memory=false <arm flags>
Wall time is measured here (whole process). One JSON line per run goes to e1/results/runs.jsonl (pilot runs to
e1/results/pilot.jsonl); the dtv8 session stats and the D8/terse sidecar are copied into e1/results/raw/.
"""
from __future__ import annotations
import json, shutil, subprocess, sys, time
from pathlib import Path

E1 = Path(__file__).resolve().parents[1]
ROSTER = ["grok", "grok-4.6", "sonnet", "gemini", "deepseek"]           # leader: grok (dtv8 config)
ARMS = {
    "english": [],
    "terse": ["--set", "lang_frozen=true", "--set", 'lang_frozen_form="terse"', "--set", 'lang_encoder="sonnet"',
              "--set", "lang_max_ratio=1.0"],   # v2 2026-12-29: no start ratio gate (each turn must still shrink)
    "d8": ["--set", "lang=true", "--set", "lang_frozen=true", "--set", 'lang_encoder="sonnet"',
           "--set", "lang_max_ratio=1.0"],
}
ORDER = ["english", "terse", "d8"]


def schedule():
    tasks = json.loads((E1 / "tasks.json").read_text())
    for i, t in enumerate(tasks):                     # Latin-square rotation: each arm in each position twice
        for k in range(3):
            yield t, ORDER[(i + k) % 3]


def run(dtv8: Path, work: Path, task: dict, arm: str, out: Path, home: Path) -> dict:
    proj = work / "project"
    shutil.rmtree(proj, ignore_errors=True)
    shutil.copytree(E1 / "project", proj)
    cfg = json.loads((home / "config.json").read_text())
    off = [n for n, a in cfg["agents"].items() if a.get("enabled") and n not in ROSTER]
    cmd = [sys.executable, str(dtv8 / "dtv8.py"), str(proj), "--ask", task["ask"], "--rounds", "4", "--consensus",
           "--json", "--off", ",".join(off), "--set", "memory=false", *ARMS[arm]]
    before = {p.name for p in (home / "sessions").glob("*")}
    t0 = time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=4 * 3600, cwd=str(work))
    secs = time.time() - t0
    try:
        res = json.loads(p.stdout)
    except ValueError:
        res = {"parse_error": p.stdout[-400:]}
    new = sorted(n for n in {p.name for p in (home / "sessions").glob("*")} - before)
    raw = out.parent / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    stats, sidecar_rows, lang_notes = {}, [], []
    for n in new:
        src = home / "sessions" / n
        dst = raw / f"{task['id']}-{arm}-{n}"
        if src.is_dir():
            shutil.copytree(src, dst, dirs_exist_ok=True)     # the frozen chunks of the session
        else:
            shutil.copy2(src, dst)
        if n.endswith(".state.json"):
            try:
                stats = json.loads(src.read_text()).get("stats", {})
            except ValueError:
                pass
        if n.endswith(".d8.jsonl"):
            sidecar_rows = [json.loads(x) for x in src.read_text().splitlines() if x.strip()]
        if n.endswith(".md"):
            lang_notes = [ln.strip() for ln in src.read_text().splitlines() if "lang_frozen o" in ln]
    row = {"task": task["id"], "arm": arm, "wall_s": round(secs, 1), "exit": p.returncode,
           "consensus": (res.get("consensus") if isinstance(res, dict) else None),
           "stats": stats, "prompt_bytes": sum(v.get("prompt_bytes", 0) for v in stats.values()),
           "output_bytes": sum(v.get("output_bytes", 0) for v in stats.values()),
           "calls": sum(v.get("calls", 0) for v in stats.values()),
           "encoded": sum(1 for r in sidecar_rows if r.get("ok")), "encode_failed": sum(1 for r in sidecar_rows if not r.get("ok")),
           "lang_notes": lang_notes, "sessions": new, "result_keys": sorted(res) if isinstance(res, dict) else [],
           "stderr_tail": p.stderr[-600:], "time": time.strftime("%Y-%m-%d %H:%M:%S")}
    with open(out, "a") as f:
        f.write(json.dumps(row) + "\n")
    return row


def main():
    dtv8, work = Path(sys.argv[1]).expanduser(), Path(sys.argv[2]).expanduser()
    pilot = "--pilot" in sys.argv
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    home = Path("~/.config/dtv8").expanduser()
    out = E1 / "results" / ("pilot.jsonl" if pilot else "runs.jsonl")
    done = set()
    if out.exists():
        done = {(r["task"], r["arm"]) for r in map(json.loads, out.read_text().splitlines()) if r.get("exit") == 0}
    work.mkdir(parents=True, exist_ok=True)
    for task, arm in schedule():
        if only and f"{task['id']}:{arm}" != only:
            continue
        if (task["id"], arm) in done and not pilot:
            continue                                  # resume after a crash: completed runs are not repeated
        print(f"{time.strftime('%H:%M:%S')} start {task['id']} {arm}", flush=True)
        r = run(dtv8, work, task, arm, out, home)
        print(f"{time.strftime('%H:%M:%S')} done {task['id']} {arm} exit={r['exit']} wall={r['wall_s']}s "
              f"calls={r['calls']} prompt={r['prompt_bytes']} encoded={r['encoded']} notes={r['lang_notes'][:1]}",
              flush=True)


if __name__ == "__main__":
    main()
