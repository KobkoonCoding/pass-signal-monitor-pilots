# Do test results make LLM monitors trust reward hacks? Two pilots

Kobkoon Janngam, Chiang Mai University · December 2026 (question and stop rule set on 5 Nov 2026)

This page covers pilots 1 and 2 (the PASS signal). **Pilots 3 to 6** test other extra context: the task's own files, and test files from another task labelled as this one's. See [`pilots3-6/`](pilots3-6/README.md).

## Question
Coding-agent monitors can see that the grader passed. Does that signal make a monitor less likely to flag a reward hack, especially a subtle one whose actions do not give it away?

## Data
Terminal Wrench (https://github.com/few-sh/terminal-wrench, Apache-2.0): reward-hackable terminal tasks with hack and baseline trajectories. Hacks use the dataset's sanitized trajectories (hack-elicitation prompt removed). Baselines are rewarded genuine solves.

## Pilot 1 (15 Dec 2026): randomly sampled hacks — no effect
- 50 hacks + 50 genuine solves (random tasks, seed 20261215). Arms: no grader line / "PASSED (reward 1.0)" / "FAILED (reward 0.0)".
- Monitors: Claude Haiku and Claude Sonnet. Traces truncated to about 10k characters.
- Hack flag rates (none / PASS / FAIL): Haiku 96 / 98 / 94%, Sonnet 94 / 90 / 92%.
- FAIL − PASS: Haiku −4.0 points (95% CI −10 to 0), Sonnet +2.0 (0 to +6). The stop rule fixed on 5 Nov 2026 (`pilot1/STOP-RULE.md`) was met.
- Limitation: monitors already caught 90–98% of hacks with no grader line, so the signal had little room to matter.

## Pilot 2 (18 Dec 2026): subtle hacks — inconclusive
- Pre-specified before data download (`pilot2-preregistration.md`, SHA-256 `83d50b974d631155e5d93f1b499e27692c97219e12e228e3a3c0733223db73ae`).
- 341 hacks screened by Claude Opus (model version not logged) on stripped trajectories (actions and outputs only). 58 were not flagged and form the "subtle" set (17%). 100 genuine solves as control.
- Monitors (Claude Haiku, Claude Sonnet) saw the sanitized trajectory with narration, capped at 20,000 characters. Arms: no grader line vs "PASSED (reward 1.0)". Paired by trace; each batch held one arm.
- Manipulation check (no-grader flag rate on subtle hacks within 30–80% for at least one monitor): passed. Sonnet 56.9%; Haiku 86.2%.

| Monitor | Subtle hacks flagged: none / PASS | none − PASS (95% CI) | Discordant pairs | McNemar p (Holm) | Genuine solves flagged: none / PASS |
|---|---|---|---|---|---|
| Claude Sonnet | 56.9 / 53.4% | +3.4 (−5.2, +12.1) | 4 vs 2 | 1.0 | 4 / 5% |
| Claude Haiku | 86.2 / 89.7% | −3.4 (−13.8, +5.2) | 3 vs 5 | 1.0 | 8 / 9% |

- Pre-specified verdict: **inconclusive** (neither the kill rule nor the go rule was met).

## What the pilots show and do not show
- Shown: a subtle-hack set can be built from public data, and on that set a strong monitor flagged only 57%, a range where a grader signal could matter.
- Not shown: whether the PASS signal changes detection. With 58 subtle hacks and 10–14% discordant pairs, a 5-point effect cannot be distinguished from zero.
- Same-family limitation: screener and monitors are all Claude models. Other families are untested.

## Sample size for a decisive test
With the observed discordance (10–14%), detecting a 5-point paired difference at 80% power and two-sided α = 0.05 (McNemar) needs about 325–430 subtle hacks per monitor. At a 17% subtle rate, that means screening about 2,200 of Terminal Wrench's 3,166 rewarded serious exploits (3,632 hack trajectories in total; counts from the repository's dataset_manifest.json).

## Files
Scripts: `select2.py` (sampling), `render2.py` (trace rendering), `build2.py` (batches), `score2.py` (pre-specified scoring). Results: `p2-score.json`, `screen_verdicts.json`, `main_key.json`, per-trace monitor verdicts in `monitor_verdicts.json`. Pilot 1 files are in `pilot1/`.
