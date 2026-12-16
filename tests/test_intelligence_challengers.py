import copy
import json
from pathlib import Path
import unittest

from skell_sound_match.intelligence_challengers import CORE_COMMIT, challenger_recipes, mapped_challenger_recipes, EXPECTED_BLOBS
from skell_sound_match.recipe_export import create_integration_plan


def preview():
    return {"schema": "skell.intelligence.preview", "version": 1, "schemaVersion": 1,
            "coreCommit": CORE_COMMIT, "ready": False, "status": "draft",
            "requiresRenderValidation": True,
            "catalog": [{"id": "skellpreset:1", "name": "EQ (Classic)", "verified": True,
                         "available": True, "capabilities": ["eq"]}],
            "plans": [{"id": "candidate-1", "stages": [{"effectId": "skellpreset:1",
                        "capability": "eq", "parameters": {}, "requiresParameterMapping": True}]}]}


class IntelligenceChallengerTests(unittest.TestCase):
    def test_stays_unapproved(self):
        data = preview()
        original = copy.deepcopy(data)
        recipe = challenger_recipes(data)[0]
        self.assertEqual(data, original)
        self.assertTrue(recipe["not_approved_for_native_recall"])
        self.assertFalse(create_integration_plan(recipe, "skell-preset")["ready"])

    def test_rejects_unpinned(self):
        data = preview()
        data["coreCommit"] = "wrong"
        with self.assertRaises(ValueError):
            challenger_recipes(data)

    def test_rejects_guessed_parameters(self):
        data = preview()
        data["plans"][0]["stages"][0]["parameters"] = {"gain": 99}
        with self.assertRaises(ValueError):
            challenger_recipes(data)

    def test_rejects_unknown_effect(self):
        data = preview()
        data["plans"][0]["stages"][0]["effectId"] = "skellpreset:999"
        with self.assertRaises(ValueError):
            challenger_recipes(data)

    def mapped_preview(self):
        data = preview()
        data["sourceBlobs"] = EXPECTED_BLOBS.copy()
        data["parameterCandidates"] = [json.loads((Path(__file__).parent / "fixtures" / "intelligence_seed.json").read_text(encoding="utf-8"))]
        return data

    def test_mapped_estimates_stay_unapproved(self):
        recipe = mapped_challenger_recipes(self.mapped_preview())[0]
        self.assertTrue(recipe["not_approved_for_native_recall"])
        self.assertFalse(create_integration_plan(recipe, "skell-preset")["ready"])
        self.assertEqual(recipe["stages"][0]["processors"][0]["parameters"]["p1"]["status"], "estimated")

    def test_mapped_rejects_source_drift(self):
        data = self.mapped_preview()
        data["sourceBlobs"]["Source/PluginProcessor.cpp"] = "wrong"
        with self.assertRaises(ValueError):
            mapped_challenger_recipes(data)

    def test_mapped_rejects_nonfinite(self):
        data = self.mapped_preview()
        data["parameterCandidates"][0]["document"]["chain"][0]["params"][0] = float("nan")
        with self.assertRaises(ValueError):
            mapped_challenger_recipes(data)


if __name__ == "__main__":
    unittest.main()
