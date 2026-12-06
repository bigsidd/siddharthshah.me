#!/usr/bin/env python3
"""Brand guard for siddharthshah.me.

Fails when a page, template, data file, Worker or root doc:
  - names the employer outside /resume/ (checked by hash, so this public repo never spells the name), or
  - uses Upward Ventures' fonts or colours outside /os/ (which is moving to its own site); /resume/ is checked too.

Words are lowercased and split on anything that isn't a letter or digit; each word and each
pair of neighbouring words is hashed and compared with BLOCKED. A link Sidd chose to keep
(its full href) is listed by hash in ALLOWED_HREFS and skipped before the check.

Add a name:  python3 -c "import hashlib;print(hashlib.sha256('word'.encode()).hexdigest()[:16])"
"""
import hashlib
import html
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

BLOCKED = {"ea8ea77a6f9c68c0", "0fc6bba4e33b1e63", "380c54e310696c14"}
ALLOWED_HREFS = {"4bc05155b1b340ec"}  # MoMoney case study's Play link (kept, Sidd 2026-11-29)

UV_TOKENS = [
    re.compile(r"bricolage", re.I),
    re.compile(r"ibm[\s+]+plex", re.I),
    re.compile(r"#f3eee4\b", re.I),
    re.compile(r"#1e3a2f\b", re.I),
    re.compile(r"#a8431f\b", re.I),
]

TEXT_SUFFIXES = {".html", ".json", ".xml", ".txt", ".svg", ".css", ".js", ".md", ".webmanifest",
                 ".vcf", ".py", ".yaml", ".yml"}
ROOT_FILES = ("projects.json", "README.md", "CLAUDE.md", "DESIGN.md", "render.yaml")
# Rule docs name UV's tokens on purpose (to ban them); they still get the employer check.
UV_EXEMPT = {"CLAUDE.md", "DESIGN.md", "README.md", "scripts/os.template.html", "scripts/build-os.py"}


def h(s):
    return hashlib.sha256(s.encode()).hexdigest()[:16]


def files():
    for base in ("public", "scripts", "case-studies", "worker"):
        for p in (ROOT / base).rglob("*"):
            if p.is_file():
                yield p
    for name in ROOT_FILES:
        if (ROOT / name).is_file():
            yield ROOT / name


def rel(p):
    return p.relative_to(ROOT).as_posix()


def employer_hits(text):
    text = re.sub(r'''href=(?:"([^"]+)"|'([^']+)')''', lambda m: "" if h(m.group(1) or m.group(2)) in ALLOWED_HREFS else m.group(0), text)
    text = re.sub(r'"(https?://[^"]+)"', lambda m: '""' if h(m.group(1)) in ALLOWED_HREFS else m.group(0), text)
    text = html.unescape(text).replace("\u00ad", "")  # entities and soft hyphens can't hide it
    words = [w for w in re.split(r"[^a-z0-9]+", text.lower()) if w]
    hits = 0
    for i, w in enumerate(words):
        if h(w) in BLOCKED or (i + 1 < len(words) and h(w + " " + words[i + 1]) in BLOCKED):
            hits += 1
    return hits


def main():
    problems = []
    for p in files():
        r = rel(p)
        in_resume = r.startswith("public/resume/")  # may name the employer, but not use UV's tokens
        if not in_resume and employer_hits(r):
            problems.append(f"{r}: the file name names the employer")
        if p.suffix.lower() not in TEXT_SUFFIXES:
            continue
        text = p.read_text(errors="ignore")
        n = 0 if in_resume else employer_hits(text)
        if n:
            problems.append(f"{r}: names the employer {n} time(s) outside /resume/")
        if r.startswith("public/os/") or r in UV_EXEMPT:
            continue
        for pat in UV_TOKENS:
            if pat.search(text):
                problems.append(f"{r}: uses Upward Ventures' {pat.pattern}")
    for line in problems:
        print("::error::" + line)
    print(f"Brand check: {len(problems)} problem(s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
