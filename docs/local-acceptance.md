# Local acceptance and benchmark

Run `python benchmarks/local_render.py` with FFmpeg, ffprobe, espeak-ng and fonts installed. The command renders the canonical two-scene manifest, decodes both media streams, validates codecs, resolution, caption count and timing, and records measured wall time, output size, tool versions and render-time multiplier in output/benchmark.json.

The baseline is 720p narrated slides, not 1080p cinematic production. Caption tolerance is 0.5 seconds at the final boundary and 0.1 seconds between scenes. These are engineering defaults, not measured perceptual synchronization thresholds. The benchmark is one small workload and cannot establish six-hour daily capacity. No paid API is required.

Python visual dependencies are pinned; OS packages and runner image remain variable. Full dependency reproducibility and independent visual-quality evaluation remain open.
