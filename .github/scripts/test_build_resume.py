#!/usr/bin/env python3
"""Tests for scripts/build-resume.py, on a made-up resume."""
import importlib.util
import pathlib
import unittest

PATH = pathlib.Path(__file__).resolve().parents[2] / "scripts" / "build-resume.py"
spec = importlib.util.spec_from_file_location("build_resume", PATH)
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)

HEAD = """# Ada (Ad) Example
Analyst
London | ada@example.com | linkedin.com/in/ada | {phone}
**One line.**
A summary. [CONFIRM: a private note]
## Experience
"""
JOB = "**Acme** | Analyst | 2020 – 2024 (acquired by Beta)\n- **Did a thing**, twice.\n"
EARLY = """## Earlier experience
**Old Co** | Clerk | Mar 2014 – Jul 2015
- Filed it.
**Older Co** | Lead | Aug 2008 – Sep 2010
- Swept it.
"""


class BuildResume(unittest.TestCase):
    def test_phone_and_private_notes_never_reach_the_page(self):
        for phone in ("(555) 010-9999", "+1 555 010 9999", "555.010.9999", "5550109999", "555\u2013010\u20139999",
                      "(555) 010-9999 (cell)", "Phone: 555-010-9999", "555/010/9999 x2"):
            head, _, _, _ = build.parse(HEAD.format(phone=phone) + JOB)
            page = build.intro(head)
            self.assertNotIn("9999", page, phone)
            self.assertNotIn("private", page)
            self.assertIn("ada@example.com", page)

    def test_job_and_earlier_jobs(self):
        _, jobs, early, sections = build.parse(HEAD.format(phone="555-010-9999") + JOB + EARLY + "## Skills\n- One\n")
        self.assertEqual([(j["company"], j["title"], j["dates"], j["acquired"]) for j in jobs],
                         [("Acme", "Analyst", "2020 – 2024", "acquired by Beta")])
        self.assertEqual([(j["company"], j["bullets"]) for j in early], [("Old Co", ["Filed it."]), ("Older Co", ["Swept it."])])
        self.assertEqual(sections, [("Skills", ["- One"])])
        self.assertIn("<li><strong>Did a thing</strong>, twice.</li>", build.job(jobs[0], 0))

    def test_earlier_jobs_fold_into_one_line(self):
        _, _, early, _ = build.parse(HEAD.format(phone="555-010-9999") + JOB + EARLY)
        page = build.earlier(early)
        self.assertIn('<h2>Earlier</h2><span class="dates">2008 – 2015</span><span class="n">2 jobs</span>', page)
        self.assertIn('<strong>Older Co</strong>, Lead</span><span class="dates">2008 – 2010</span><p>Swept it.</p>', page)
        self.assertNotIn("<details open", page)
        early[0]["bullets"].clear()
        with self.assertRaises(SystemExit):
            build.earlier(early)

    def test_project_names_link_to_their_pages(self):
        page = build.more("Projects", ["**Products and tools** | Scout, MoMoney, Scouting | siddharthshah.me/projects"])
        self.assertIn('<a class="u" href="/projects/scout/">Scout</a>, <a class="u" href="/projects/momoney/">MoMoney</a>, Scouting', page)
        page = build.more("Projects", ["**Scout and MoMoney** | Two tools | siddharthshah.me/projects/"])
        self.assertIn('<li><a class="u" href="/projects/scout/">Scout</a> and <a class="u" href="/projects/momoney/">MoMoney</a>: Two tools</li>', page)

    def test_the_page_carries_the_current_slide(self):
        self.assertIn(build.slide(), build.OUT.read_text(encoding="utf-8"))

    def test_unreadable_input_stops_the_build(self):
        for bad in ("**Earlier:** Old Co, Clerk, 2011–2014\n", "Text before any job\n", JOB + "## Earlier experience\nText before any earlier job\n"):
            with self.assertRaises(SystemExit):
                build.parse(HEAD.format(phone="555-010-9999") + bad)


if __name__ == "__main__":
    unittest.main()
