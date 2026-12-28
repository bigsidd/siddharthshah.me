# siddharthshah.me

Personal card. The home page is `public/index.html`, with the photo, icons and share image in `public/brand/`. No build step for the site itself.

Projects: edit `projects.json`, `covers/` or `case-studies/`, then run:

    python3 scripts/build-projects.py
    python3 scripts/build-case-studies.py

/os: run `python3 scripts/build-os.py path/to/os` (default `../os`). It reads the rules and test cases from the os repo; the seven requests are in `scripts/os-calls.json`.

Shared styles are `public/brand/site.css` and `public/brand/cards.css`. After changing either, run all three.

/resume: run `python3 scripts/build-resume.py path/to/resume.md` (default `../resume/resume.md`) to rewrite `public/resume/index.html`. Edit `scripts/resume.template.html`, not the page. The PDF and Word files come from the resume repo.

Run locally: `python3 -m http.server 8000 --directory public`

Deployed on Render as a static site from `render.yaml`, in the personal Render workspace.
