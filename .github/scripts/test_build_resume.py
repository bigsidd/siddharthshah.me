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
        _, jobs, early, _ = build.parse(HEAD.format(phone="555-010-9999") + JOB + "**Earlier:** Old Co, Clerk, 2011–2014.\n")
        self.assertEqual([(j["company"], j["title"], j["dates"], j["acquired"]) for j in jobs],
                         [("Acme", "Analyst", "2020 – 2024", "acquired by Beta")])
        self.assertEqual(early, [("Old Co", "Clerk", "2011 – 2014")])
        self.assertIn('<strong class="lead">Did a thing<span class="c">,</span></strong> <span class="rest">twice.</span>', build.job(jobs[0], 0))

    def test_earlier_jobs_become_one_sentence(self):
        jobs = [("Movoto", "Clerk", "2014 – 2015"), ("Dossier Group", "Clerk", "2008 – 2010")]
        self.assertIn("<h2>Before that, 2008 to 2015</h2>", build.earlier(jobs))
        with self.assertRaises(SystemExit):
            build.earlier(jobs + [("Old Co", "Clerk", "2011 – 2014")])

    def test_the_page_carries_the_current_slide(self):
        self.assertIn(build.slide(), build.OUT.read_text(encoding="utf-8"))

    def test_unreadable_input_stops_the_build(self):
        for bad in ("**Earlier:** Old Co, 2011\n", "Text before any job\n"):
            with self.assertRaises(SystemExit):
                build.parse(HEAD.format(phone="555-010-9999") + bad)


if __name__ == "__main__":
    unittest.main()
