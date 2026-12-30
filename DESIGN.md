# siddharthshah.me design system

Adopted 2026-11-14; the look is Cobalt, chosen by Sidd from six on 2026-12-30. Short on purpose: it's the rulebook a person or an agent follows to add a page that belongs.

## What the site sells

Judgment: "I build products and the partnerships that make them pay." Every choice is tested against that line. Visual craft supports it; it isn't the point.

## Structure

- **Home (`/`)** is a card: one screen, no scroll, from 320×568 up to 2560×1440 (a phone on its side may scroll). From 641 wide it sits on a white panel; on phones the page is the card. On big monitors (1600 wide and up) the card scales up to 1.5× so it never shrinks into the screen. Portrait, time line, name, lede, two short paragraphs, email as text, one links row.
- **Links row:** Projects → as the blue button, Resume → as the quiet one, then LinkedIn, GitHub and X as icons (each with a screen-reader label). Projects comes first because only this site shows them; the resume is the standard document people look for, so its label stays "Resume".
- **Cards:** every project is a card: its own colour, its name, a subtitle of seven words at most that says what it is, and one picture. The same card sits in the deck on `/projects/`, becomes the coloured top of its own page, and waits at the end of the project before it. Colours, names and lines live in `projects.json`; covers in `covers/`.
- **Covers:** one picture that reads at 184px wide, with words only when they are the picture. No logos, no small print, no second idea. The picture never shares the colour behind the name, so every card shows two tones.
- **Projects (`/projects/`)**, headed "From the lab", is a hand of cards from 901px wide with the picked one opened below, and a pile to swipe on tablets and phones (900px and under), where a hand would hide the names. On tablets the words sit beside the pile; on phones, under it. The order in `projects.json` is the first order; a visitor can drag cards around or shuffle, and Reset puts them back. Without JS every project shows as an open card in a plain list.
- **Project pages** open on the project's colour (a rounded panel from 900px wide, edge to edge below that) with one figure, then white rows: the product or problem, what I built, the hard part, who did what. Figures are real screens or redrawn ones with invented data, and the caption says which. No results or metrics. A project with its own site links straight out (↗).
- **os (`/os/`)** is a list and a reader: seven test requests with the call on each, then all the rules, with the picked rule open beside the list.
- **Resume (`/resume/`)** carries the card on: the same grid, with the portrait and a list of jobs staying beside the text on computers. On phones the list becomes one row that sticks to the top. Every job since 2015 and every result is visible without a click; the ones before share one line with a +, which opens on a click, from the menu and in print, and bold marks the result in each line. It ends on All projects, Email me and PDF, which print leaves out. In print every job is on page one; projects, skills and education may run to a second. Words come from the resume repo's `resume.md`, layout from `scripts/resume.template.html`.
- **Not found (`public/404.html`)** uses the same shell, says the page isn't here and links home, to the projects and to the resume. It is noindex and stays out of the sitemap.

## Brand boundary

- This site owns the tokens below. upwardvx.com uses none of them and appears here only as a plain inline link. Project sites keep their own brands; none of theirs appears here outside their own card.
- The two sites sit side by side in a visitor's day, so they stay easy to tell apart: this one is cool grey and blue in Google Sans Flex; upwardvx.com is green in Hanken Grotesk. Never use its font, its greens (#0A6B47, #4AC78F, #BDEBD2) or its earlier brand (Bricolage Grotesque, IBM Plex, #F3EEE4, #1E3A2F, #A8431F). `check_brand.py` fails on all of them.
- The repo is public, so fonts must be openly licensed (Google Fonts), never a licence that forbids sharing the file.

## Tokens (Cobalt)

They live once, in `public/brand/tokens.css`. Every page loads it, the home page and the resume included; no page sets its own colour, font or corner.

| Token | Light | Dark | For |
|---|---|---|---|
| `--bg` | #EEF1F5 | #0D1118 | the page |
| `--surf` | #FFFFFF | #171D27 | panels: the home card, rows, jobs |
| `--ink` | #0E1420 | #EEF2F8 | text |
| `--muted` | #526073 | #A2AEBF | dates and secondary text |
| `--accent` | #0B57D0 | #7FB0FF | time line, underlines, arrows, markers |
| `--btn` / `--on-btn` | #0B57D0 / #FFFFFF | #7FB0FF / #07152B | the one main button |
| `--btn2` | #E3E9F2 | #262F3D | quiet buttons |
| `--hair` | ink at 12% | white at 12% | hairlines |

