<p><a href="https://benjaminbaker.dev"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/masthead-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/masthead-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/masthead-wide-light.svg">
<img src="assets/masthead-narrow-light.svg" width="100%" alt="Benjamin Baker. I measure what AI agents cost per successful task.">
</picture></a></p>

[benjaminbaker.dev](https://benjaminbaker.dev) · [LinkedIn](https://www.linkedin.com/in/benjamin-daly-2290922a3/) · [PyPI](https://pypi.org/project/tokenscope-ai/) · [Discussions](https://github.com/bdaly3412/tokenscope/discussions)

## TokenScope

<p><a href="https://github.com/bdaly3412/tokenscope"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/flow-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/flow-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/flow-wide-light.svg">
<img src="assets/flow-narrow-light.svg" width="100%" alt="TokenScope reads Claude Code, Codex and Hermes Agent sessions on your own machine. First it shows where the context goes, then it ranks what to change, then it helps you check the change against tasks that passed. No telemetry.">
</picture></a></p>

```bash
uv tool install tokenscope-ai
tokenscope init
tokenscope optimise --source all
```

<p><a href="https://github.com/bdaly3412/tokenscope#evidence"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/verdict-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/verdict-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/verdict-wide-light.svg">
<img src="assets/verdict-narrow-light.svg" width="100%" alt="19% cheaper? Not proven. TokenScope compares one change on its synthetic demo. Before: 7 of 10 tasks passed, at 1,202,222 weighted units per successful task. After: 8 of 10 passed, at 976,153, which looks 19% cheaper. The 90% interval for the difference runs from 1.07 million units cheaper to 0.36 million dearer, so it includes no change and could be luck. Verdict: no detectable change.">
</picture></a></p>

<sub>This verdict report is on <code>main</code>, not yet in release 0.10.0.</sub>

<p><a href="https://github.com/bdaly3412/tokenscope#evidence"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/measured-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/measured-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/measured-wide-light.svg">
<img src="assets/measured-narrow-light.svg" width="100%" alt="TokenScope captured 2,214 of 2,214 successful main calls in closed sessions over three days of my own Hermes use, checked against Hermes records. Median run latency changed by +0.28% (95% interval -0.30% to +1.57%) in 240 paired trials on a local synthetic fixture and an idle host. Costing by session and profile matched 12 of 12 runs, against 5 of 12 by time window, in one pilot of four tasks; the better method is not yet released.">
</picture></a></p>

<sub>Sources: <a href="https://github.com/bdaly3412/tokenscope/blob/main/docs/pilot-report.md">capture</a> · <a href="https://github.com/bdaly3412/tokenscope/blob/main/docs/evidence.md">run time</a> · <a href="https://github.com/bdaly3412/tokenscope/blob/main/docs/experiment-design.md">costing</a></sub>

<p><a href="https://github.com/bdaly3412/tokenscope/releases"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/releases-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/releases-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/releases-wide-light.svg">
<img src="assets/releases-narrow-light.svg" width="100%" alt="161 merged pull requests, 19 from 8 other people. 11 releases, latest v0.10.0. One square per merged pull request, up to 31 Dec 2026. Dependency bots are not counted.">
</picture></a></p>

[Repository](https://github.com/bdaly3412/tokenscope) · [Case study](https://benjaminbaker.dev/work/tokenscope)

## Agentic AI Control Plane

<p><a href="https://github.com/bdaly3412/agentic-ai-control-plane"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/recovery-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/recovery-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/recovery-wide-light.svg">
<img src="assets/recovery-narrow-light.svg" width="100%" alt="The control plane saves its intent, then sends the request once. The reply is lost. It checks, without writing, whether the write landed. If it finds proof it carries on. If not, it stops and reports the outcome as unknown. It never sends the request again. In a local pilot all 6 scenarios passed. With resending on recovery added as a deliberate bug, only 1 of 6 passed. One worker and one write operation; not an exactly-once guarantee.">
</picture></a></p>

[Repository](https://github.com/bdaly3412/agentic-ai-control-plane) · [Case study](https://benjaminbaker.dev/work/agentic-ai-control-plane) · [Pilot](https://github.com/bdaly3412/agentic-ai-control-plane/blob/main/docs/sandbox-pilot.md)

## Bayframe

<p><a href="https://benjaminbaker.dev/work/bayframe"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/bookings-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/bookings-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/bookings-wide-light.svg">
<img src="assets/bookings-narrow-light.svg" width="100%" alt="Bayframe, a garage booking platform: in a local test, 100 concurrent attempts on one slot gave one booking. PostgreSQL refuses the double booking. It is not in production and the source is private.">
</picture></a></p>

## Open questions

[Batching tool calls](https://github.com/bdaly3412/tokenscope/issues/144) · [Compressing context](https://github.com/bdaly3412/tokenscope/issues/145) · [Focused agents](https://github.com/bdaly3412/tokenscope/issues/146)

<details>
<summary><b>Upstream work</b></summary>

<!-- upstream:start -->
- [NousResearch/hermes-agent#169618](https://github.com/NousResearch/hermes-agent/pull/169618) feat\(plugin-catalog\)\: add TokenScope (merged pull request)
- [NousResearch/hermes-agent#173067](https://github.com/NousResearch/hermes-agent/pull/173067) fix\(compression\)\: report native manual compaction as a compression aux call (open pull request)
- [elara-labs/code-context-engine#172](https://github.com/elara-labs/code-context-engine/issues/172) Hook lock from \#160 records the exiting hook shell's PID \(\$\$\), so the global cap never holds (open issue)
- [NousResearch/hermes-agent#175103](https://github.com/NousResearch/hermes-agent/issues/175103) docker backend mounts an inherited TERMINAL\_CWD instead of the launch directory, so a nested hermes chat works on the wrong project (open issue)
<!-- upstream:end -->

[All of my pull requests elsewhere](https://github.com/search?q=author%3Abdaly3412+-user%3Abdaly3412&type=pullrequests)

</details>

<sub>Figures are drawn by <a href="AGENTS.md">scripts in this repository</a>.</sub>
