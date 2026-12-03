# Production manifest (v1.0)

The versioned manifest is the canonical input for the YST10.0 **local demo**.
Use `python yst.py validate examples/production-manifest.json` to validate
without external tools, and `python yst.py render examples/production-manifest.json
--output output/demo.mp4` to produce MP4 plus a sibling SRT (requires
`ffmpeg` and `espeak-ng`).

## Shape

- `schema_version`: exactly `"1.0"`
- `project`: `id` (nonempty, up to 100 characters) and `title` (up to 200)
- `scenes`: ordered array of 1–100 scenes
- Each scene: unique `id` (up to 100), nonempty `title` (up to 120),
  nonempty `narration` (up to 2000), optional `visual_prompt` (up to
  2000), optional positive integer `source_ids`, and optional positive
  `duration_seconds` (up to 3600)
- Legacy files containing just the scene array are accepted for local demos
  and normalized to v1 in memory.

## Limitations

The renderer currently derives timing from offline synthesized narration; it
does **not** honor `duration_seconds` or `visual_prompt` yet. Source IDs
are syntactically validated, not cross-referenced to a research bibliography,
and no claims are fact-checked automatically. Invalid versions and duplicate
scene IDs are rejected. The validator is not a security sandbox.
