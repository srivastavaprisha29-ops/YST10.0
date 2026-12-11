# Local AI media activation

Keep the application bound to 127.0.0.1:8000. No Google account is needed to generate video.

## Voice
Install a compatible Piper executable in the local environment and obtain a licensed ONNX voice and matching JSON configuration from its publisher. Review the voice license before use. Compute SHA-256 for both files using shasum -a 256 on macOS. Create a local JSON file outside the repository with approved=true, model and config absolute paths, model_sha256 and config_sha256, and executable (absolute path or piper). Set YST_VOICE_CONFIG to that file. Never commit assets or credentials.

## Visuals
Run a trusted local ComfyUI instance on 127.0.0.1:8188. On a 16 GB Apple Silicon machine begin with a small image model and still-image animation rather than video diffusion. Review model license and export a working API-format graph with one image output. Create a local JSON configuration with approved=true, workflow (the API graph object), prompt_node (node ID), prompt_field (usually text), mode=image, max_seconds (integer 1–3600). Set YST_VISUAL_CONFIG to that file. Test the graph in ComfyUI first.

## Acceptance
Restart the studio with the environment variables set. Run python local_preflight.py and click Check runtime. Configuration checks do not establish inference success. Create a short fictional project, apply the generated script, choose neural narration and render. Inspect playback, voice, image provenance, captions and measured duration. Repeat for factual content with source review. Record wall time, finished duration, model versions and job IDs. Calculate finished minutes per hour as 60 * finished seconds / elapsed seconds. Do not extrapolate a short run to sustained daily capacity without a longer thermal and reliability test.
