# Frozen integrated release requirements
Scope: local single-user topic-to-video studio on macOS/Linux. Public hosting and 360 finished minutes/day are not certified.

Engineering baseline: a8e07a5d3458f7cc82b73b0eafbd26b9725bbef5.
Main CI evidence: [Python tests](https://github.com/srivastavaprisha29-ops/YST10.0/actions/runs/47533126328), [local video smoke](https://github.com/srivastavaprisha29-ops/YST10.0/actions/runs/47533126317), both successful.
PR29 merged; PR10 closed as superseded; no open PRs at audit.

| Frozen requirement | Implementation and integration | Acceptance evidence / remaining gate |
|---|---|---|
| Topic/project input | Integrated | Browser fixture passed |
| Live research/statistics | Integrated | Live provider/model and semantic validation required |
| Grounded script and correction review | Integrated | Fixture workflow passed; live claim accuracy and coverage required |
| Reviewed script to normalized narration | Integrated | Real eSpeak/FFmpeg smoke passed; neural voice optional activation and quality review |
| Automatic meaningful visuals | Charts and opt-in ComfyUI route integrated | Procedural and fixture chart render passed; real generated footage, relevance and rights review required |
| Synchronized video and subtitles | Integrated | Real local media smoke passed |
| Preview and export | Integrated | Browser fixture export passed |
| Persistent status and recovery | Integrated for POSIX single-worker runtime | CI tests passed; no checkpoint-level resume or Windows certification |
| Full browser acceptance | Integrated | Controlled fixture workflow passed; real AI workflow outstanding |
| Live AI and human quality acceptance | Not accepted | Requires actual runtime, representative videos, factual and rights review, quality and throughput measurements |

## Activation boundary
Planned automated MVP integration is complete at the cited engineering baseline. This is not a verified product release. Do not publish a stable release until live acceptance succeeds. Fix defects discovered during activation rather than adding speculative scope.
Follow docs/local-acceptance.md; run python local_preflight.py. Obtain hardware specifications before selecting video or neural voice models. No paid API required for baseline. The local unauthenticated API must not be exposed publicly.
No numerical completion percentage or six-hour throughput claim is supported by current evidence.


## Expanded product scope (December 2026)
The original MVP completion designation does not certify the expanded studio. Main baseline 7617be640153c4511517f5b45bf9e038f60df35b includes PR41. PR40 and PR41 branch CI passed before merge. PR42 remains a release candidate; see its current checks rather than assuming success.

| Requirement | Implementation | Remaining acceptance |
|---|---|---|
| Dark studio and creative direction | Integrated | Human usability and live model review |
| Factual research recovery | PR42 candidate | CI and live evidence recovery |
| Explicit fictional writing | PR42 candidate | CI and real model output |
| Storyboard and aesthetic controls | Integrated | Representative multi-scene visual quality |
| Neural voice and AI visuals | Configurable local adapters | Real model activation, rights and quality |
| Shorts and thumbnails | Integrated | Expanded browser checks and human review |
| Editorial intelligence | Integrated | Live model quality; not measured channel analytics |
| Authorized channel analytics | Outstanding | User authorization and actual API integration |
| Selective visual and standard audio reuse | Integrated | Fixture browser checks passed; live model and cache invalidation review |
| Production timing | Integrated | Representative hardware measurements |
| 360 finished minutes/day | Unverified target | Sustained end-to-end benchmark |
| Stable release | Not certified | All blocking acceptance gates |

Use docs/live-acceptance.md for the expanded scope. Do not expose the local API publicly. Do not claim production readiness from mocked AI tests.

## Consolidation checkpoint
Main baseline 7c153a22b2877626be4f9c03094f7699a1091f2f includes PR42, PR44–48. PR43 closed as superseded. No open PRs at audit. PR48 candidate unit and media CI passed (48889600446, 48889600469); post-merge CI pending at checkpoint.

The expanded studio has integrated factual recovery, fictional generation, optional channel analytics and local OAuth, media readiness and read-only production benchmarking. This supersedes the stale candidate statuses above. Remaining gates: real local model activation; factual accuracy, visual and audio quality, rights review; actual browser workflows; optional live channel consent; cache correctness and sustained end-to-end performance. No stable release certified. Follow docs/media-activation.md and docs/live-acceptance.md. Run python production_acceptance.py after completed renders; its metrics exclude research and review and do not certify daily capacity. Fix defects discovered in acceptance before release.
