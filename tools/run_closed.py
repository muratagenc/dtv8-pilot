"""Closed-book team arm: prepared folders only, no dataset access in this process, separate dtv8 home without web tools."""
import json, subprocess, sys, time
from pathlib import Path
DTV8 = Path.home() / "swhouse/projects/dtv8/dtv8.py"
HOME = Path.home() / ".config/dtv8-pilotcb"
OFF = "qwen,haiku,fable,gemini-hydrogen,gemini-carbon"
BRIEF = ("Implement the function in solution.py so that it does exactly what its docstring says. Keep the signature and "
         "the function name. Edit only solution.py; standard library only. CLOSED BOOK: work only from the docstring and "
         "its examples. Do not search for this problem, its source, a dataset or reference tests anywhere (files or web); "
         "reason about the examples and edge cases yourself.")
proj = Path(sys.argv[1]); out = Path(sys.argv[2])
t0 = time.time()
p = subprocess.run([sys.executable, str(DTV8), str(proj), "--home", str(HOME), "--ask", BRIEF, "--rounds", "1",
                    "--consensus", "--build", "--off", OFF, "--json"], capture_output=True, text=True, timeout=3600)
secs = time.time() - t0
try:
    res = json.loads(p.stdout)
except Exception:  # noqa: BLE001
    res = {"raw_tail": p.stdout[-800:], "stderr_tail": p.stderr[-800:]}
task = proj.name.replace("_", "/")
rec = {"arm": "TC", "task": task, "secs": round(secs, 1), "rc": p.returncode, "dtv8": res, "code": (proj / "solution.py").read_text()}
with open(out, "a") as f:
    f.write(json.dumps(rec) + "\n")
print(task, rec["secs"], p.returncode, flush=True)
