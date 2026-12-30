"""The figures. Each has a wide layout (GitHub's 846px column) and a narrow one (phones, small tablets).

Show, do not explain: a figure is read by its shapes first, and its words are short labels.
"""
from datetime import date
from math import ceil, floor

from draw import Figure, width

WIDE, NARROW = 846, 320


def figure(narrow, h, theme, title, desc):
    return Figure(NARROW if narrow else WIDE, h, theme, title, desc)


def tick(fig, x, y, s, stroke, w=3):
    fig.line(x, y + s * 0.55, x + s * 0.36, y + s * 0.9, stroke, w)
    fig.line(x + s * 0.30, y + s * 0.9, x + s, y + s * 0.15, stroke, w)


def cross(fig, x, y, s, stroke, w=3):
    fig.line(x, y, x + s, y + s, stroke, w)
    fig.line(x, y + s, x + s, y, stroke, w)


def arrow(fig, x1, y1, x2, y2):
    """Horizontal or downward."""
    fig.line(x1, y1, x2, y2, "rule", 2)
    for side in (-6, 6):
        if y1 == y2:
            fig.line(x2 - 6, y2 + side, x2 + 1, y2, "rule", 2)
        else:
            fig.line(x2 + side, y2 - 6, x2, y2 + 1, "rule", 2)


def masthead(theme, narrow):
    tag = ("I measure what AI agents", "cost per successful task.") if narrow else ("I measure what AI agents cost per successful task.",)
    lines = ("Benjamin", "Baker") if narrow else ("Benjamin Baker",)
    w = NARROW if narrow else WIDE
    tracking = -12
    # The full stop is a square, sized with the type.
    size = (w - 8) / (max(width(t, 1, "display", tracking) for t in lines) + (0 if narrow else 0.2))
    step, first = size * 0.86, size * 0.80
    last = first + step * (len(lines) - 1)
    fig = figure(narrow, round(last + size * 0.22 + 26 * len(tag) + 14), theme, "Benjamin Baker",
                 "Benjamin Baker. I measure what AI agents cost per successful task.")
    for i, line in enumerate(lines):
        used = fig.text(0, first + i * step, line, size, "display", "ink", tracking=tracking)
    dot = size * 0.15
    fig.rect(used + size * 0.04, last - dot, dot, dot, fill="accent")
    for i, line in enumerate(tag):
        fig.text(1, last + size * 0.22 + 24 + i * 26, line, 20 if narrow else 23, "sans", "text")
    return fig


def flow(theme, narrow):
    """What TokenScope does, in three pictures."""
    fig = figure(narrow, 372 if narrow else 196, theme, "What TokenScope does",
                 "TokenScope reads Claude Code, Codex and Hermes Agent sessions on your own machine. First it shows where the context "
                 "goes, then it ranks what to change, then it helps you check the change against tasks that passed. No telemetry.")
    steps = (("See", "where context goes"), ("Change", "the biggest waste first"), ("Check", "tasks still pass"))

    def icon(i, x, y):
        if i == 0:  # one bar, split
            at = x
            for part, fill in ((34, "ink"), (20, "rule"), (10, "accent")):
                fig.rect(at, y + 20, part, 24, fill=fill)
                at += part + 2
        elif i == 1:  # ranked list
            for k, (long, fill) in enumerate(((66, "accent"), (44, "ink"), (26, "ink"))):
                fig.rect(x, y + 10 + k * 17, long, 11, fill=fill)
        else:
            tick(fig, x + 6, y + 8, 48, "accent", 8)

    for i, (verb, what) in enumerate(steps):
        if narrow:
            y = i * 104
            fig.rect(0, y, fig.w, 80, stroke="line", sw=1.5)
            icon(i, 18, y + 8)
            fig.text(108, y + 38, verb, 27, "display", "ink")
            fig.text(108, y + 62, what, 14, "sans", "text")
            if i:
                arrow(fig, fig.w / 2, y - 22, fig.w / 2, y - 3)
        else:
            x = i * 298
            fig.rect(x, 0, 250, 160, stroke="line", sw=1.5)
            icon(i, x + 22, 20)
            fig.text(x + 22, 115, verb, 32, "display", "ink")
            fig.text(x + 22, 142, what, 15, "sans", "text")
            if i:
                arrow(fig, x - 42, 80, x - 8, 80)
    fig.text(0, fig.h - (30 if narrow else 6), "Claude Code · Codex · Hermes Agent", 13, fill="mute")
    if not narrow:
        fig.text(fig.w, fig.h - 6, "runs on your machine, no telemetry", 13, fill="mute", anchor="end")
    else:
        fig.text(0, fig.h - 6, "runs on your machine, no telemetry", 13, fill="mute")
    return fig


