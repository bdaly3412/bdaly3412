"""Build the profile: python scripts/build.py [fetch] [--check]

    build.py          redraw assets/ and the generated part of README.md from data/stats.json
    build.py fetch    refresh data/stats.json from GitHub first
    build.py --check  change nothing; fail if a committed file is not what the snapshot produces
"""
import json
import re
import sys
from html import escape
from pathlib import Path

from figures import all_figures, releases
from stats import fetch

ROOT = Path(__file__).resolve().parent.parent
SNAPSHOT = ROOT / "data" / "stats.json"
UPSTREAM = re.compile(r"(<!-- upstream:start -->\n).*?(<!-- upstream:end -->)", re.S)
CHART_ALT = re.compile(r'(releases-narrow-light\.svg" width="100%" alt=")[^"]*(")')


def plain(title):
    """A title from another repository, safe to place in Markdown."""
    title = re.sub(r"^\[[^\]]*\]:?\s*", "", " ".join(title.replace("`", "").split()))  # drops a leading "[Bug]:"
    return re.sub(r"([\\*_{}\[\]()#+!|~@:$])", r"\\\1", title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def upstream(items):
    """Merged first, then open. README.md links to the full list, closed ones included."""
    order = {"merged": 0, "open": 1}
    shown = sorted(items, key=lambda i: (order[i["state"]], i["kind"] != "pull request"))[:6]
    lines = []
    for i in shown:
        if not re.fullmatch(r"[\w.-]+/[\w.-]+", i["repo"]):
            raise ValueError(f"unexpected repository name {i['repo']!r}")
        path = "pull" if i["kind"] == "pull request" else "issues"
        lines.append(f"- [{i['repo']}#{i['number']}](https://github.com/{i['repo']}/{path}/{i['number']}) "
                     f"{plain(i['title'])} ({i['state']} {i['kind']})")
    return "\n".join(lines or ["Nothing merged or open at the moment."]) + "\n"


def outputs(stats):
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    for pattern, new in ((UPSTREAM, upstream(stats["upstream"])), (CHART_ALT, escape(releases("light", False, stats).desc))):
        readme, count = pattern.subn(lambda m: m[1] + new + m[2], readme)
        if count != 1:
            raise ValueError(f"README.md needs exactly one match for {pattern.pattern}")
    files = {ROOT / "assets" / name: svg for name, svg in all_figures(stats).items()}
    files[ROOT / "README.md"] = readme
    return files


def main(args):
    if set(args) - {"fetch", "--check"}:
        sys.exit(__doc__)
    text = SNAPSHOT.read_text(encoding="utf-8") if "fetch" not in args else json.dumps(fetch(), indent=1, ensure_ascii=False) + "\n"
    files = outputs(json.loads(text))  # everything is drawn before anything is written
    files[SNAPSHOT] = text
    stale = [p for p, body in files.items() if not p.exists() or p.read_text(encoding="utf-8") != body]
    names = ", ".join(sorted(str(p.relative_to(ROOT)) for p in stale)) or "nothing"
    if "--check" in args:
        sys.exit(f"out of date: {names}" if stale else 0)
    for path in stale:
        path.parent.mkdir(exist_ok=True)
        path.write_text(files[path], encoding="utf-8", newline="\n")
    print(f"updated: {names}")


if __name__ == "__main__":
    main(sys.argv[1:])
