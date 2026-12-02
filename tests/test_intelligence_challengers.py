import copy
import unittest

from skell_sound_match.intelligence_challengers import CORE_COMMIT, challenger_recipes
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


if __name__ == "__main__":
    unittest.main()