# Output of `tokenscope experiment report` on `tokenscope demo --days 14` (seed 7), a change marked five days back.
# Reproduced 30 December 2026; the same figures are in TokenScope's README.
BEFORE, AFTER = (7, 10, 1_202_221.5), (8, 10, 976_152.5)
DIFF, LOW, HIGH = -226_069.0, -1_067_232.8, 362_299.5


VERDICT = (
    "19% cheaper? Not proven. TokenScope compares one change on its synthetic demo. Before: 7 of 10 tasks passed, at 1,202,222 weighted units per successful "
    "task. After: 8 of 10 passed, at 976,153, which looks 19% cheaper. The 90% interval for the difference runs from 1.07 million "
    "units cheaper to 0.36 million dearer, so it includes no change and could be luck. Verdict: no detectable change."
)


def verdict(theme, narrow):
    fig = figure(narrow, 392 if narrow else 290, theme, "19% cheaper? Not proven.", VERDICT)
    w = fig.w
    rows = (("before", BEFORE, "rule"), ("after", AFTER, "ink"))
    top = BEFORE[2]
    if not narrow:
        fig.text(100, 16, "tasks passed", 14, "sans", "mute")
        fig.text(420, 16, "cost of each passed task", 14, "sans", "mute")
    for i, (label, (passed, total, cost), fill) in enumerate(rows):
        shown = f"{cost / 1e6:.2f}M" if cost >= 1e6 else f"{floor(cost / 1e3 + 0.5)}k"
        if narrow:
            y = i * 108
            fig.text(0, y + 18, label, 18, "medium", "ink")
            fig.text(w, y + 18, f"{passed} of {total} passed", 14, "sans", "text", "end")
            for k in range(total):
                x = k * 32.4
                if k < passed:
                    fig.rect(x, y + 30, 27, 27, fill="ink")
                else:
                    fig.rect(x, y + 30, 27, 27, stroke="rule", sw=1.5)
                    cross(fig, x + 8, y + 38, 11, "rule", 2)
            long = 230 * cost / top
            fig.rect(0, y + 66, long, 18, fill=fill)
            fig.text(long + 10, y + 81, shown, 18, "medium", "ink")
        else:
            y = 34 + i * 56
            fig.text(0, y + 24, label, 20, "medium", "ink")
            for k in range(total):
                x = 100 + k * 28
                if k < passed:
                    fig.rect(x, y + 5, 24, 24, fill="ink")
                else:
                    fig.rect(x, y + 5, 24, 24, stroke="rule", sw=1.5)
                    cross(fig, x + 7, y + 12, 10, "rule", 2)
            long = 320 * cost / top
            fig.rect(420, y + 5, long, 24, fill=fill)
            fig.text(420 + long + 12, y + 24, shown, 20, "medium", "ink")
    base = 222 if narrow else 160
    fig.line(0, base, w, base, "line", 1.5)
    size = w / width("19% cheaper?", 1, "display", -12) if narrow else 76
    if narrow:
        fig.text(-2, base + 58, "19% cheaper?", size, "display", "mute", tracking=-12)
        fig.text(-2, base + 58 + size * 0.95, "Not proven.", size, "display", "accent", tracking=-12)
        fig.text(0, fig.h - 26, "Ten tasks each could be luck.", 15, "sans", "text")
        fig.text(0, fig.h - 6, "synthetic demo, weighted units, not money", 12, fill="mute")
    else:
        used = fig.text(-3, base + 82, "19% cheaper? ", size, "display", "mute", tracking=-12)
        fig.text(-3 + used, base + 82, "Not proven.", size, "display", "accent", tracking=-12)
        fig.text(0, fig.h - 6, "Ten tasks each is too few to rule out luck.", 16, "sans", "text")
        fig.text(w, fig.h - 6, "synthetic demo, weighted units, not money", 13, fill="mute", anchor="end")
    return fig


