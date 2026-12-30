import unittest
from app.agents.exposure import compute_exposure_score


class TestExposure(unittest.TestCase):
    def test_direct_supplier_match_scores_higher(self):
        static = [{"dimension_type": "supplier", "dimension_value": "TSMC", "weight": 0.5}]
        event_dims = {"supplier": ["TSMC Foundry"]}
        result = compute_exposure_score(static, event_dims, event_severity=5)
        # 0.5 * 1.0 * 1.2 * 100 = 60.0
        self.assertEqual(result.exposure_score, 60.0)
        self.assertEqual(result.direction, "negative")
        self.assertEqual(len(result.channels), 1)

    def test_different_regions_do_not_falsely_match(self):
        # Regression test: "East Asia" must NOT match "Europe"
        static = [{"dimension_type": "region", "dimension_value": "East Asia", "weight": 0.4}]
        event_dims = {"region": ["Europe"]}
        result = compute_exposure_score(static, event_dims, event_severity=4)
        self.assertEqual(result.exposure_score, 0.0)
        self.assertEqual(result.channels, [])

    def test_shared_broad_region_gets_half_match(self):
        static = [{"dimension_type": "region", "dimension_value": "East Asia", "weight": 0.5}]
        event_dims = {"region": ["South Asia"]}
        result = compute_exposure_score(static, event_dims, event_severity=5)
        # 0.5 * 0.5 * 1.0 * 100 = 25.0
        self.assertEqual(result.exposure_score, 25.0)
        self.assertEqual(result.direction, "mixed")

    def test_score_caps_at_100(self):
        static = [
            {"dimension_type": "supplier", "dimension_value": "Chip Co", "weight": 0.9},
            {"dimension_type": "region", "dimension_value": "Taiwan", "weight": 0.8},
        ]
        event_dims = {"supplier": ["Chip Co"], "region": ["Taiwan"]}
        result = compute_exposure_score(static, event_dims, event_severity=5)
        self.assertEqual(result.exposure_score, 100.0)


if __name__ == "__main__":
    unittest.main()
