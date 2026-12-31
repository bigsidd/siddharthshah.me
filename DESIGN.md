---
version: alpha
name: Cobalt
description: siddharthshah.me. Cool greys, one blue, white panels, one typeface.
# Generated from public/brand/tokens.css by scripts/design-tokens.py. Don't edit by hand.
colors:
  primary: "#0B57D0"
  light:
    page: "#EEF1F5"
    panel: "#FFFFFF"
    ink: "#0E1420"
    muted: "#526073"
    accent: "#0B57D0"
    hairline: "rgba(14,20,32,.12)"
    button: "#0B57D0"
    on-button: "#FFFFFF"
    quiet-button: "#E3E9F2"
  dark:
    page: "#0D1118"
    panel: "#171D27"
    ink: "#EEF2F8"
    muted: "#A2AEBF"
    accent: "#7FB0FF"
    hairline: "rgba(255,255,255,.12)"
    button: "#7FB0FF"
    on-button: "#07152B"
    quiet-button: "#262F3D"
typography:
  heading:
    fontFamily: Google Sans Flex
    fontWeight: 650
  body:
    fontFamily: Google Sans Flex
    fontWeight: 400
rounded:
  picture: 18px
  panel: 20px
spacing:
  page-edge: 24px
components:
  button-main:
    backgroundColor: "{colors.light.button}"
    textColor: "{colors.light.on-button}"
  button-main-dark:
    backgroundColor: "{colors.dark.button}"
    textColor: "{colors.dark.on-button}"
  button-quiet:
    backgroundColor: "{colors.light.quiet-button}"
    textColor: "{colors.light.ink}"
  button-quiet-dark:
    backgroundColor: "{colors.dark.quiet-button}"
    textColor: "{colors.dark.ink}"
  panel:
    backgroundColor: "{colors.light.panel}"
    textColor: "{colors.light.ink}"
    rounded: "{rounded.panel}"
  panel-dark:
    backgroundColor: "{colors.dark.panel}"
    textColor: "{colors.dark.ink}"
    rounded: "{rounded.panel}"
---
# siddharthshah.me design system

The rules for anyone, person or agent, who changes this site. Sidd owns it and approves changes; git keeps the history. The look is Cobalt, chosen on 2026-12-30.

## Overview

The site shows judgment: "I build products and the partnerships that make them pay." A visitor is deciding whether to hire Sidd or work with him, and gives a page about 30 seconds.

1. **Say one thing per page.** If two things compete, cut one.
2. **Show the work.** A real screen beats a claim about it.
3. **Plain beats clever.** The craft should go unnoticed.

It should feel calm, exact and personal. This site and upwardvx.com sit side by side in a visitor's day, so they never share a look. This one is cool grey and blue in Google Sans Flex. upwardvx.com is green in Hanken Grotesk and appears here only as a plain link. Never use its fonts or colours, current or earlier; `check_brand.py` holds the list and fails on them. Project sites keep their own brands, which appear here only on their own card.

## Colors

Every value lives once, in `public/brand/tokens.css`. The block at the top of this file is generated from it.

| Token | Light | Dark | For |
|---|---|---|---|
| `--bg` | #EEF1F5 | #0D1118 | the page |
| `--surf` | #FFFFFF | #171D27 | panels: the home card, rules, jobs |
| `--ink` | #0E1420 | #EEF2F8 | text |
| `--muted` | #526073 | #A2AEBF | dates and secondary text |
| `--accent` | #0B57D0 | #7FB0FF | time line, underlines, arrows, markers |
| `--btn` / `--on-btn` | #0B57D0 / #FFFFFF | #7FB0FF / #07152B | the one main button |
| `--btn2` | #E3E9F2 | #262F3D | quiet buttons |
| `--hair` | ink at 12% | white at 12% | hairlines |

- Blue marks things that act or a place in the page. It is never decoration, and a screen has at most one blue button.
- Project colours appear only on cards, the opened card, the coloured top and the next card.
- The one warm colour is golden hour's amber (#F2A31B), in the sweep and the icon.
- Light runs from 7 AM to 7 PM by the visitor's clock, dark otherwise. The toggle cycles auto, light, dark, and is remembered. The portrait dims slightly in dark.

