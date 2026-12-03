"""Validated, versioned production manifest for local YST video jobs.

The v1 format intentionally uses only the Python standard library and
preserves compatibility with the existing scene-list demo.
"""
import json
import math
from pathlib import Path
from media_schema import validate_assets, validate_shots

SCHEMA_VERSION = "1.0"
MAX_SCENES = 100


def _text(value, label, maximum, required=True):
    if not isinstance(value, str) or len(value) > maximum or (required and not value.strip()):
        raise ValueError(f"Invalid {label}: expected {'non-empty ' if required else ''}text of at most {maximum} characters")
    return value


def validate_manifest(data):
    """Return a normalized copy or raise ValueError (never silently fix bad IDs)."""
    if isinstance(data, list):
        data = {"schema_version": SCHEMA_VERSION, "project": {"id": "local-demo", "title": "Local demo"}, "scenes": data}
    if not isinstance(data, dict) or data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Manifest must use schema_version '1.0'")
    project = data.get("project")
    if not isinstance(project, dict):
        raise ValueError("project must be an object")
    project_id = _text(project.get("id"), "project.id", 100)
    project_title = _text(project.get("title"), "project.title", 200)
    scenes = data.get("scenes")
    if not isinstance(scenes, list) or not 1 <= len(scenes) <= MAX_SCENES:
        raise ValueError("scenes must contain 1 to 100 items")
    assets = validate_assets(data.get('assets', []))
    asset_ids = {a['id'] for a in assets}
    normalized, ids, shot_ids = [], set(), set()
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index} must be an object")
        sid = _text(scene.get("id", f"scene-{index:03d}"), f"scene {index}.id", 100)
        if sid in ids:
            raise ValueError(f"Duplicate scene id: {sid}")
        ids.add(sid)
        item = {
            "id": sid,
            "title": _text(scene.get("title"), f"scene {index}.title", 120),
            "narration": _text(scene.get("narration"), f"scene {index}.narration", 2000),
        }
        if "visual_prompt" in scene:
            item["visual_prompt"] = _text(scene["visual_prompt"], "visual_prompt", 2000)
        source_ids = scene.get("source_ids", [])
        if not isinstance(source_ids, list) or any(type(x) is not int or x < 1 for x in source_ids):
            raise ValueError(f"Invalid source_ids in scene {sid}")
        item["source_ids"] = list(source_ids)
        if "duration_seconds" in scene:
            duration = scene["duration_seconds"]
            if type(duration) not in (float, int) or not math.isfinite(duration) or not 0 < duration <= 3600:
                raise ValueError(f"Invalid duration_seconds in scene {sid}")
            item["duration_seconds"] = duration
        item['shots'] = validate_shots(scene.get('shots', []), asset_ids, shot_ids, item.get('duration_seconds'))
        normalized.append(item)
    return {"schema_version": SCHEMA_VERSION, "project": {"id": project_id, "title": project_title}, "scenes": normalized, "assets": assets}


def load_manifest(path):
    return validate_manifest(json.loads(Path(path).read_text(encoding="utf-8")))
