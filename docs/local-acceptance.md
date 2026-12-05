# Local acceptance and benchmark

Run `python benchmarks/local_render.py` with FFmpeg, ffprobe, espeak-ng and fonts installed. The command renders the canonical two-scene manifest, decodes both media streams, validates codecs, resolution, caption count and timing, and records measured wall time, output size, tool versions and render-time multiplier in output/benchmark.json.

The baseline is 720p narrated slides, not 1080p cinematic production. Caption tolerance is 0.5 seconds at the final boundary and 0.1 seconds between scenes. These are engineering defaults, not measured perceptual synchronization thresholds. The benchmark is one small workload and cannot establish six-hour daily capacity. No paid API is required.

Python visual dependencies are pinned; OS packages and runner image remain variable. Full dependency reproducibility and independent visual-quality evaluation remain open.

## Full local studio acceptance (macOS/Linux)
Install Python 3.12, FFmpeg, eSpeak NG and Ollama. On macOS with Homebrew: `brew install python@3.12 ffmpeg espeak-ng`.
Clone the repository and run from its root:
```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements-api.txt -r requirements-visual.txt
ollama pull qwen2.5:7b
export YST_USER_AGENT='YST Studio (https://github.com/srivastavaprisha29-ops/YST10.0)'
uvicorn app_backend:create_app --factory --host 127.0.0.1 --port 8000
```
Open http://127.0.0.1:8000. Create a short project, run research, inspect source excerpts and numerical audit, review and save narration, generate video, preview and download MP4 and evidence. Record model, hardware, elapsed time, actual duration, factual errors and visual/audio quality. Do not expose the unauthenticated API publicly.

Optional AI footage: install ComfyUI separately with a licensed compatible video model and reviewed API-format graph. Set YST_VISUAL_CONFIG to a local JSON file containing approved:true, workflow (API graph), prompt_node (node ID), prompt_field (text input name), max_seconds (1–3600 per job). Start ComfyUI on localhost:8188. Graph must output exactly one video per request. No model or graph is bundled. Generated output requires human rights and relevance review. Unset YST_VISUAL_CONFIG for baseline mode. Provider failures fail the job explicitly.

Before starting live acceptance, run `python local_preflight.py` and inspect the JSON readiness report. It does not install models or certify publication quality.