## Typography

Google Sans Flex for everything, openly licensed because the repo is public.

| Use | Computer | Phone | Weight |
|---|---|---|---|
| Page title | 64px | 40px | 650 |
| Section heading | 34px | 28px | 650 |
| Lede | 21px | 18.5px | 600 |
| Project story | 20px | 17.5px | 400 |
| Small heading | 21px | 21px | 650 |
| Body | 17px | 16px | 400 |
| Label, caption | 14 to 14.5px | same | 600, 400 |

- Sentence case everywhere. No all-caps, and monospace only in code.
- Headings and ledes balance their lines so none ends on one word. Running text stays under about 75 characters a line.
- Cards, covers and the redrawn Slack messages set their own sizes, because they are pictures.

## Layout

- Inner pages use one 800px column. The home card is up to 900px and the coloured top up to 1120px.
- The page edge is 24px, 18px on phones and 14px on the smallest. Inside a panel, 28 to 30px, or 18 to 24px on phones. Between paragraphs, 20px. Between parts of a page, 44 to 56px.
- Breakpoints: 640px and under is a phone, 641 to 900px a tablet, 1600px and up a big monitor, where the home card and pages scale up instead of shrinking into the screen.

## Elevation & Depth

Depth comes from white panels on a grey page. Panels have no outline. Only the home card and the project cards cast a shadow. A picture whose edge would vanish gets a 1px ring.

## Shapes

Corners grow with the thing: 12px buttons, 18px pictures and cards (`--r`), 20px panels (`--panel`), 22px opened cards, 28px the home card and the coloured top.

## Motion

Something moves only when the visitor or Sidd's clock moves it. No loops, idle movement or parallax. With `prefers-reduced-motion` nothing moves, and every page reads fully without it.

- **Home card:** one entrance under 600ms. Clock digits roll when the minute changes. One band of amber crosses the name the first time a visit sees golden hour. A soft light follows a mouse.
- **Links:** underlines draw in and arrows lift 3px on hover or focus.
- **Email:** a tap copies the address and says so for under two seconds.
- **From home:** the page slides left, right, up or down, never the same way twice in a row. Going back slides it the other way.
- **Card to page:** the picked card grows into the top of its page in about half a second, and Back reverses it.
- **Deck:** cards move on springs when touched, dragged, shuffled or swiped. Arrow keys pick; Shift and an arrow moves a card.
- **Inner pages:** a picture may settle once as it enters, under 400ms. The next card rises as the page ends.
- **Resume:** a blue marker in the job list follows the job being read.

## Voice & Content Strategy

- First person, short plain words. Present tense for what exists, past for what has ended.
- Say what a thing is before why it matters.
- One idea a paragraph. Cut whatever the picture already shows.
- Say plainly when something is unfinished: "still being tested", "in preview", "being built".
- Credit other people in a sentence, by role.
- At most one result number on a page, and only one Sidd can defend. No number is fine.
- One caption says where a picture is from, and says so when its data is invented.
- No superlatives, slogans, rules of three, "not just X but Y", or tidy closing lines. If a sentence would fit any product, cut it.
- Links name where they go.
- Never name Sidd's employer outside `/resume/`. App store links are the one exception. A place is a big city or a state, never finer.

## Components

### Home card
One screen without scrolling from 320×568 to 2560×1440; a phone on its side may scroll. Portrait, time line, name, lede, two short paragraphs, email as text, then one row of links. On phones the page is the card.

### Buttons and links
| Part | Rest | Hover | Focus |
|---|---|---|---|
| Main button | blue, 46px tall, 44px on phones | 12% of the ink mixed in | 2px outline |
| Quiet button | `--btn2`, same size | 12% of the ink mixed in | 2px outline |
| Text link | arrow, no underline | underline draws in | same, plus outline |
| Social icon | 44px target, smaller under 375px wide | accent | 2px outline |

