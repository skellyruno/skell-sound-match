"""Import intelligence previews as unapproved challenger specifications only."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .recipe_export import validate_recipe

CORE_COMMIT = "4655972059a93f5f359e837bf3f670ae6070679f"


def challenger_recipes(preview: dict) -> list[dict]:
    """Translate stable IDs to named draft recipes; never render or promote."""
    if (not isinstance(preview, dict) or preview.get("schema") != "skell.intelligence.preview"
            or preview.get("version") != 1 or preview.get("schemaVersion") != 1
            or preview.get("coreCommit") != CORE_COMMIT
            or preview.get("ready") is not False or preview.get("status") != "draft"
            or preview.get("requiresRenderValidation") is not True):
        raise ValueError("Expected a pinned, unapproved intelligence preview")
    catalog = preview.get("catalog")
    plans = preview.get("plans")
    if not isinstance(catalog, list) or len(catalog) > 512:
        raise ValueError("Invalid catalog")
    if not isinstance(plans, list) or not 1 <= len(plans) <= 8:
        raise ValueError("Invalid challenger count")
    effects = {}
    for entry in catalog:
        if not isinstance(entry, dict):
            raise ValueError("Invalid effect")
        effect_id = entry.get("id")
        if not isinstance(effect_id, str) or not re.fullmatch(r"skellpreset:[1-9][0-9]*", effect_id):
            raise ValueError("Invalid stable effect ID")
        if effect_id in effects:
            raise ValueError("Duplicate effect ID")
        if (entry.get("verified") is not True or entry.get("available") is not True
                or not isinstance(entry.get("name"), str) or not entry["name"].strip()
                or not isinstance(entry.get("capabilities"), list)):
            raise ValueError("Unverified catalog effect")
        effects[effect_id] = entry
    recipes, seen = [], set()
    for plan in plans:
        if not isinstance(plan, dict):
            raise ValueError("Invalid plan")
        plan_id = plan.get("id")
        if not isinstance(plan_id, str) or not re.fullmatch(r"candidate-[1-8]", plan_id) or plan_id in seen:
            raise ValueError("Invalid or duplicate candidate ID")
        seen.add(plan_id)
        stages = plan.get("stages")
        if not isinstance(stages, list) or not 1 <= len(stages) <= 12:
            raise ValueError("Invalid stage count")
        processors, used = [], set()
        for slot, stage in enumerate(stages, 1):
            if not isinstance(stage, dict):
                raise ValueError("Invalid stage")
            effect_id = stage.get("effectId")
            if not isinstance(effect_id, str) or effect_id not in effects or effect_id in used:
                raise ValueError("Unknown or repeated effect")
            if stage.get("parameters") != {} or stage.get("requiresParameterMapping") is not True:
                raise ValueError("Only unmapped stages are accepted")
            entry = effects[effect_id]
            if stage.get("capability") not in entry["capabilities"]:
                raise ValueError("Capability mismatch")
            used.add(effect_id)
            processors.append({"slot": slot, "name": entry["name"], "parameters": {},
                               "proposed_native_id": effect_id,
                               "parameter_mapping_required": True})
        recipe = {"schema": "skell.sound-match.recipe", "version": 1,
                  "id": "intelligence-" + plan_id,
                  "not_approved_for_native_recall": True,
                  "origin": "offline-intelligence-preview",
                  "requires_measured_render": True,
                  "stages": [{"id": "proposed-chain", "processors": processors}]}
        recipes.append(validate_recipe(recipe))
    return recipes


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    args = parser.parse_args()
    if args.preview.stat().st_size > 1_000_000:
        parser.error("preview exceeds size budget")
    print(json.dumps(challenger_recipes(json.loads(args.preview.read_text(encoding="utf-8"))), indent=2))


if __name__ == "__main__":
    main()
