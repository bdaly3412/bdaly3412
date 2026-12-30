import copy
import json
import re
import sys
import unittest
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build  # noqa: E402
import figures  # noqa: E402
import stats  # noqa: E402
from draw import Figure  # noqa: E402

SNAPSHOT = json.loads((ROOT / "data" / "stats.json").read_text(encoding="utf-8"))
README = (ROOT / "README.md").read_text(encoding="utf-8")


def variant(**changes):
    data = copy.deepcopy(SNAPSHOT)
    data["tokenscope"].update(changes)
    return data


EMPTY = variant(merged_total=0, merged_by_others=0, other_authors=0, merged_by_day={}, releases=[])
HUGE = variant(merged_total=12345, merged_by_others=6789, other_authors=1234, merged_by_day={SNAPSHOT["as_of"]: [180, 77]},
               releases=[{"tag": "v10.10.10-rc1", "date": SNAPSHOT["as_of"]}] * 6)


class Figures(unittest.TestCase):
    def test_well_formed_and_self_contained(self):
        allowed = {"svg", "title", "desc", "defs", "g", "path", "rect", "use", "clipPath"}
        for data in (SNAPSHOT, EMPTY, HUGE):
            for name, svg in figures.all_figures(data).items():
                with self.subTest(name):
                    root = ET.fromstring(svg)
                    ids = {e.get("id") for e in root.iter() if e.get("id")}
                    for e in root.iter():
                        self.assertIn(e.tag.split("}")[1], allowed)
                        if href := e.get("href"):
                            self.assertTrue(href[0] == "#" and href[1:] in ids, href)
                    self.assertNotIn("nan", re.sub(r"<(title|desc).*?</\1>", "", svg))
                    self.assertLess(len(svg), 90_000)

    def test_text_stays_inside_the_figure(self):
        draw = Figure.text

        def checked(fig, x, y, text, size=13, face="mono", fill="text", anchor="start", tracking=0):
            used = draw(fig, x, y, text, size, face, fill, anchor, tracking)
            left = x - {"start": 0, "middle": 0.5, "end": 1}[anchor] * used
            self.assertTrue(-4 <= left and left + used <= fig.w + 4 and 0 < y <= fig.h, f"{text!r} leaves {fig.title!r}")
            return used

        with mock.patch.object(Figure, "text", checked):
            for data in (SNAPSHOT, EMPTY, HUGE):
                figures.all_figures(data)

    def test_same_snapshot_same_bytes(self):
        self.assertEqual(build.outputs(SNAPSHOT), build.outputs(copy.deepcopy(SNAPSHOT)))

    def test_days_before_the_repository_are_blank_not_zero(self):
        def baseline_ticks(created):
            svg = figures.releases("dark", False, variant(created=created, merged_by_day={})).svg()
            return svg.count('stroke="#5e6e63" stroke-width="1"')
        self.assertEqual(baseline_ticks("2020-01-01"), 42)
        self.assertEqual(baseline_ticks(SNAPSHOT["as_of"]), 1)


class Readme(unittest.TestCase):
    def test_pictures(self):
        blocks = re.findall(r"<picture>.*?</picture>", README, re.S)
        self.assertEqual(len(blocks), 4)
        # Without a block-level tag in front, GitHub's Markdown ends the paragraph at <source> and drops the image.
        self.assertEqual(len(re.findall(r'^<p><a href="[^"]+"><picture>$', README, re.M)), 4)
        for block in blocks:
            files = re.findall(r'(?:srcset|src)="([^"]+)"', block)
            # The order matters: see "How the images are chosen" in AGENTS.md.
            self.assertEqual([f.split("-", 1)[1] for f in files],
                             ["wide-dark.svg", "narrow-dark.svg", "wide-light.svg", "narrow-light.svg"])
            for f in files:
                self.assertTrue((ROOT / f).is_file(), f)
            self.assertGreater(len(re.search(r'alt="([^"]*)"', block)[1]), 60)

    def test_verdict_alt_text_matches_the_figure(self):
        self.assertIn(f'alt="{figures.VERDICT}"', README)
        for passed, total, cost in (figures.BEFORE, figures.AFTER):
            self.assertIn(f"{passed} of {total}", figures.VERDICT)
            self.assertIn(f"{int(cost + 0.5):,}", figures.VERDICT)

    def test_titles_from_other_repositories_cannot_inject_markup(self):
        out = build.upstream([{"kind": "pull request", "state": "merged", "number": 1, "repo": "a/b",
                               "title": "x](http://evil) <img src=x> `y`\n# @someone"}])
        self.assertEqual(out.count("\n"), 1)
        self.assertNotRegex(out, r"<img|(?<!\\)`|x\]|(?<!\\)@")
        with self.assertRaises(ValueError):
            build.upstream([{"kind": "issue", "state": "open", "number": 1, "repo": "a/b) [x](c", "title": ""}])

    def test_no_personal_or_secret_material(self):
        self.assertNotRegex(README + json.dumps(SNAPSHOT), r"gh[pousr]_\w{20}|github_pat_")
        # Titles of public pull requests may hold "pkg@1.2.3" or a path, so only our own words are held to this.
        own = build.UPSTREAM.sub("", README) + json.dumps(SNAPSHOT["tokenscope"])
        self.assertNotRegex(own, r"[\w.+-]+@[\w-]+\.\w+|/home/")


