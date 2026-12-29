"""Make a releasable copy of E1's raw data: results/raw -> results/release/raw (the original is never changed).

- Local work paths become <WORK>/ and home paths become <HOME>/.
- The D8/terse sidecar field "key" (dtv8's 24-hex content hash of a turn, not a credential) is renamed "turn_hash",
  so secret scanners do not flag it.
- Then the copy is checked: no home/tmp paths, no e-mail addresses, nothing that looks like an API key. Any hit ->
  exit 1 and the release copy is removed.
Usage: python3 e1/tools/sanitize_e1.py [results_dir]
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

E1 = Path(__file__).resolve().parents[1]
SUBS = [
    (re.compile(r"/tmp/claude-\d+/s/[0-9]+/scratchpad/e1work/"), "<WORK>/"),
    (re.compile(r"/tmp/claude-\d+/[^\s\"']*"), "<TMP>"),
    (re.compile(r"/home/[a-z_][a-z0-9_-]*/"), "<HOME>/"),
]
BAD = re.compile(
    r"/home/[a-z]|/tmp/claude|[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}"
    r"|sk-[A-Za-z0-9_-]{16,}|xai-[A-Za-z0-9]{16,}|AIza[0-9A-Za-z_-]{20,}|ghp_[A-Za-z0-9]{20,}|pypi-[A-Za-z0-9_-]{20,}")
ALLOWED_EMAILS = {"noreply@anthropic.com"}


def clean_text(s: str) -> str:
    for rx, rep in SUBS:
        s = rx.sub(rep, s)
    return s


def clean_sidecar(s: str) -> str:
    out = []
    for line in s.splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        if "key" in row:
            row = {("turn_hash" if k == "key" else k): v for k, v in row.items()}
        out.append(json.dumps(row, ensure_ascii=False))
    return clean_text("\n".join(out) + "\n")


def problems(root: Path) -> list[str]:
    hits = []
    for f in sorted(p for p in root.rglob("*") if p.is_file()):
        for n, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
            for m in BAD.finditer(line):
                if m.group(0) not in ALLOWED_EMAILS:
                    hits.append(f"{f.relative_to(root)}:{n}: {m.group(0)[:12]}...")
    return hits


def main() -> int:
    results = Path(sys.argv[1]) if len(sys.argv) > 1 else E1 / "results"
    src, dst = results / "raw", results / "release" / "raw"
    if dst.exists():
        shutil.rmtree(dst)
    for f in sorted(p for p in src.rglob("*") if p.is_file()):
        if f.name.endswith(".lock"):
            continue
        out = dst / f.relative_to(src)
        out.parent.mkdir(parents=True, exist_ok=True)
        text = f.read_text(errors="replace")
        out.write_text(clean_sidecar(text) if f.name.endswith(".d8.jsonl") else clean_text(text))
    hits = problems(dst)
    if hits:
        print("NOT releasable, remaining hits:\n  " + "\n  ".join(hits[:20]))
        shutil.rmtree(dst)
        return 1
    print(f"release copy OK: {sum(1 for p in dst.rglob('*') if p.is_file())} files in {dst}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
