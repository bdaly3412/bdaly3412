"""The four figures. Each has a wide layout (GitHub's 846px column) and a narrow one (phones, small tablets)."""
import textwrap
from datetime import date, timedelta
from math import ceil, floor

from draw import EM, Figure, layout, sample, segments, width

WIDE, NARROW = 846, 320

# The page the name is selected from. Every line is a rule TokenScope or the control plane is built on.
RULES = (
    "a cheaper run that fails the task is not an improvement. unknown is not zero: a missing token count is stored as unknown. "
    "missing data counts against the claim. estimates stay separate from measurements. association is not proof: a before-and-after "
    "comparison shows what moved, not why. record the intent before the request leaves. after a crash, check what survived before "
    "acting again. a timeout is not a failure, and a lost reply is not a lost write. if the outcome cannot be proved, stop and say so. "
    "never resend a request that may already have taken effect. count every attempt, failed ones included, and divide by the work that "
    "passed. state the scope in the same sentence as the number. with ten outcomes a side, a large saving can still be noise. declare "
    "the margin first, then run the test. publish the result that says nothing changed. "
)


def masthead(theme, narrow):
    lines = ["Benjamin", "Baker."] if narrow else ["Benjamin Baker."]
    w, size, leading, rows = (NARROW, 4.2, 4.9, 36) if narrow else (WIDE, 6.5, 7.5, 24)
    fig = Figure(w, rows * leading, theme, "Benjamin Baker",
                 "The name Benjamin Baker shown as selected text on a page of engineering rules. "
                 "The page begins: a cheaper run that fails the task is not an improvement. Unknown is not zero.")
    cell, cols, tracking = size * 0.6, int(w / (size * 0.6)), -22
    longest = max(lines, key=lambda t: width(t, 1, "display", tracking))
    big = w / (width(longest, 1, "display", tracking) - 0.05)
    first = big * (0.79 if narrow else 0.86) + leading * (0 if narrow else 1.5)
    left, step = -big * 0.045, big * 0.80

    shape, stop = [], None
    for i, line in enumerate(lines):
        for char, gx in layout(line, "display", tracking)[0]:
            def place(p, gx=gx, i=i):
                return left + (p[0] + gx) * big / EM, first + i * step + p[1] * big / EM
            outline = [(place(a), place(b)) for a, b in segments("display", char)]
            shape += outline
            if char == ".":
                stop = outline
    nx, ny = 3, 5  # samples per cell; a cell is selected when more than half of them fall inside a letter
    xs = [(i + 0.5) * cell / nx for i in range(cols * nx)]
    ys = [(i + 0.5) * leading / ny for i in range(rows * ny)]
    inside = sample(shape, xs, ys)
    dot = min(min(a[0], b[0]) for a, b in stop) - cell, min(min(a[1], b[1]) for a, b in stop) - leading
    selected = {"ink": [], "accent": []}
    for r in range(rows):
        start = None
        for c in range(cols + 1):
            on = c < cols and 2 * sum(inside[r * ny + j][c * nx + i] for j in range(ny) for i in range(nx)) > nx * ny
            if on and start is None:
                start = c
            elif not on and start is not None:
                fill = "accent" if start * cell > dot[0] and r * leading > dot[1] else "ink"
                selected[fill].append((r, start, c))
                start = None
    fig.page(textwrap.wrap(RULES * 12, cols)[:rows], size, leading, selected)
    return fig


# Output of `tokenscope experiment report` on `tokenscope demo --days 14` (seed 7), a change marked five days back.
# Reproduced 30 December 2026; the same figures are in TokenScope's README.
BEFORE, AFTER = (7, 10, 1_202_221.5), (8, 10, 976_152.5)
DIFF, LOW, HIGH = -226_069.0, -1_067_232.8, 362_299.5


VERDICT = (
    "TokenScope compares one change on its synthetic demo. Before: 7 of 10 tasks passed, at 1,202,222 weighted units per successful "
    "task. After: 8 of 10 passed, at 976,153, which looks 19% cheaper. The 90% interval for the difference runs from 1.07 million "
    "units cheaper to 0.36 million dearer, so it includes no change. Cost per successful task: unclear. Verdict: no detectable change."
)


