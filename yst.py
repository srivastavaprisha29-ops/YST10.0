"""Unified local CLI: validate and render using the versioned manifest."""
import argparse
import json
import logging
import subprocess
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
    verify = commands.add_parser("verify-assets", help="Verify referenced local assets")
    verify.add_argument("manifest", type=Path)
    verify.add_argument("--root", type=Path, required=True)
    verify.add_argument("--mapping", type=Path, required=True)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(name)s %(message)s')
    log = logging.getLogger('yst')
    try:
        log.info('command=%s stage=validate', args.command)
        manifest = load_manifest(args.manifest)
        if args.command == "validate":
            print(json.dumps({"valid": True, "scene_count": len(manifest["scenes"]), "schema_version": manifest["schema_version"]}))
        elif args.command == "verify-assets":
            from asset_integrity import verify_assets
            mapping = json.loads(args.mapping.read_text(encoding="utf-8"))
            print(json.dumps(verify_assets(manifest, args.root, mapping)))
        else:
            from engine import render as render_video
            print(render_video(manifest["scenes"], args.output))
    except subprocess.CalledProcessError as exc:
        log.error('stage=render returncode=%s', exc.returncode)
        parser.exit(2, 'YST error: external rendering command failed\n')
    except (ValueError, OSError) as exc:
        parser.exit(2, f"YST error: {exc}\n")


if __name__ == "__main__":
    main()