One true blue on cool greys. Contrast, on the page then on a panel: ink 16.3 and 18.4:1 light, 16.8 and 15.1:1 dark; muted 5.7 and 6.4:1, 8.4 and 7.5:1; accent 5.6 and 6.4:1, 8.6 and 7.7:1; the button's words 6.4:1 and 8.3:1. Project colours appear only on cards, the opened card, the coloured top and the next card; the build fails if a card's text is under 4.5:1 on its colour. Blue is for things that act or mark a place, never for decoration, and a screen has at most one blue button. The only warm colour of the site's own is golden hour's amber (#F2A31B): the sweep and the icon.

Corners are soft and grow with the thing: 12px buttons, 18px pictures and cards (`--r`), 20px panels (`--panel`), 22px opened cards, 28px the home card and the coloured top. Panels have no outline; the change of colour is the edge. Only the home card and the cards cast a shadow.

## Type

Google Sans Flex for everything, one family: 650 for names and headings (`--head`, tracking about -.04em at the largest sizes), 600 for labels, buttons and ledes, 400 for body. Labels are plain sentence case in the same family; no all-caps and no monospace labels. The system's monospace appears only inside code samples.

## Light and dark

Follows the visitor's local time of day: light from 7 AM to 7 PM, dark otherwise, re-checked every minute. A 28px icon button in the card's corner cycles auto (clock) → light (sun) → dark (moon), saved in `localStorage` as `mode` and applied before first paint. The portrait dims slightly in dark mode.

## Time line

"Los Angeles Area" and the live time there in the accent, then at most one extra: "replies in the morning" from 10 PM to 7 AM by that clock, otherwise "golden hour" in the hour before the Long Beach sunset, otherwise the weather in plain words, followed by how far this clock is from the visitor's ("3h behind you", left out when they match). The city follows Sidd's phone and reads "In Austin" when away; golden hour, words and sweep, shows only at home. Everything sits on one line on wide screens. Tapping it shows the visitor's own time and the gap to Sidd's city. Only a big city or a state name is ever shown (Sidd, 2026-12-26; replaces the 2026-11-14 rule against phone location). If the service doesn't answer, the card says Los Angeles.

## Motion

Motion answers something: the visitor (a pointer, a tap, a hover) or Sidd's clock. If neither did anything, nothing moves. No loops, idle animation, parallax or decorative backgrounds. All of it is skipped with `prefers-reduced-motion`, and every page reads fully without it.

- **Card (`/`):**
  - One entrance on load: the card opens and its lines settle, under 600ms.
  - Clock digits: when the minute changes, only the characters that changed roll up into place.
  - Golden hour: the first time a visit sees golden hour, one band of amber light passes across the name.
  - Lamp: with a mouse, a soft pool of light follows the pointer. It eases to the pointer and stops; it fades out when the pointer leaves. Not on touch.
  - Links: underlines draw in from the left and arrows lift 3px on hover or focus.
  - Email: a tap copies the address and shows "✓ copied" for under 2s; without clipboard access it opens mail.
  - A colour fade when the mode is toggled.
- **Home to projects or resume:** picking either slides the whole page left, right, up or down, at random and never the same way twice in a row; then, on Projects, the hand deals out. Going back slides it the other way. Browsers that can't slide between pages ease the new page in instead.
- **Between a card and its page:** the picked card grows into the top of its page, and Back reverses it (view transitions, about half a second; browsers without them just load the page).
- **Deck:** cards move on springs and only when touched: tilt and light under a mouse, drag to rearrange, Shuffle (square up, cut, riffle, deal), swipe to throw on phones. It deals out on the first visit and after a slide from the home page. Arrow keys pick; Shift and an arrow moves a card.
- **Inner pages:** a row or picture may settle once as it first enters view (under 400ms, opacity and at most 12px of travel), and the next card rises as the page ends.
- **Lamp:** the home page and `/projects/` only.
- **Resume:** the intro settles once on load, and a blue marker in the job list moves to the job being read.

## Ornament

None: no frames, tilted pills, stamps, textures or gradients. The portrait and figures get soft corners and nothing else. Space and the white panels do the grouping.

## Icon and link preview

- The favicon is a clock. On the home page it is redrawn each minute to Sidd's hour: cobalt by day, amber at golden hour, near-black at night. The files other pages and phones use show ten o'clock in cobalt.
- `public/brand/og.png` is the home card at 1200×630: portrait, name, the lede and the address. Every page uses it. Both are drawn from the tokens by `node scripts/brand-images.js`, so a colour change reaches them too.
- Titles say what the page is, then the name: "Projects · Siddharth Shah". The home page and the resume lead with the name.

## Line breaks and screen sizes

- Headings and ledes use balanced wrapping so no line ends on one lone word. Phones matter most; desktop may run longer lines.
- Running text stays near 75 characters a line at every width (about 80 at most), tablets included.
- Pages scale up on big monitors (from 1600 wide) instead of shrinking into the screen; rows of phone screens swipe on phones and sit side by side from 641 wide.

## Checks before shipping a page

- One screen at the three sizes (home only), and nothing cut off or scrolling sideways from 320 to 2560 wide, in light and dark.
- Looked at in Chrome and in Safari's engine, on a computer, a tablet and a phone.
- `python3 .github/scripts/check_site.py`, `check_brand.py` and `test_build_resume.py` pass.
- The resume prints with every job on page one, two pages at most.
- Reads fully without JS.
- No employer named outside `/resume/`.
