# siddharthshah.me design system

Adopted 2026-11-14 after a review of every option since the card launched. Short on purpose: it's the rulebook a person or an agent follows to add a page that belongs.

## What the site sells

Judgment: "I build products and the partnerships that make them pay." Every choice is tested against that line. Visual craft supports it; it isn't the point.

## Structure

- **Home (`/`)** is a card: one screen, no scroll, from 320×568 up to 2560×1440. On big monitors (1600 wide and up) the card scales up to 1.5× so it never shrinks into the screen. Portrait, time line, name, lede, two short paragraphs, email as text, one links row.
- **Links row:** Projects →, Resume →, then LinkedIn, GitHub and X as icons (each with a screen-reader label). Projects comes first because only this site shows them; the resume is the standard document people look for, so its label stays "Resume".
- **Projects (`/projects/`)** is one paper folder holding a polaroid per project from `projects.json`: photo, name, a short label ("At work · 2026", "On my own · Live") and a one-line result of 12 words at most. The folder itself is the button ("Click to open" or "Tap to open" on its label); each polaroid links to its case study or the project's own site. Each project appears once: the longer story lives on its case study. Without JS the polaroids sit in a plain grid. The card never lists projects, so it doesn't change as they grow.
- **Polaroids:** every project has its own square photo for the folder (a JPEG, at least 600px, made for the square: a fresh shot or a crop composed for it, never one of its case study's images). It lives in the case study's `page.json`, or in `projects.json` until the project has one.
- **Project pages:** a project that lives here gets its own page (`/os/`). A project with its own site links straight out (↗); its story lives there, once.
- **Resume (`/resume/`)** carries the card on: the same grid, with the portrait and a list of jobs staying beside the text on computers. On phones the list becomes one row that sticks to the top. Every job and result is visible without a click, and each result's bold words get their own line. It prints on one page. Words come from the resume repo's `resume.md`, layout from `scripts/resume.template.html`.

## Brand boundary

- This site owns the tokens below. upwardvx.com uses none of them and appears here only as a plain inline link. Project sites (High Leverage Research, later Midwatch) keep their own brands; none of theirs appears here.
- Fonts are this site's own (Schibsted Grotesk and Geist Mono, adopted 2026-11-28); never use UV's Bricolage Grotesque or IBM Plex. Never use UV's sand #F3EEE4, forest #1E3A2F or terracotta #A8431F, and keep the accent yellow-amber, not red-orange. Avoid High Leverage Research's Newsreader, Public Sans and navy #1F3A5F.

## Tokens (Paper & amber)

| Token | Light | Dark |
|---|---|---|
| `--bg` | #FFFFFF | #111214 |
| `--ink` | #121316 | #EDEDEB |
| `--muted` | #5A5D62 | #A3A5A8 |
| `--accent` | #8A5A00 | #E5A24B |
| `--hair` | ink at 16% | ink at 18% |

Paper base with one accent: the amber of the lights behind the portrait. Contrast on the background: ink 18.6:1 and 16.0:1, muted 6.6:1 and 7.6:1, accent 5.9:1 and 8.6:1. The accent appears only in the time line, link underlines, arrows, and the light the card's motion casts (lamp, sweep). Keep the light background pure white; a warm tint drifts toward UV's sand.

## Type

Schibsted Grotesk 800 for the name (tracking -.03em) and 400/600 for the lede and body; Geist Mono 500 uppercase for the time line, links row and small labels.

## Light and dark

Follows the visitor's local time of day: light from 7 AM to 7 PM, dark otherwise, re-checked every minute. A 28px icon button in the card's corner cycles auto (clock) → light (sun) → dark (moon), saved in `localStorage` as `mode` and applied before first paint. The portrait dims slightly in dark mode.

## Time line

"Los Angeles Area" and the live LA time in the accent, then at most one extra in muted text: "replies in the morning" from 10 PM to 7 AM in LA, otherwise "golden hour" in the hour before the Long Beach sunset, otherwise the weather in plain words, followed by how far this clock is from the visitor's ("3h behind you", left out when they match). The city follows Sidd's phone and reads "In Austin" when away; golden hour shows only at home. Tapping it shows the visitor's own time and the gap to LA. Only a big city or a state name is ever shown (Sidd, 2026-12-26; replaces the 2026-11-14 rule against phone location). If the service doesn't answer, the card says Los Angeles.

## Motion

Motion answers something: the visitor (a pointer, a tap, a hover) or the LA clock. If neither did anything, nothing moves. No loops, idle animation, parallax or decorative backgrounds. All of it is skipped with `prefers-reduced-motion`, and every page reads fully without it.

- **Card (`/`):**
  - One entrance on load: the card opens and its lines settle, under 600ms.
  - Clock digits: when the LA minute changes, only the characters that changed roll up into place.
  - Golden hour: the first time a visit sees golden hour, one band of warm light passes across the name.
  - Lamp: with a mouse, a soft amber pool follows the pointer and shows the paper's dot grain inside it, like the lamps behind the portrait. It eases to the pointer and stops; it fades out when the pointer leaves. Not on touch.
  - Links: underlines draw in from the left and arrows lift 3px on hover or focus.
  - Email: a tap copies the address and shows "✓ copied" for under 2s; without clipboard access it opens mail.
  - A colour fade when the mode is toggled.
- **Projects folder:** a click or tap opens it: the binder clip comes off and lands beside it, the cover swings on its spine and settles, and the polaroids slide out one after another onto the page (springs, about two seconds). "Close the folder" (shown only while open) or Escape puts everything back. Hover lifts the prints inside a little. Nothing plays on load. In dark mode the folder turns a deeper brown; the polaroids and label stay paper-white.
- **Resume:** the intro settles once on load, and an amber marker in the job list moves to the job being read.
- **Inner pages (`/projects/` and case studies):** these scroll, so motion may answer the reader. An image or row may settle once as it first enters view (under 400ms, opacity and at most 12px of travel). Each plays once per page view.

## Ornament

The portrait keeps its frame: a 1px ink border with a second 1px ink outline 4px outside it. The projects folder (paper, a paperclip, a binder clip) is the one prop. Otherwise none: no tilted pills, stamps or textures (the lamp's dot grain shows only under the pointer). Hairlines sit above and below the links row.

## Line breaks and screen sizes

- No line ends on one lone word: the case-study build joins the last two words of every summary, outcome, story paragraph, call explanation and caption with a no-break space. Headings, facts and call titles use balanced wrapping instead, since joining words in their narrow cells can overflow them. Phones matter most; desktop may run longer lines.
- Running text stays near 75 characters a line at every width (about 80 at most), tablets included.
- Pages scale up on big monitors (from 1600 wide) instead of shrinking into the screen; image rails swipe on phones and sit side by side from 1024 wide.

## Checks before shipping a page

- One screen at the three sizes (home only), in light and dark.
- `python3 .github/scripts/check_site.py` passes.
- Reads fully without JS.
- No employer named outside `/resume/`.
