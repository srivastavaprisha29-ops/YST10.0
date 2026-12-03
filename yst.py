"""Unified local CLI: validate and render using the versioned manifest."""
import argparse
import json
from pathlib import Path

from production_manifest import load_manifest


def main(argv=None):
    parser = argparse.ArgumentParser(prog="yst", description="YST10.0 local production CLI")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="Validate a JSON production manifest")
    validate.add_argument("manifest", type=Path)
    render = commands.add_parser("render", help="Render a local narrated MP4")
    render.add_argument("manifest", type=Path)
    render.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        manifest = load_manifest(args.manifest)
        if args.command == "validate":
            print(json.dumps({"valid": True, "scene_count": len(manifest["scenes"]), "schema_version": manifest["schema_version"]}))
        else:
            from engine import render as render_video
            print(render_video(manifest["scenes"], args.output))
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        parser.exit(2, f"YST error: {exc}\n")


if __name__ == "__main__":
    main()
