#!/usr/bin/env python3
"""Write public/os/index.html from a checkout of the os rules repo.

    python3 scripts/build-os.py [path/to/os]

The os checkout comes from the argument, else $OS_REPO, else ../os next to this repo.
It reads rules/*.md (frontmatter plus the Why and Example paragraphs) and checks them against
tests/*.yaml. The seven requests on the page are in scripts/os-calls.json; each must be a real
test case. The words around them are in scripts/os.template.html. Needs PyYAML.
"""
import html
import json
import os
import pathlib
import re
import sys

import yaml

from kit import by_key, cover, end_nav, next_card, page, script, top

ROOT = pathlib.Path(__file__).resolve().parent.parent
OS = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else os.environ.get("OS_REPO", ROOT.parent / "os")).resolve()
GITHUB = "https://github.com/bigsidd/os"
DECISIONS = {"build", "refuse", "ask"}

WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()


def word(n):
    return WORDS[n] if n < len(WORDS) else str(n)


def e(s):
    return html.escape(s, quote=True)


def paragraph(body, label, slug):
    m = re.search(rf"^\*\*{label}\.\*\*\s*(.+?)(?:\n\s*\n|\Z)", body, re.S | re.M)
    assert m, f"{slug}: no **{label}.** paragraph"
    return " ".join(m.group(1).split())


# ---------- rules ----------
rules = []
for path in sorted((OS / "rules").glob("*.md")):
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        continue  # README.md, retired.md
    _, front, body = text.split("---\n", 2)
    fm = yaml.safe_load(front)
    slug = fm["name"]
    assert slug == path.stem, f"{path.name}: name is {slug!r}"
    title = re.search(r"^# (.+)$", body, re.M)
    assert title, f"{slug}: no # title"
    decides = list(fm["decides"])
    weigh = decides == ["weigh"]
    assert weigh or set(decides) <= DECISIONS, f"{slug}: decides {decides}"
    rules.append({
        "slug": slug, "order": int(fm["order"]), "title": title.group(1).strip(), "rule": fm["rule"].strip(),
        "weigh": weigh, "fires": fm["fires_when"].strip(), "notw": fm["not_when"].strip(),
        "credit": (fm.get("credit") or "").strip(),
        "why": paragraph(body, "Why", slug), "ex": paragraph(body, "Example", slug),
    })
rules.sort(key=lambda r: r["order"])
assert [r["order"] for r in rules] == list(range(1, len(rules) + 1)), "rule order must run 1..n"
by_slug = {r["slug"]: r for r in rules}

# ---------- cases ----------
cases = []
for path in sorted((OS / "tests").glob("*.yaml")):
    slug = path.stem
    assert slug in by_slug, f"tests/{path.name} has no rule"
    for c in yaml.safe_load(path.read_text(encoding="utf-8")):
        x = c["expect"]
        kind = next(k for k in ("cites", "weighs", "not") if k in x)
        d = x["decision"]
        ds = d if isinstance(d, list) else [d]
        assert ds and set(ds) <= DECISIONS, f"{slug}/{c['title']}: decision {d!r}"
        assert x[kind] in by_slug, f"{slug}/{c['title']}: unknown rule {x[kind]!r}"
        assert (kind == "weighs") == by_slug[x[kind]]["weigh"] or kind == "not", f"{slug}/{c['title']}: {kind} on the wrong kind of rule"
        cases.append({"f": slug, "t": " ".join(c["title"].split()), "b": " ".join(c["body"].split()),
                      "d": ds, "r": x[kind], "k": kind})
untested = sorted(set(by_slug) - {c["f"] for c in cases})
assert not untested, f"rules with no test cases: {untested}"

# ---------- the seven requests ----------
CALLS = {"Build": "build", "Don’t build": "refuse", "Ask first": "ask"}
calls = json.loads((ROOT / "scripts" / "os-calls.json").read_text(encoding="utf-8"))
expected = {c["t"]: c["d"] for c in cases}
for c in calls:
    assert c["case"] in expected, f"os-calls.json: no test case called {c['case']!r}"
    assert c["call"] in CALLS, f"{c['case']}: unknown call {c['call']!r}"
    assert CALLS[c["call"]] in expected[c["case"]], f"{c['case']}: the test case expects {expected[c['case']]}, not {c['call']!r}"

# ---------- markup ----------
GROUPS = [("Is it worth building?", 0, 5), ("How should it work?", 5, 11), ("What happens after?", 11, 14)]
assert GROUPS[-1][2] == len(rules), "GROUPS doesn't cover every rule"


def curly(text):
    """Straight quotes to typographic ones."""
    text = re.sub(r'"([^"]*)"', r"“\1”", text)
    return e(text.replace("'", "’"))


def rule(i, r):
    return (f'<li><details id="r-{r["slug"]}"><summary><i>{i + 1:02d}</i><b>{curly(r["title"])}</b></summary><div class="o">'
            f'<p><b>{curly(r["rule"])}</b></p><p><b>Why.</b> {curly(r["why"])}</p><p><b>Example.</b> {curly(r["ex"])}</p></div></details></li>')


groups = "\n".join(f'<h3 class="label">{title}</h3><ol class="rules">' + "\n".join(rule(i, rules[i]) for i in range(a, b)) + "</ol>"
                   for title, a, b in GROUPS)
ledger = "\n".join(f'<li><h3>{e(c["case"])}</h3><span class="call">{e(c["call"])}</span><p class="q">{e(c["request"])}</p><p>{e(c["why"])}</p></li>'
                   for c in calls)
body = (ROOT / "scripts" / "os.template.html").read_text(encoding="utf-8").strip()
body = body.replace("{{COUNT}}", word(len(calls)).capitalize()).replace("{{N}}", word(len(rules))).replace("{{LEDGER}}", ledger).replace("{{RULES}}", groups)
head = top("os", "Written rules", "os", f"How I decide what to build, as {word(len(rules))} rules that people and AI agents can use.",
           [("My part", "Wrote the rules and the test cases"),
            ("See it", f'<a class="txt" href="{GITHUB}" target="_blank" rel="noopener">Source on GitHub</a>')], cover(by_key["os"]))
page("/os/", "How I decide what to build · Siddharth Shah",
     f"{word(len(rules)).capitalize()} rules Siddharth Shah uses to decide what's worth building, with seven test requests and the call on each.",
     "Projects", head + "\n" + body + "\n" + end_nav("os") + "\n" + next_card("os"), script("os.js"), og_title="How I decide what to build")
print(f"{len(rules)} rules, {len(cases)} test cases checked")
