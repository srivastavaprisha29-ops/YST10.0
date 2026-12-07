# Local image production

Use an operator-reviewed ComfyUI API workflow that outputs exactly one saved image. Configure YST_VISUAL_CONFIG to a local JSON file containing approved=true, mode="image", workflow (the API graph), prompt_node, prompt_field (defaults to text), and max_seconds (1–3600 total scene seconds per production). The local service must listen on 127.0.0.1:8188. No model downloads are automatic. Review model and output rights before approving.

Each non-chart scene receives the aesthetic and scene prompt, downloads a bounded verified image, animates it into a clip, and records source and clip hashes. The initial motion is zoom. This is not native AI video generation. Validate actual output, model compatibility, runtime, memory and visual quality before release.