def verdict(theme, narrow):
    fig = Figure(NARROW if narrow else WIDE, 424 if narrow else 356, theme, "19% cheaper. Not proven.",
                 VERDICT)
    w = fig.w
    if narrow:
        fig.text(0, 20, "tokenscope, synthetic demo", 12, fill="mute")
        size = w / width("19% cheaper.", 1, "display", -18)
        for i, (words, fill) in enumerate((("19% cheaper.", "mute"), ("Not proven.", "ink"))):
            fig.text(-2, 82 + i * size * 0.92, words, size, "display", fill, tracking=-18)
        y = 184
        for label, (passed, total, cost) in (("before", BEFORE), ("after", AFTER)):
            fig.text(0, y, label, 13, fill="mute")
            for i in range(total):
                fig.rect(64 + i * 14, y - 10, 11, 11, **({"fill": "ink"} if i < passed else {"stroke": "rule"}))
            fig.text(w, y, f"{floor(cost + 0.5):,}", 13, "medium", "ink", "end")
            y += 24
        fig.text(0, y + 1, "tasks passed", 12, fill="mute")
        fig.text(w, y + 1, "units per successful task", 12, fill="mute", anchor="end")
        axis, top = (0, w), 302
    else:
        fig.text(0, 25, "tokenscope experiment report", 13, fill="mute")
        fig.text(w, 25, "synthetic demo, ten outcomes a side", 13, fill="mute", anchor="end")
        size = 74
        used = fig.text(-3, 98, "19% cheaper. ", size, "display", "mute", tracking=-18)
        fig.text(-3 + used, 98, "Not proven.", size, "display", "ink", tracking=-18)
        x0, y = 212, 146
        for label, (passed, total, cost) in (("before", BEFORE), ("after", AFTER)):
            fig.text(0, y, label, 14, fill="mute")
            for i in range(total):
                fig.rect(x0 + i * 17, y - 11, 13, 13, **({"fill": "ink"} if i < passed else {"stroke": "rule"}))
            fig.text(x0 + 186, y, f"{passed} of {total} passed", 14, fill="text")
            used = fig.text(w, y, " units per successful task", 14, fill="mute", anchor="end")
            fig.text(w - used, y, f"{floor(cost + 0.5):,}", 14, "medium", "ink", "end")
            y += 26
        fig.text(0, 236, "difference", 14, fill="mute")
        fig.text(0, 255, "90% interval", 14, fill="mute")
        axis, top = (x0, w), 232

    # Interval: one scale, the zero line drawn through it.
    lo, hi = -1_200_000, 480_000
    def at(v):
        return axis[0] + (v - lo) / (hi - lo) * (axis[1] - axis[0])
    if narrow:
        fig.text(0, top - 46, "difference, 90% interval", 12, fill="mute")
    fig.line(axis[0], top, axis[1], top, "line")
    fig.rect(at(LOW), top - 4, at(HIGH) - at(LOW), 8, fill="rule")
    fig.rect(at(DIFF) - 3, top - 11, 6, 22, fill="ink")
    fig.rect(at(0) - 1, top - 18, 2, 31, fill="accent")
    small = 12 if narrow else 13
    fig.text(at(LOW), top + 28, "1.07M cheaper", small, fill="text")
    fig.text(axis[1], top + 28, "0.36M dearer", small, fill="text", anchor="end")
    fig.text(at(0), top - 25, "no change", small, "medium", "accent", "middle")

    base = fig.h - 1
    fig.line(0, base - (74 if narrow else 48), w, base - (74 if narrow else 48), "line")
    if narrow:
        fig.text(0, base - 46, "no detectable change", 19, "medium", "ink")
        fig.text(0, base - 22, "cost per successful task: unclear", 12, fill="text")
    else:
        fig.text(0, base - 14, "verdict", 14, fill="mute")
        fig.text(x0, base - 13, "no detectable change", 20, "medium", "ink")
        fig.text(w, base - 14, "cost per successful task: unclear", 14, fill="text", anchor="end")
    return fig


def recovery(theme, narrow):
    fig = Figure(NARROW if narrow else WIDE, 290 if narrow else 186, theme, "What happens when the reply never comes back",
                 "The control plane saves its intent, then sends the request once. The reply is lost and the worker dies. After a restart "
                 "it checks, without writing, whether the write landed. If it finds proof it saves the result and carries on. If not, it stops "
                 "and reports the outcome as unknown. It never sends the request again.")
    w = fig.w
    steps = ("save the intent", "send once", "reply lost", "restart", "did the write land?")
    ends = (("proof found", "save the result, carry on", "accent"), ("no proof", "stop: outcome unknown", "ink"))
    if narrow:
        y = 34
        for i, step in enumerate(steps):
            lost = step == "reply lost"
            if i:
                fig.line(5.5, y - 24, 5.5, y - 11, "rule", dash="2 3" if i in (2, 3) else None)
            if lost:
                fig.line(0, y - 10, 11, y + 1, "ink", 1.6)
                fig.line(0, y + 1, 11, y - 10, "ink", 1.6)
            else:
                fig.rect(0, y - 10, 11, 11, fill="ink")
            fig.text(24, y, step, 14, "medium" if lost else "mono", "ink")
            y += 30
        y += 8
        for label, result, fill in ends:
            fig.line(0, y - 20, w, y - 20, "line")
            fig.text(0, y, label, 13, fill="mute")
            fig.text(w, y, result, 13, "medium", fill, "end")
            y += 36
        fig.line(0, y - 20, w, y - 20, "line")
        fig.text(0, y, "It never sends the request again.", 13, fill="text")
        return fig
    xs, y = (0, 158, 270, 384, 480), 44
    for i, (x, step) in enumerate(zip(xs, steps)):
        lost = step == "reply lost"
        if i:
            fig.line(xs[i - 1] + 18, y - 5, x - 6, y - 5, "rule", dash="2 4" if i in (2, 3) else None)
        if lost:
            fig.line(x, y - 11, x + 12, y + 1, "ink", 1.8)
            fig.line(x, y + 1, x + 12, y - 11, "ink", 1.8)
        else:
            fig.rect(x, y - 11, 12, 12, fill="ink")
        fig.text(x, y + 24, step, 14, "medium" if lost else "mono", "ink")
    trunk, y = xs[-1] + 6, 115
    fig.line(trunk, 80, trunk, y + 36, "rule")
    for label, result, fill in ends:
        fig.line(trunk, y - 5, trunk + 22, y - 5, "rule")
        fig.text(trunk + 32, y, label, 14, fill="mute")
        fig.text(w, y, result, 14, "medium", fill, "end")
        y += 41
    for i, line in enumerate(("A timeout does not say whether the", "write happened. So the worker looks,", "and never sends it again.")):
        fig.text(0, 115 + i * 27, line, 20, "sans", "text")
    return fig


