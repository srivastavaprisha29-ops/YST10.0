# Live acceptance — release gate

Run locally on the target Mac, with the server bound to 127.0.0.1 only.

1. Update the checkout after PR 42 merges. Activate the existing virtual environment and install requirements-api.txt and requirements-visual.txt.
2. Run local_preflight.py; verify FFmpeg, ffprobe, eSpeak and Ollama with qwen2.5:7b. Set YST_USER_AGENT to a descriptive agent. Start uvicorn app_backend:create_app --factory --host 127.0.0.1 --port 8000.
3. Create a 60-second factual project about India's population in 2000–2020. Run research and review source excerpts, numerical audit, corrections and actual claims. Record failures and provider diagnostics. No fabricated sources accepted.
4. Create a separate 30-second fictional project. Select fiction mode, generate and review the script. Confirm it does not depend on research. Review duration estimate and fictional labeling.
5. Produce both videos, play from beginning to end, verify narration, visual relevance, captions, duration, download and reopening the project.
6. Generate a thumbnail and a vertical Short. Inspect exported media and caption alignment.
7. Rebuild with eligible assets, then force a single visual regeneration. Record reuse counts and stage timings.
8. Activate approved local neural voice and image workflows separately; repeat the tests with real generated media. Review licenses, provenance, factual accuracy and visual quality.
9. Benchmark representative cold and warm jobs, including research and review time. Six hours/day requires at least 15 finished minutes/hour across 24 hours; do not extrapolate a fixture benchmark to sustained production.

Record commit, machine, model versions, settings, job IDs, errors, stage timings and human review results. Automated fixtures are not live AI acceptance. No stable production release until blocking failures are resolved. Live channel analytics requires separate authorized access; editorial suggestions are not measured analytics.
