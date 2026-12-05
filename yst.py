"""Unified local CLI: validate and render using the versioned manifest."""
import argparse
import json
import logging
import os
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
    research = commands.add_parser("research", help="Discover evidence across providers")
    research.add_argument("topic")
    research.add_argument("--limit", type=int, default=5)
    research.add_argument("--output", type=Path, required=True)
    grounded = commands.add_parser("draft", help="Generate evidence-grounded draft")
    grounded.add_argument("topic")
    grounded.add_argument("--evidence", type=Path, required=True)
    grounded.add_argument("--output", type=Path, required=True)
    grounded.add_argument("--scenes", type=int, default=6)
    grounded.add_argument("--model", default="qwen2.5:7b")
    produce = commands.add_parser("produce-draft", help="Plan and generate a duration-aware draft")
    produce.add_argument("topic")
    produce.add_argument("--evidence", type=Path, required=True)
    produce.add_argument("--output", type=Path, required=True)
    produce.add_argument("--mode", choices=["short","long"], default="long")
    produce.add_argument("--seconds", type=int, default=480)
    produce.add_argument("--wpm", type=int, default=150)
    produce.add_argument("--audience", default="general")
    produce.add_argument("--style", default="documentary")
    produce.add_argument("--model", default="qwen2.5:7b")
    produce.add_argument("--research-rounds", type=int, default=0)
    storyboard = commands.add_parser("storyboard", help="Export draft storyboard bundle")
    storyboard.add_argument("draft_file", type=Path)
    storyboard.add_argument("--project-id", required=True)
    storyboard.add_argument("--parent-revision")
    storyboard.add_argument("--output", type=Path, required=True)
    shots = commands.add_parser("render-shots", help="Render verified local shot assets")
    shots.add_argument("bundle", type=Path)
    shots.add_argument("--root", type=Path, required=True)
    shots.add_argument("--mapping", type=Path, required=True)
    shots.add_argument("--output", type=Path, required=True)
    stats = commands.add_parser("statistics", help="Retrieve World Bank statistical observations")
    stats.add_argument("country")
    stats.add_argument("indicator")
    stats.add_argument("--start", type=int, required=True)
    stats.add_argument("--end", type=int, required=True)
    stats.add_argument("--output", type=Path, required=True)
    agent = commands.add_parser("investigate", help="Run bounded AI research tools")
    agent.add_argument("topic")
    agent.add_argument("--model", default="qwen2.5:7b")
    agent.add_argument("--output", type=Path, required=True)
    procedural=commands.add_parser("procedural",help="Render procedural visual")
    procedural.add_argument("spec",type=Path)
    procedural.add_argument("--output",type=Path,required=True)
    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(name)s %(message)s')
    log = logging.getLogger('yst')
    try:
        log.info('command=%s stage=validate', args.command)
        if args.command == "research":
            from evidence import discover
            agent = os.environ.get("YST_USER_AGENT", "")
            if not agent.strip():
                raise ValueError("Set YST_USER_AGENT to a descriptive application name and contact URL")
            report = discover(args.topic, args.limit, agent)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(json.dumps({"sources": len(report["sources"]), "complete": report["complete"]}))
            return 0 if report["complete"] else 2
        if args.command == "draft":
            from grounded_planner import draft
            evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
            report = draft(args.topic, evidence["sources"], args.scenes, args.model)
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(json.dumps(report, indent=2), encoding="utf-8")
            print(json.dumps({"publication_ready": False, "needs_research": report["needs_research"]}))
            return 0
        if args.command == "produce-draft":
            from narrative import brief, produce
            from evidence import discover
            spec = brief(args.topic,args.mode,args.seconds,args.wpm,args.audience,args.style)
            evidence = json.loads(args.evidence.read_text(encoding="utf-8"))
            agent = os.environ.get("YST_USER_AGENT","")
            if args.research_rounds and not agent.strip():
                raise ValueError("Set YST_USER_AGENT for research refinement")
            report = produce(spec,evidence["sources"],model=args.model,max_rounds=args.research_rounds,research=lambda q: discover(q,5,agent))
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(report,indent=2),encoding="utf-8")
            return 0
        if args.command == "storyboard":
            from storyboard import export
            bundle = export(json.loads(args.draft_file.read_text(encoding="utf-8")),args.project_id,args.parent_revision)
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(bundle,indent=2),encoding="utf-8")
            return 0
        if args.command == "render-shots":
            from visual_pipeline import render_shots
            result = render_shots(json.loads(args.bundle.read_text()),args.root,json.loads(args.mapping.read_text()),args.output)
            (args.output/"clips.json").write_text(json.dumps(result,indent=2))
            return 0
        if args.command == "statistics":
            from statistics_evidence import world_bank
            result = world_bank(args.country,args.indicator,args.start,args.end)
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(result,indent=2),encoding="utf-8")
            return 0
        if args.command == "investigate":
            from ai_tools import run
            agent = os.environ.get("YST_USER_AGENT","")
            if not agent.strip(): raise ValueError("Set YST_USER_AGENT")
            report = run(args.topic,agent,model=args.model)
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(report,indent=2),encoding="utf-8")
            return 2 if report.get("status")=="budget_exhausted" else 0
        if args.command=="procedural":
            from procedural_visual import render as render_procedural
            args.output.parent.mkdir(parents=True,exist_ok=True)
            render_procedural(json.loads(args.spec.read_text()),args.output)
            return 0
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
    raise SystemExit(main())