def plural(n, one, many=None):
    return f"{n:,} {one if n == 1 else many or one + 's'}"


def long_date(day):
    return f"{day.day} {day:%b %Y}"


def releases(theme, narrow, stats):
    """One mark per merged pull request. Days before the repository existed are left out, not drawn as zero."""
    ts, end = stats["tokenscope"], date.fromisoformat(stats["as_of"])
    days = 28 if narrow else 42
    window = [end - timedelta(days=days - 1 - i) for i in range(days)]
    born = date.fromisoformat(ts["created"])
    counts = {date.fromisoformat(d): v for d, v in ts["merged_by_day"].items()}
    tags = [date.fromisoformat(r["date"]) for r in ts["releases"]]
    people = f"from {plural(ts['other_authors'], 'other person', 'other people')}"
    latest = f"latest {ts['releases'][0]['tag']}" if tags else "none yet"
    peak = max(sum(counts.get(d, (0, 0))) for d in window)
    unit = max(1, ceil(peak / 24))  # merges per mark: 1 until a day passes 24
    mark, head = 6, 128 if narrow else 24
    base = head + 24 * mark
    fig = Figure(NARROW if narrow else WIDE, base + (112 if narrow else 98), theme, "TokenScope: merged pull requests and releases",
                 f"{plural(ts['merged_total'], 'merged pull request')}, {ts['merged_by_others']:,} {people}. "
                 f"{plural(len(tags), 'release')}, {latest}. The chart shows merged pull requests per day "
                 f"up to {long_date(end)}. Dependency bots are not counted.")
    w = fig.w
    fig.line(0, 0.5, w, 0.5, "ink")
    facts = ((ts["merged_total"], "pull requests merged", "ink"), (ts["merged_by_others"], people, "accent"),
             (len(tags), f"releases, {latest}" if narrow else "releases", "ink"))
    for i, (value, label, fill) in enumerate(facts):
        if narrow:
            fig.text(0, 34 + i * 28, f"{value:,}", 21, "medium", fill)
            fig.text(58, 33 + i * 28, label, 13, fill="text")
        else:
            fig.text(0, 42 + i * 58, f"{value:,}", 28, "medium", fill)
            fig.text(0, 61 + i * 58, label, 13, fill="text")
    if not narrow:
        fig.text(0, 194, latest, 13, fill="mute")

    x0 = 0 if narrow else 212
    pitch = (w - x0 + 3) / days
    bar = pitch - 3
    for i, day in enumerate(window):
        if day < born:
            continue
        x = x0 + i * pitch
        mine, others = (ceil(n / unit) for n in counts.get(day, (0, 0)))
        fig.line(x, base + 0.5, x + bar, base + 0.5, "rule")
        for k in range(mine + others):
            fig.rect(x, base - 2 - (k + 1) * mark + 1.5, bar, mark - 1.5, fill="ink" if k < mine else "accent")
        for k in range(tags.count(day)):
            fig.rect(x, base + 6 + k * 5, bar, 2.5, fill="rule")
        if day.weekday() == 0 and x < w - 44 and (not narrow or (end - day).days // 7 % 2):
            fig.text(x, base + 48, f"{day.day} {day:%b}", 12, fill="mute")
    blank = (born - window[0]).days * pitch
    if blank > 150:
        fig.text(x0, base + 1, "no repository yet", 13, fill="mute")
    key = "one mark per merge" if unit == 1 else f"one mark per {unit} merges"
    period = f"{days} days to {long_date(end)}, public GitHub data"
    if narrow:
        fig.text(0, base + 74, f"{key}, green from others", 12, fill="mute")
        fig.text(0, base + 91, "releases below the line", 12, fill="mute")
        fig.text(0, base + 108, period, 12, fill="mute")
    else:
        fig.text(x0, base + 74, f"{key}, green from other people, releases below the line", 13, fill="mute")
        fig.text(x0, base + 93, period, 13, fill="mute")
    return fig


def all_figures(stats):
    """{file name: svg}"""
    out = {}
    for name, make in (("masthead", masthead), ("verdict", verdict), ("recovery", recovery),
                       ("releases", lambda t, n: releases(t, n, stats))):
        for theme in ("light", "dark"):
            for narrow in (False, True):
                out[f"{name}-{'narrow' if narrow else 'wide'}-{theme}.svg"] = make(theme, narrow).svg()
    return out
