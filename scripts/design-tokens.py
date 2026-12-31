#!/usr/bin/env python3
"""Write the token block at the top of DESIGN.md from public/brand/tokens.css.

    python3 scripts/design-tokens.py           write it
    python3 scripts/design-tokens.py --check   fail if it is out of date (CI)

tokens.css is the only place a value is edited. The block follows the DESIGN.md format
(github.com/google-labs-code/design.md), so tools and agents can read the tokens.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
NAMES = {"bg": "page", "surf": "panel", "ink": "ink", "muted": "muted", "accent": "accent", "hair": "hairline",
         "btn": "button", "on-btn": "on-button", "btn2": "quiet-button"}

css = (ROOT / "public/brand/tokens.css").read_text(encoding="utf-8")


def block(selector):
    body = re.search(re.escape(selector) + r"\{([^}]*)\}", css)
    assert body, f"tokens.css has no {selector} block"
    return dict(re.findall(r"--([\w-]+):([^;}]+)", body[1]))


light, dark = block(":root"), block(':root[data-theme="dark"]')
font = light["body"].split(",")[0].strip('"')
out = ["---", "version: alpha", "name: Cobalt",
       "description: siddharthshah.me. Cool greys, one blue, white panels, one typeface.",
       "# Generated from public/brand/tokens.css by scripts/design-tokens.py. Don't edit by hand.",
       "colors:", f'  primary: "{light["accent"]}"']
for mode, values in (("light", light), ("dark", dark)):
    out.append(f"  {mode}:")
    out += [f'    {name}: "{values[key].strip()}"' for key, name in NAMES.items()]
out += ["typography:",
        "  heading:", f"    fontFamily: {font}", f"    fontWeight: {light['head']}",
        "  body:", f"    fontFamily: {font}", "    fontWeight: 400",
        "rounded:", f"  picture: {light['r']}", f"  panel: {light['panel']}",
        "spacing:", f"  page-edge: {light['pad']}",
        "components:",
        "  button-main:", '    backgroundColor: "{colors.light.button}"', '    textColor: "{colors.light.on-button}"',
        "  button-main-dark:", '    backgroundColor: "{colors.dark.button}"', '    textColor: "{colors.dark.on-button}"',
        "  button-quiet:", '    backgroundColor: "{colors.light.quiet-button}"', '    textColor: "{colors.light.ink}"',
        "  button-quiet-dark:", '    backgroundColor: "{colors.dark.quiet-button}"', '    textColor: "{colors.dark.ink}"',
        "  panel:", '    backgroundColor: "{colors.light.panel}"', '    textColor: "{colors.light.ink}"', '    rounded: "{rounded.panel}"',
        "  panel-dark:", '    backgroundColor: "{colors.dark.panel}"', '    textColor: "{colors.dark.ink}"', '    rounded: "{rounded.panel}"',
        "---"]
path = ROOT / "DESIGN.md"
text = path.read_text(encoding="utf-8")
new = "\n".join(out) + "\n" + re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
if "--check" in sys.argv:
    if new != text:
        sys.exit("DESIGN.md's token block doesn't match tokens.css. Run scripts/design-tokens.py.")
    print("DESIGN.md matches tokens.css")
else:
    path.write_text(new, encoding="utf-8")
    print("Wrote the token block in DESIGN.md")
