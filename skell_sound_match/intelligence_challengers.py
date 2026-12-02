"""Import intelligence previews as unapproved challenger specifications only."""
from __future__ import annotations

import json
import re
from pathlib import Path

from .recipe_export import validate_recipe

CORE_COMMIT = "24c93a408b3b7ff598fdcb2370fae8fef5d8867a"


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


# Audited Preset parameter seed identities, not a native-render approval.
MAPPED_EFFECTS = {1: "EQ (Classic)", 2: "Compressor", 3: "Limiter", 4: "Gate", 5: "Saturator", 6: "Reverb", 7: "Delay", 11: "De-Esser", 16: "Stereo Width", 19: "VoxRack Smooth Comp", 20: "Studio Chorus"}
EXPECTED_BLOBS = {
    "Source/PluginProcessor.cpp": "48bcfc4a437ae2abc5739f315856bbd3866a6310",
    "Source/PluginProcessor.h": "54e954c38eefe15bbd734ac104ae808670ebd287",
    "Source/chain/EffectRegistry.h": "af317e7bf7138630e413468ed08e1c6a4f651304",
    "Source/chain/PresetPackage.cpp": "76bb6690d78bcd91e27ae14441c61ef7cdd9ccc0",
    "Source/chain/PresetPackage.h": "89bf7b0e3df1ab945da5e6f8b868654564faad97",
}

# Exact additional audited source pair: read-only live analysis hooks added.
# Never accept a mixed pair of processor revisions or relax the other pins.
LIVE_ANALYSIS_BLOBS = dict(EXPECTED_BLOBS, **{
    "Source/PluginProcessor.cpp": "128825d92c0f2ccd9887321aff60dce81a151f86",
    "Source/PluginProcessor.h": "e732e6a84292f53c7251de4f9241cca516915762",
})

def mapped_challenger_recipes(preview: dict) -> list[dict]:
    """Convert parameter seeds to explicitly estimated normalized parameters."""
    challenger_recipes(preview)  # validate pinned upstream schema
    if preview.get("sourceBlobs") not in (EXPECTED_BLOBS, LIVE_ANALYSIS_BLOBS):
        raise ValueError("Parameter source audit mismatch")
    seeds = preview.get("parameterCandidates")
    if not isinstance(seeds, list) or len(seeds) > 24:
        raise ValueError("Invalid seed list")
    result, seen = [], set()
    import math
    def normalized(v):
        return type(v) in (int, float) and math.isfinite(v) and 0 <= v <= 1
    for seed in seeds:
        if not isinstance(seed, dict) or seed.get("approval") != "experimental-unrendered" or seed.get("requiresMeasuredRender") is not True:
            raise ValueError("Unapproved seed required")
        sid = seed.get("id")
        if not isinstance(sid, str) or not re.fullmatch(r"candidate-[1-8]-seed-[1-3]", sid) or sid in seen:
            raise ValueError("Invalid or duplicate seed ID")
        seen.add(sid)
        d = seed.get("document")
        if not isinstance(d, dict) or d.get("schemaVersion") != 2 or d.get("bank") != "Intelligence Experiments":
            raise ValueError("Invalid seed document")
        g = d.get("globals")
        if not isinstance(g, dict) or g.get("macros") != [.5] * 8 or g.get("mode") != 1:
            raise ValueError("Neutral macro/advanced mode required")
        for key, low, high in (("inputDb",-24,24),("outputDb",-24,0),("mix",0,1)):
            x = g.get(key)
            if type(x) not in (int,float) or not math.isfinite(x) or not low <= x <= high:
                raise ValueError("Invalid global " + key)
        chain, count = d.get("chain"), d.get("activeSlotCount")
        if not isinstance(chain, list) or len(chain) != 16 or type(count) is not int or not 10 <= count <= 16:
            raise ValueError("Invalid seed rack geometry")
        processors, used, empty_seen = [], set(), False
        for i, slot in enumerate(chain):
            if not isinstance(slot, dict) or type(slot.get("slotId")) is not int or slot["slotId"] != i or type(slot.get("type")) is not int or type(slot.get("enabled")) is not bool:
                raise ValueError("Invalid slot")
            t, params, wet = slot["type"], slot.get("params"), slot.get("wet")
            if not isinstance(params, list) or len(params) != 16 or not all(normalized(x) for x in params) or not normalized(wet):
                raise ValueError("Invalid seed parameters")
            if t == 0:
                if slot["enabled"]:
                    raise ValueError("Empty slot enabled")
                empty_seen = True
                continue
            if t not in MAPPED_EFFECTS or t in used or empty_seen or i >= count or not slot["enabled"]:
                raise ValueError("Unsupported or duplicate effect")
            used.add(t)
            values = {f"p{j+1}": {"value": value, "status": "estimated", "unit": "normalized", "origin": "intelligence_heuristic"}
                      for j, value in enumerate(params)}
            values["wet"] = {"value": wet, "status": "estimated", "unit": "normalized", "origin": "intelligence_heuristic"}
            processors.append({"slot": i+1, "name": MAPPED_EFFECTS[t], "parameters": values,
                               "proposed_native_id": f"skellpreset:{t}", "parameter_mapping_required": True})
        if not processors:
            raise ValueError("Empty mapped chain")
        result.append(validate_recipe({"schema": "skell.sound-match.recipe", "version": 1,
                       "id": "intelligence-" + sid, "not_approved_for_native_recall": True,
                       "origin": "offline-intelligence-seed", "requires_measured_render": True,
                       "seed_globals": {k: g[k] for k in ("mode","inputDb","outputDb","mix","macros")},
                       "stages": [{"id": "proposed-chain", "processors": processors}]}))
    return result


def main() -> None:
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("preview", type=Path)
    parser.add_argument("--mapped", action="store_true", help="intake estimated parameter seeds")
    args = parser.parse_args()
    if args.preview.stat().st_size > 1_000_000:
        parser.error("preview exceeds size budget")
    preview = json.loads(args.preview.read_text(encoding="utf-8"))
    print(json.dumps(mapped_challenger_recipes(preview) if args.mapped else challenger_recipes(preview), indent=2))


if __name__ == "__main__":
    main()
