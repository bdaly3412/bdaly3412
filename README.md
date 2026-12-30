<p><a href="https://benjaminbaker.dev"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/masthead-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/masthead-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/masthead-wide-light.svg">
<img src="assets/masthead-narrow-light.svg" width="100%" alt="Benjamin Baker. The name is selected text on a page of engineering rules, which begins: a cheaper run that fails the task is not an improvement. Unknown is not zero.">
</picture></a></p>

I build developer tools and infrastructure that measure how AI agents use context, recover from failures and complete tasks. The number I work to is **cost per successful task**, with the failed attempts counted.

[benjaminbaker.dev](https://benjaminbaker.dev) · [LinkedIn](https://www.linkedin.com/in/benjamin-daly-2290922a3/) · [PyPI](https://pypi.org/project/tokenscope-ai/) · [Discussions](https://github.com/bdaly3412/tokenscope/discussions)

## TokenScope

**Performance profiling for AI agents.** TokenScope shows where Claude Code, Codex and Hermes Agent spend their context, ranks what to change, then helps you check the change against tasks that passed.

<p><a href="https://github.com/bdaly3412/tokenscope"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/verdict-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/verdict-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/verdict-wide-light.svg">
<img src="assets/verdict-narrow-light.svg" width="100%" alt="TokenScope compares one change on its synthetic demo. Before: 7 of 10 tasks passed, at 1,202,222 weighted units per successful task. After: 8 of 10 passed, at 976,153, which looks 19% cheaper. The 90% interval for the difference runs from 1.07 million units cheaper to 0.36 million dearer, so it includes no change. Cost per successful task: unclear. Verdict: no detectable change.">
</picture></a></p>

A 19% saving over ten tasks can still be noise, so the report says so. This one comes from `main`. Release 0.10.0 does not yet count task outcomes in it. Weighted units are a proxy for relative use, not a price.

```bash
uv tool install tokenscope-ai
tokenscope init
tokenscope optimise --source all
```

It runs locally, sends no telemetry and needs only the Python standard library. What I have measured so far:

- It [captured 2,214 of 2,214](https://github.com/bdaly3412/tokenscope/blob/main/docs/pilot-report.md) successful main calls in closed sessions, over three days of my own Hermes use. That was checked against Hermes' records, not provider billing.
- It [changed median run latency by +0.28%](https://github.com/bdaly3412/tokenscope/blob/main/docs/evidence.md) (95% interval −0.30% to +1.57%), in 240 paired trials on a local synthetic fixture and an idle host. That is not live provider latency.
- Costing by session and profile [matched 12 of 12 runs](https://github.com/bdaly3412/tokenscope/blob/main/docs/experiment-design.md). Costing by time window matched 5. This was one pilot of four tasks, and the better method is on `main`, not yet released.

[Repository](https://github.com/bdaly3412/tokenscope) · [Case study](https://benjaminbaker.dev/work/tokenscope) · [What is not established yet](https://github.com/bdaly3412/tokenscope#evidence)

<p><a href="https://github.com/bdaly3412/tokenscope/releases"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/releases-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/releases-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/releases-wide-light.svg">
<img src="assets/releases-narrow-light.svg" width="100%" alt="133 merged pull requests, 19 from 8 other people. 11 releases, latest v0.10.0. The chart shows merged pull requests per day up to 30 Dec 2026. Dependency bots are not counted.">
</picture></a></p>

## Agentic AI Control Plane

<p><a href="https://github.com/bdaly3412/agentic-ai-control-plane"><picture>
<source media="(prefers-color-scheme: dark) and (min-width: 920px), (prefers-color-scheme: dark) and (min-width: 600px) and (max-width: 768px)" srcset="assets/recovery-wide-dark.svg">
<source media="(prefers-color-scheme: dark)" srcset="assets/recovery-narrow-dark.svg">
<source media="(min-width: 920px), (min-width: 600px) and (max-width: 768px)" srcset="assets/recovery-wide-light.svg">
<img src="assets/recovery-narrow-light.svg" width="100%" alt="Save the intent, send once, lose the reply, restart, then ask: did the write land? If proof is found, save the result and carry on. If there is no proof, stop and report the outcome as unknown. The request is never sent again.">
</picture></a></p>

A local task runner on PostgreSQL for agents whose actions have side effects. All six scenarios passed in a [local pilot against SeaweedFS](https://github.com/bdaly3412/agentic-ai-control-plane/blob/main/docs/sandbox-pilot.md). Making the worker resend on recovery broke five of them, so the tests can see the bug they exist for. The pilot covers one worker and one write operation. It is not an exactly-once guarantee.

[Repository](https://github.com/bdaly3412/agentic-ai-control-plane) · [Case study](https://benjaminbaker.dev/work/agentic-ai-control-plane)

**Also:** [Bayframe](https://benjaminbaker.dev/work/bayframe), a garage booking platform where PostgreSQL refuses the double booking. In a local test, 100 concurrent attempts on one slot gave one booking. It is not in production and the source is private.

## Open questions

Experiments I have designed but not yet run at a size that could settle them.

- [Does batching tool calls](https://github.com/bdaly3412/tokenscope/issues/144) lower cost without lowering quality? A [36-attempt pilot](https://github.com/bdaly3412/tokenscope/blob/main/docs/round-trips.md#a-pilot-with-a-real-model) found no detectable saving and was too small to rule one out.
- [Does compressing context](https://github.com/bdaly3412/tokenscope/issues/145) still pay once you count the compression and the cache it rebuilds?
- [Do focused agents](https://github.com/bdaly3412/tokenscope/issues/146), with fewer tools and instructions, match broad ones for less?

If you have run something like these, [tell me what you found](https://github.com/bdaly3412/tokenscope/discussions).

## Upstream

<!-- upstream:start -->
- [NousResearch/hermes-agent#169618](https://github.com/NousResearch/hermes-agent/pull/169618) feat\(plugin-catalog\)\: add TokenScope (merged pull request)
- [NousResearch/hermes-agent#173067](https://github.com/NousResearch/hermes-agent/pull/173067) fix\(compression\)\: report native manual compaction as a compression aux call (open pull request)
- [elara-labs/code-context-engine#172](https://github.com/elara-labs/code-context-engine/issues/172) Hook lock from \#160 records the exiting hook shell's PID \(\$\$\), so the global cap never holds (open issue)
- [NousResearch/hermes-agent#175103](https://github.com/NousResearch/hermes-agent/issues/175103) docker backend mounts an inherited TERMINAL\_CWD instead of the launch directory, so a nested hermes chat works on the wrong project (open issue)
<!-- upstream:end -->

[All of my pull requests elsewhere](https://github.com/search?q=author%3Abdaly3412+-user%3Abdaly3412&type=pullrequests)

<sub>The figures are drawn by [scripts in this repository](AGENTS.md). Merges, releases and upstream work refresh twice a week.</sub>