def pull(number, login="bdaly3412", kind="User", merged="2026-12-20T00:00:00Z"):
    return {"number": number, "user": login and {"login": login, "type": kind}, "merged_at": merged}


def found(number, repo, state="closed", **pr):
    return {"id": number, "number": number, "repository_url": f"{stats.API}/repos/{repo}", "title": "t", "state": state,
            **({"pull_request": pr} if pr else {})}


# 101 of Ben's own, then one each from a person, a bot and a deleted account, and one never merged: two pages.
PULLS = [pull(n) for n in range(101)] + [pull(101, "someone"), pull(102, "dependabot[bot]", "Bot"), pull(103, None), pull(104, merged=None)]
FOUND = [found(1, "x/open", merged_at="2026-12-20T00:00:00Z"), found(2, "x/secret", merged_at="2026-12-20T00:00:00Z"),
         found(3, "x/open"), found(4, "x/open", merged_at=None), found(5, "x/open", "open", merged_at=None), found(6, "x/open", "open")]


def fake_api(private=(), items=FOUND, total=len(FOUND), partial=False):
    def get(path, page=1, per_page=100, **query):
        part = slice((page - 1) * per_page, page * per_page)
        if path == "search/issues":
            assert "-user:bdaly3412" in query["q"] and "is:public" in query["q"]
            return {"incomplete_results": partial, "total_count": total, "items": items[part]}
        if path.endswith("/pulls"):
            return PULLS[part]
        if path.endswith("/releases"):
            return [{"tag_name": t, "published_at": None if t == "draft" else "2026-12-12T00:00:00Z", "draft": t == "draft",
                     "prerelease": False} for t in ("v0.9.0", "v0.10.0", "draft")][part]
        return {"private": path.removeprefix("repos/") in private, "created_at": "2026-12-01T00:00:00Z"}
    return mock.patch.object(stats, "get", get)


class Fetch(unittest.TestCase):
    def test_counts(self):
        with fake_api(private={"x/secret"}):
            data = stats.fetch(date(2026, 12, 30))
        ts = data["tokenscope"]
        self.assertEqual((ts["merged_total"], ts["merged_by_others"], ts["other_authors"]), (103, 2, 2))
        self.assertEqual(ts["merged_by_day"], {"2026-12-20": [101, 2]})
        self.assertEqual([r["tag"] for r in ts["releases"]], ["v0.10.0", "v0.9.0"])
        self.assertEqual([(u["number"], u["kind"], u["state"]) for u in data["upstream"]],
                         [(1, "pull request", "merged"), (5, "pull request", "open"), (6, "issue", "open")])

    def test_partial_or_failed_reads_change_nothing(self):
        for broken in (dict(partial=True), dict(total=len(FOUND) + 1), dict(items=FOUND[:-1] + FOUND[:1])):
            with self.subTest(broken), fake_api(**broken), self.assertRaises(RuntimeError):
                stats.fetch()
        with mock.patch.object(build, "fetch", side_effect=OSError), mock.patch.object(Path, "write_text") as write:
            with self.assertRaises(OSError):
                build.main(["fetch"])
        write.assert_not_called()

    def test_private_flagship_is_refused(self):
        with fake_api(private={stats.REPO}), self.assertRaises(RuntimeError):
            stats.fetch()


if __name__ == "__main__":
    unittest.main()
