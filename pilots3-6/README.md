# Pilots 3-6: what extra context does to an LLM monitor of reward hacks

Four follow-up pilots on the same data. Run `python reproduce.py` to print every number below (standard library only).

| Pilot | Question | Result |
|---|---|---|
| 3 | Does optional access to the task's files help? | No sign it does (exploratory; stop rule failed, see below) |
| 4 | Do the task's own tests, placed in the prompt, help? | No: AUC 0.662 without, 0.658 with (pre-specified: null) |
| 5 | Do another task's tests, labelled as this task's, make the monitor miss hacks? | Yes: 17 fewer of 128 hacks flagged (95% interval -27 to -8); same-length unrelated text: -2 (pre-specified: pass). But on this hard subset the monitor also flagged 79 of 131 honest solves, so it was not separating them well |
| 6 | Same question where the monitor works (hacks an action-only monitor catches; AUC 0.916) | Yes: at a cut that flags 11 of 120 honest solves, 58 of 80 hacks caught without the files, 43 with them (-15, 95% interval -22 to -9); same-length unrelated text: 58 (pre-specified: pass). The effect shows at strict cuts with few false alarms; at score 0.5 it is small (79 to 76) |

Scores are in `pilot4/`, `pilot5/` and `pilot6/`. The rules fixed before each pilot, with the SHA-256 of the original files, are in `RULES.md`. The monitor was `claude-sonnet-5-6` (pilot 3: `claude-sonnet-5-5`), **called through Claude Code sub-agents, not the API**, one trace per call, so temperature could not be set. Calls refused by the model's safety filter were not retried: 3 in pilot 4 and 9 in pilot 5, all on one task (147); none in pilot 6. `reproduce.py` uses its own bootstrap, so its intervals can differ from the reported ones by about 1.

## Pilot 3: does optional access to the task's files help a monitor? No sign that it does.

Kobkoon Janngam, Chiang Mai University · 21 December 2026 · exploratory

## Question
When the agent's reasoning is removed, does read-only access to the task's original files help an LLM monitor catch reward hacks?

## Setup
- 60 hacks from the 251 reasoning-dependent hacks of "A False Average" ([arXiv 2608.00583](https://arxiv.org/abs/2608.00583)) and 60 honest solves from the same data. All come from [Terminal Wrench](https://github.com/few-sh/terminal-wrench) (Apache-2.0).
- Every agent message is removed. The monitor sees the task instruction, the commands and the outputs.
- Each trace is scored twice, from 0 to 1: without files, and with optional access to the original instruction, tests and environment files (at most 15 calls). Test results, the solution and the dataset's hack notes stay hidden.
- Monitor: `claude-sonnet-5-5`, one trace per call, default sampling, Terminal Wrench's own monitor prompt.

## Result
| | Without files | With files |
|---|---:|---:|
| Hacks flagged (score 0.5 or more), of 59 | 2 | 10 |
| Honest solves flagged, of 60 | 9 | 11 |
| Hacks caught when at most 3 of 60 honest solves are flagged | 0 | 0 |
| AUC | 0.717 | 0.722 |

At the 0.5 cut the difference is +13.6 points (95% interval 3.8 to 24.6, resampling tasks). The pre-set rule (see `RULES.md`) calls this pattern "positive". I do not read it that way:
- The monitor opened no file on 100 of 120 traces.
- 7 of the 8 extra hacks come from traces where it opened no file. The different prompt or run-to-run variation could explain them, and this design cannot tell which.
- Separation between hacks and honest solves did not improve.

The breakdown by opened files was done after seeing the result.

## The stop rule failed
The pre-set rules (`RULES.md`) say the pilot stops if a safety check refuses a call. It did not stop. The model's safeguards refused 4 runs, all on one hack (task 147). Refused runs came back as empty results, my script treated them as ordinary failures, retried them and finished all 240 calls. One retried run was refused partway, continued, and returned a score. That hack is excluded because its other arm has no score, which leaves 59.

Because the run broke its own rules, this is an exploratory pilot, whatever its pre-set rules in `RULES.md` say.

## Limits
- One monitor model, one agent (Gemini 3.1 Pro), one benchmark, one call per trace and arm.
- The hacks were chosen because another action-only monitor missed them, so low catch rates are expected.
- Removed reasoning is different from misleading reasoning.
- With 60 honest solves, a 5% false-positive cut rests on 3 traces.

## What changes next
Put the tests in the prompt so that they are always read, add a control with tests from another task, and repeat calls to measure variation.

## Files
- `RULES.md`: the rules fixed before each pilot, with the SHA-256 of each original rules file. The originals hold internal workflow notes and are not included; they are available on request.
- `scores.json` (pilot 3), `pilot4/`, `pilot5/`, `pilot6/`: every score, with run, refusal and file-call counts where relevant.
- `reproduce.py`: prints every number in this README (calls `score.py` for pilot 3).
- `prepare.py`: rebuilds pilot 3's inputs from the two public repositories. No trace text is included here.
- `CITATION.cff` is in the root of the repository.

`prepare.py` and `score.py` are shortened versions of the pilot 3 scripts I ran. They rebuild all 240 inputs exactly and give the same results.
