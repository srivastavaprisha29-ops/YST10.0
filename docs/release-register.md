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
