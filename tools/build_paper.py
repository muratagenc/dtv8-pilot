"""Build paper/paper.html and paper/paper.pdf from paper/paper.md (small Markdown subset, no dependencies).
Lines `![caption](figures/x.svg)` embed the SVG inline. PDF via headless Chrome/Chromium if present.
Usage: python3 tools/build_paper.py
"""
from __future__ import annotations
import html, re, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent / "paper"
CSS = """body{font-family:Georgia,serif;max-width:760px;margin:40px auto;line-height:1.5;color:#111;padding:0 16px}
h1{font-size:1.6em;text-align:center}h2{font-size:1.25em;margin-top:1.6em}h3{font-size:1.05em}
table{border-collapse:collapse;margin:12px 0;font-size:.92em}td,th{border:1px solid #999;padding:4px 8px}
th{background:#eee}code{font-size:.9em}figure{margin:18px 0;text-align:center}figcaption{font-size:.9em;color:#333}
.authors{text-align:center;font-style:italic}@media print{body{margin:0 auto}figure{break-inside:avoid}}"""


def inline(s: str) -> str:
    s = html.escape(s, quote=False)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\[([^\]]+)\]\((https?://[^)]+)\)", r'<a href="\2">\1</a>', s)


def convert(md: str) -> str:
    out, para, lst, tbl = [], [], [], []
    def flush():
        if para: out.append("<p>" + inline(" ".join(para)) + "</p>"); para.clear()
        if lst: out.append("<ul>" + "".join(f"<li>{inline(x)}</li>" for x in lst) + "</ul>"); lst.clear()
        if tbl:
            rows = [r for r in tbl if not re.fullmatch(r"\|[\s:|-]+\|", r)]
            cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows]
            h = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
            b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
            out.append(f"<table><tr>{h}</tr>{b}</table>"); tbl.clear()
    for line in md.splitlines():
        m = re.match(r"!\[(.*)\]\((figures/[^)]+\.svg)\)", line.strip())
        if m:
            flush(); svg = (ROOT / m.group(2)).read_text()
            out.append(f'<figure>{svg}<figcaption>{inline(m.group(1))}</figcaption></figure>'); continue
        h = re.match(r"(#{1,3}) (.*)", line)
        if h:
            flush(); n = len(h.group(1)); out.append(f"<h{n}>{inline(h.group(2))}</h{n}>"); continue
        if line.startswith("|"):
            if para or lst: flush()
            tbl.append(line); continue
        if re.match(r"\s*[-*] ", line):
            if para or tbl: flush()
            lst.append(re.sub(r"^\s*[-*] ", "", line)); continue
        if not line.strip():
            flush(); continue
        if tbl or lst: flush()
        para.append(line.strip())
    flush()
    return "\n".join(out)


def main():
    md = (ROOT / "paper.md").read_text()
    lines = md.splitlines(); title = lines[0].lstrip("# "); authors = lines[2] if len(lines) > 2 else ""
    body = convert("\n".join(lines[3:]))
    doc = (f'<!DOCTYPE html><html><head><meta charset="utf-8"><title>{html.escape(title)}</title><style>{CSS}</style>'
           f'</head><body><h1>{inline(title)}</h1><p class="authors">{inline(authors)}</p>{body}</body></html>')
    (ROOT / "paper.html").write_text(doc)
    chrome = next((c for c in ("google-chrome", "chromium", "chromium-browser") if shutil.which(c)), None)
    if chrome:
        subprocess.run([chrome, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                        f"--print-to-pdf={ROOT / 'paper.pdf'}", (ROOT / "paper.html").as_uri()],
                       capture_output=True, timeout=120)
    print("built", ROOT / "paper.html", (ROOT / "paper.pdf").exists() and ROOT / "paper.pdf")


if __name__ == "__main__":
    main()