### Time line
"Los Angeles Area" and the live time there, then at most one extra, in this order: "replies in the morning" from 10 PM to 7 AM, "golden hour" in the hour before sunset, or the weather in plain words. It also says how far that clock is from the visitor's. A tap shows the visitor's own time. The city follows Sidd's phone; golden hour shows only at home. If the service doesn't answer, it says Los Angeles.

### Project card
A colour, a name, up to seven words that say what it is, and one picture. The same card sits in the deck, becomes the top of its page and waits at the end of the project before it. Colours and words live in `projects.json`, pictures in `covers/`. A cover is one picture that reads at 184px wide, with no logos or small print.

### Projects page
Headed "From the lab". A hand of cards from 901px wide, with the picked one opened below; a pile to swipe under that. Without JavaScript it is a plain list. A project with its own site links straight to it.

### Project page
An overview, read in under a minute. The build fails past 220 words.

1. **The coloured top:** name, one sentence, two or three facts (role, status, team) and one picture, the most interesting true thing about the project.
2. **The story:** three to five short paragraphs without headings, told in the order it happened. What it is. What got in the way. What Sidd did about it, by hand where that's true. What came of it, or what isn't known yet.
3. **At most one more picture,** only if the story needs it.
4. **Links or store badges,** then the next card.

The story turns on one real problem: a rejection, a hard question, messy news. Sidd's work appears as the answer to it, never as a list of duties. Name the thing he made ("a crate that drops into the scene"), not the skill. A setback stays in when the next sentence says what it led to. Check before publishing: could a reader who stops after the top and one paragraph still say what Sidd did?

Leave out feature lists, process, code samples and "who did what" sections. Pages share the top and the end; the story in between follows the project, so no two should read the same.

### Store badges
For an app anyone can get, at the end of its story, under one line that says what the visitor will see. They come after the work because the page is about Sidd's part, not downloads.

- Use the stores' own black artwork, in light and dark: `app-store.svg` and `google-play.png`. App Store first.
- Both show 44px tall with 12px between them, in one row from 320px wide. Never recolour, crop, redraw or animate them, and never put them in the coloured top.
- One pair a page, with the trademark line under it. They don't count as the blue button.
- Never name the developer account a store page shows, and never link a store page whose address names Sidd's employer.

### os
Three requests, one for each answer, then every rule in one line, with the picked one open beside the list. Reasons and examples stay on GitHub.

### Resume
The portrait and job list stay beside the text; on phones the list becomes one row that sticks to the top. Every job since 2015 and every result shows without a click. Older jobs share one line that opens. In print, every job is on page one, two pages at most. Words come from the resume repo's `resume.md`.

### Not found
The shared shell, a plain sentence, and links home, to projects and to the resume.

### Icon and link preview
The icon is a clock: cobalt by day, amber at golden hour, near-black at night. Every page shares `og.png`, the home card at 1200×630. Both are drawn from the tokens by `node scripts/brand-images.js`. Titles say the page, then the name.

## Do's and Don'ts

- Do let space and white panels group things. Don't add frames, stamps, textures or decorative gradients.
- Do give each project one strong picture. Don't put three where one will do.
- Do change a colour in `tokens.css`. Don't set one in a page.
- Do write a page from its facts. Don't fill in a template.
- Don't add a second blue button, a second typeface or a new motion without changing this file first.

## Accessibility

- Text is at least 4.5:1 on its background. Today the lowest is accent on the page, 5.6:1. The build fails a project card under 4.5:1.
- Main links and buttons are 44px. Nothing is under 24px, the WCAG 2.2 AA minimum.
- Everything works by keyboard with a visible outline. Icons have names and pictures have alt text.
- Nothing is cut off or scrolls sideways from 320px wide.

## Checks

- Look at the page in Chrome and in Safari's engine, in light and dark, at 320, 375, 390, 768, 1280 and 2560px wide.
- `check_site.py`, `check_brand.py` and `test_build_resume.py` in `.github/scripts/` pass, and so does `scripts/design-tokens.py --check`.
- The page reads fully without JavaScript.
- Read it aloud once. If a line sounds written, rewrite it.
