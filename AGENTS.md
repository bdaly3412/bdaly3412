# bdaly3412/bdaly3412

The repository GitHub shows as Benjamin Baker's profile. What leaves it is `README.md` and the figures it links.

## Where things live

| Path | What it holds |
|---|---|
| `README.md` | The profile. Written by hand, except the text between the `upstream` markers and the release figure's alt text |
| `data/stats.json` | Snapshot of public GitHub data. Generated |
| `assets/` | 28 SVGs: seven figures, wide and narrow, light and dark. Generated |
| `scripts/stats.py` | GitHub to snapshot |
| `scripts/figures.py` | Snapshot to figures. `draw.py` holds colours, type and SVG primitives |
| `scripts/glyphs.json` | Letter outlines, so figures need no fonts. `extract_glyphs.py` rebuilds it ([licence](scripts/GLYPHS-LICENCE.txt)) |

## Change something

| To change | Do this, then run the check |
|---|---|
| Wording or links | Edit `README.md` |
| A figure | Edit `scripts/figures.py`, run `python3 scripts/build.py`, look at all four versions |
| The numbers | Run `python3 scripts/build.py fetch`. It works without a token and makes about ten API calls |

**Check:** `python3 -m unittest discover -s tests && python3 scripts/build.py --check`. Python 3.11 or newer, no packages.

## Automation

`refresh.yml` runs on Mondays and Thursdays at 06:17 UTC, or from the Actions tab. It uses the workflow's own token, which can write to this repository only. There are no secrets to configure. If `main` is ever protected, allow GitHub Actions to push or the refresh will fail. A failed or partial read stops before anything is written, so the page keeps the last good figures and their date. The date moves on every run, so each run commits, which also stops GitHub pausing the schedule after 60 quiet days.

## Rules

- A number needs a public source and its scope in the same place. Unknown is not zero.
- Show, do not explain. A figure reads by its shapes first; words are short labels. Keep prose out of `README.md`.
- Leave out stars, download counts, streaks and language charts. PyPI downloads of `tokenscope-ai` jump on release days, which looks like mirrors and scanners.
- Green marks one kind of thing per figure, the one to look at.
- `verdict` shows fixed output from TokenScope's synthetic demo. How to reproduce it is beside the numbers in `figures.py`.

## How the images are chosen

When a visitor has forced a GitHub theme, GitHub replaces the whole `media` value of every source that mentions `prefers-color-scheme`, which drops any width condition. The order wide-dark, narrow-dark, wide-light, narrow-light still gives the right theme everywhere, and the right width everywhere except a phone with dark forced, which gets the wide figure. The widths follow the profile column, which narrows again from 769 to 919 px because of the sidebar.