def measured(theme, narrow):
    """Three results, each drawn, each with its scope under it."""
    fig = figure(narrow, 516 if narrow else 170, theme, "TokenScope, measured",
                 "TokenScope captured 2,214 of 2,214 successful main calls in closed sessions over three days of my own Hermes use, "
                 "checked against Hermes records. Median run latency changed by +0.28% (95% interval -0.30% to +1.57%) in 240 paired "
                 "trials on a local synthetic fixture and an idle host. Costing by session and profile matched 12 of 12 runs, against 5 "
                 "of 12 by time window, in one pilot of four tasks; the better method is not yet released.")
    tiles = (("2,214 / 2,214", "calls captured", ("3 days of my own use,", "checked against Hermes")),
             ("+0.28%", "change in run time", ("95% range −0.30 to +1.57%", "240 paired local test runs")),
             ("12 / 12", "run costs matched", ("old method: 5 / 12", "4-task pilot, unreleased")))
    for i, (big, label, scope) in enumerate(tiles):
        x, y, w = (0, i * 176, NARROW) if narrow else (i * 290, 0, 266)
        fig.line(x, y + 1, x + w, y + 1, "ink", 2)
        fig.text(x, y + 52, big, 44, "display", "ink", tracking=-6)
        fig.text(x, y + 78, label, 16, "sans", "ink")
        if i == 0:
            fig.rect(x, y + 94, w, 22, fill="accent")
        elif i == 1:
            for k, (name, share, fill) in enumerate((("off", 1, "rule"), ("on", 1.0028, "accent"))):
                fig.text(x, y + 102 + k * 18, name, 12, fill="mute")
                fig.rect(x + 30, y + 92 + k * 18, (w - 32) * share, 12, fill=fill)
        else:
            for k, (got, fill) in enumerate(((12, "accent"), (5, "rule"))):
                for n in range(12):
                    cell = x + n * 22, y + 92 + k * 18, 18, 12
                    fig.rect(*cell, **({"fill": fill} if n < got else {"stroke": "line", "sw": 1.5}))
        for k, line in enumerate(scope):
            fig.text(x, y + 142 + k * 18, line, 13, "sans", "mute")
    return fig


def plural(n, one, many=None):
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def long_date(day):
    return f"{day.day} {day:%b %Y}"


