# siddharthshah.me

Personal card. The home page is `public/index.html`, with the photo, icons and share image in `public/brand/`. No build step for the site itself.

Projects: edit `projects.json`, `covers/` or `case-studies/`, then run:

    python3 scripts/build-projects.py
    python3 scripts/build-case-studies.py

/os: run `python3 scripts/build-os.py path/to/os` (default `../os`). It reads the rules and test cases from the os repo; the requests shown are in `scripts/os-calls.json`.

`build-projects.py` also writes the 404 page (`public/404.html`).

Shared styles are `public/brand/tokens.css` (colours, font, corners; every page), `site.css` and `cards.css`. After changing any of them, run all three; after `tokens.css`, run the resume build below as well.

Link preview image and icons: after changing a colour, the font, the portrait or the line on the card, run `node scripts/brand-images.js` (needs Playwright with Chromium), then rebuild every page.

/resume: run `python3 scripts/build-resume.py path/to/resume.md` (default `../resume/resume.md`) to rewrite `public/resume/index.html`. Edit `scripts/resume.template.html`, not the page. The PDF and Word files come from the resume repo.

`DESIGN.md` starts with a block of tokens generated from `tokens.css`. After changing a token, run `python3 scripts/design-tokens.py`.

Checks, also run by CI on every pull request:

    python3 .github/scripts/check_site.py
    python3 .github/scripts/check_brand.py
    python3 .github/scripts/test_build_resume.py
    python3 scripts/design-tokens.py --check

The look and its rules are in `DESIGN.md`; working rules are in `CLAUDE.md`.

Run locally: `python3 -m http.server 8000 --directory public`

Deployed on Render as a static site from `render.yaml`, in the personal Render workspace.
