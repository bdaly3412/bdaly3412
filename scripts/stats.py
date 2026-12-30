"""Read public GitHub data into the snapshot the figures and README are built from.

Everything here is visible to a signed-out visitor. A token is optional and only raises the rate limit.
Any failed, partial or malformed response raises, so the last good snapshot stays in place.
"""
import json
import os
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone

USER = "bdaly3412"
REPO = f"{USER}/tokenscope"
API = "https://api.github.com"
DAYS = 42
GHOST = {"login": "ghost", "type": "User"}  # how GitHub shows a deleted account


def get(path, **query):
    request = urllib.request.Request(f"{API}/{path}" + ("?" + urllib.parse.urlencode(query) if query else ""), headers={
        "Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28", "User-Agent": "profile-stats"})
    if token := os.environ.get("GITHUB_TOKEN"):
        # Not sent on if GitHub ever redirects to another host.
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def pages(path, pick=lambda body: body, **query):
    items, page = [], 1
    while True:
        batch = pick(get(path, per_page=100, page=page, **query))
        items += batch
        if len(batch) < 100:
            return items
        page += 1


def search(q):
    """Every result or an error. Search can return part of the results, or shift between pages."""
    totals = []

    def pick(body):
        totals.append(None if body["incomplete_results"] else body["total_count"])
        return body["items"]
    items = pages("search/issues", pick, q=q, sort="created", order="asc")
    if set(totals) != {len({item["id"] for item in items})}:
        raise RuntimeError(f"GitHub returned only part of the results for: {q}")
    return items


def public(items):
    """Drop anything in a repository that is not public. Needed only if someone runs this with a personal token."""
    visible = {}
    for item in items:
        url = item["repository_url"]
        if url not in visible:
            visible[url] = not get(url.removeprefix(API + "/"))["private"]
    return [item for item in items if visible[item["repository_url"]]]


def fetch(today=None):
    today = today or datetime.now(timezone.utc).date()
    first = (today - timedelta(days=DAYS - 1)).isoformat()
    repo = get(f"repos/{REPO}")
    if repo["private"]:
        raise RuntimeError(f"{REPO} is not public")

    # Oldest first, so a pull request opened while reading cannot shift an unread one between pages.
    closed = pages(f"repos/{REPO}/pulls", state="closed", sort="created", direction="asc")
    merged = {pr["number"]: (pr["merged_at"][:10], (pr["user"] or GHOST)["login"].lower()) for pr in closed
              if pr["merged_at"] and (pr["user"] or GHOST)["type"] != "Bot"}
    others = [login for _, login in merged.values() if login != USER]
    by_day = defaultdict(lambda: [0, 0])
    for day, login in merged.values():
        if first <= day <= today.isoformat():
            by_day[day][login != USER] += 1
    releases = [{"tag": r["tag_name"], "date": r["published_at"][:10]} for r in pages(f"repos/{REPO}/releases")
                if not r["draft"] and not r["prerelease"]]

    upstream = []
    for item in public(search(f"author:{USER} -user:{USER} is:public")):
        pr = item.get("pull_request")
        state = "merged" if pr and pr["merged_at"] else item["state"]
        if state in ("merged", "open"):
            upstream.append({"kind": "pull request" if pr else "issue", "state": state, "number": item["number"],
                             "repo": item["repository_url"].removeprefix(f"{API}/repos/"), "title": item["title"]})
    return {
        "as_of": today.isoformat(),
        "tokenscope": {
            "created": repo["created_at"][:10],
            "merged_total": len(merged),
            "merged_by_others": len(others),
            "other_authors": len(set(others)),
            "merged_by_day": dict(sorted(by_day.items())),
            "releases": sorted(releases, key=lambda r: (r["date"], [int(n) if n.isdigit() else 0 for n in r["tag"].lstrip("v").split(".")]), reverse=True),
        },
        "upstream": upstream,
    }