def releases(theme, narrow, stats):
    """One square per merged pull request, those from other people in green."""
    ts, end = stats["tokenscope"], date.fromisoformat(stats["as_of"])
    total, others, tags = ts["merged_total"], ts["merged_by_others"], ts["releases"]
    people = f"from {plural(ts['other_authors'], 'other person', 'other people')}"
    latest = f"latest {tags[0]['tag']}" if tags else "none yet"
    cols, pitch, most = (16, 20, 14) if narrow else (22, 23, 9)
    unit = max(1, ceil(total / (cols * most)))  # pull requests per square
    marks = ceil(total / unit)
    green = min(marks, ceil(others / unit))
    cols = max(range(cols, cols - 4, -1), key=lambda c: (marks % c or c) / c)
    grid = ceil(marks / cols) * pitch
    x0, y0 = (0, 172) if narrow else (340, 4)
    fig = figure(narrow, y0 + max(grid, 0 if narrow else 184) + 30, theme, "TokenScope: merged pull requests and releases",
                 f"{plural(total, 'merged pull request')}, {others:,} {people}. {plural(len(tags), 'release')}, {latest}. "
                 f"One square per {'merged pull request' if unit == 1 else f'{unit} merged pull requests'}, up to {long_date(end)}. "
                 "Dependency bots are not counted.")
    facts = ((total, "pull requests merged", "ink"), (others, people, "accent"), (len(tags), f"releases, {latest}", "ink"))
    for i, (value, label, fill) in enumerate(facts):
        y = 44 + i * (54 if narrow else 66)
        fig.text(0, y, f"{value:,}", 44 if narrow else 52, "display", fill)
        fig.text(108 if narrow else 132, y - 6, label, 14 if narrow else 16, "sans", "text")
    for n in range(marks):
        fig.rect(x0 + n % cols * pitch, y0 + n // cols * pitch, pitch - 4, pitch - 4, fill="accent" if n >= marks - green else "ink")
    key = "1 square = 1 merge" if unit == 1 else f"1 square = {unit} merges"
    fig.text(x0, fig.h - 6, f"{key} · to {long_date(end)}", 13, fill="mute")
    return fig


def recovery(theme, narrow):
    fig = figure(narrow, 636 if narrow else 274, theme, "A lost reply is never sent twice",
                 "The control plane saves its intent, then sends the request once. The reply is lost. It checks, without writing, "
                 "whether the write landed. If it finds proof it carries on. If not, it stops and reports the outcome as unknown. "
                 "It never sends the request again. In a local pilot all 6 scenarios passed. With resending on recovery added as a "
                 "deliberate bug, only 1 of 6 passed. One worker and one write operation; not an exactly-once guarantee.")
    steps = ("save intent", "send once", "reply lost", "check")

    def icon(i, x, y):  # in a 40px square
        if i == 0:
            fig.rect(x + 7, y + 3, 26, 34, stroke="ink", sw=2.5)
            for k in range(3):
                fig.line(x + 13, y + 13 + k * 7, x + 27, y + 13 + k * 7, "ink", 2)
        elif i == 1:
            arrow(fig, x + 4, y + 20, x + 34, y + 20)
            fig.rect(x + 2, y + 14, 12, 12, fill="ink")
        elif i == 2:
            cross(fig, x + 8, y + 8, 24, "ink", 5)
        else:  # a lens
            fig.rect(x + 4, y + 4, 24, 24, stroke="ink", sw=3.5)
            fig.line(x + 27, y + 27, x + 37, y + 37, "ink", 5)

    for i, step in enumerate(steps):
        x, y = (64, i * 86) if narrow else (i * 160, 0)
        bw, bh = (192, 64) if narrow else (124, 112)
        fig.rect(x, y, bw, bh, stroke="ink" if i == 2 else "line", sw=1.5)
        if narrow:
            icon(i, x + 16, y + 12)
            fig.text(x + 72, y + 38, step, 15, "medium", "ink")
            if i:
                arrow(fig, fig.w / 2, y - 20, fig.w / 2, y - 3)
        else:
            icon(i, x + 42, y + 22)
            fig.text(x + 62, y + 92, step, 15, "medium", "ink", "middle")
            if i:
                arrow(fig, x - 32, 56, x - 6, 56)
    ends = (("found", "carry on", "accent"), ("not found", "stop: unknown", "ink"))
    for i, (when, then, fill) in enumerate(ends):
        x, y, bw, bh = (i * 164, 368, 156, 86) if narrow else (660, i * 60, 186, 52)
        fig.rect(x, y, bw, bh, stroke=fill, sw=2)
        if i:
            fig.rect(x + 14, y + bh / 2 - 9, 18, 18, fill=fill)
        else:
            tick(fig, x + 12, y + bh / 2 - 12, 22, fill, 4)
        fig.text(x + 44, y + bh / 2 - 4, when, 13, fill="mute")
        fig.text(x + 44, y + bh / 2 + 15, then, 13 if narrow else 15, "medium", fill)
    if narrow:
        fig.line(78, 342, 242, 342, "rule", 2)
        fig.line(160, 322, 160, 342, "rule", 2)
        for x in (78, 242):
            arrow(fig, x, 342, x, 365)
    else:
        fig.line(610, 56, 632, 56, "rule", 2)
        fig.line(632, 26, 632, 86, "rule", 2)
        for y in (26, 86):
            arrow(fig, 632, y, 654, y)

    base = 486 if narrow else 152
    fig.line(0, base, fig.w, base, "line", 1.5)
    size = 34 if narrow else 58
    fig.text(0, base + (48 if narrow else 74), "Never sent twice.", size, "display", "ink", tracking=-8)
    x0, y = (0, base + 72) if narrow else (460, base + 32)
    for label, passed, fill in (("as built", 6, "accent"), ("resend bug added", 1, "rule")):
        fig.text(x0, y + 15, label, 14, "sans", "text")
        for n in range(6):
            fig.rect(x0 + 124 + n * 22, y + 2, 17, 17, **({"fill": fill} if n < passed else {"stroke": "line", "sw": 1.5}))
        fig.text(x0 + 266, y + 15, f"{passed}/6", 14, "medium", "ink")
        y += 30
    fig.text(0, fig.h - 6, "local pilot: 1 worker, 1 write type. Not exactly-once.", 13 if narrow else 14, "sans", "mute")
    return fig


def bookings(theme, narrow):
    fig = figure(narrow, 250 if narrow else 150, theme, "100 attempts, 1 booking",
                 "Bayframe, a garage booking platform: in a local test, 100 concurrent attempts on one slot gave one booking. "
                 "PostgreSQL refuses the double booking. It is not in production and the source is private.")
    cols, pitch = (20, 16) if narrow else (25, 20)
    for n in range(100):
        fig.rect(n % cols * pitch, 4 + n // cols * pitch, pitch - 6, pitch - 6, fill="accent" if n == 0 else "rule")
    if narrow:
        arrow(fig, fig.w / 2, 90, fig.w / 2, 116)
        fig.text(fig.w / 2, 172, "1 booking", 52, "display", "accent", "middle")
        fig.text(fig.w / 2, 202, "100 attempts at once, one slot", 15, "sans", "text", "middle")
    else:
        arrow(fig, 520, 44, 576, 44)
        fig.text(600, 62, "1 booking", 58, "display", "accent")
        fig.text(0, 112, "100 attempts at once on one slot", 16, "sans", "text")
    fig.text(0, fig.h - 6, "local test, not in production" if narrow else "local test · not in production · private source", 13, fill="mute")
    return fig


def all_figures(stats):
    """{file name: svg}"""
    out = {}
    for name, make in (("masthead", masthead), ("flow", flow), ("verdict", verdict), ("measured", measured),
                       ("releases", lambda t, n: releases(t, n, stats)), ("recovery", recovery), ("bookings", bookings)):
        for theme in ("light", "dark"):
            for narrow in (False, True):
                out[f"{name}-{'narrow' if narrow else 'wide'}-{theme}.svg"] = make(theme, narrow).svg()
    return out
