import json
import unittest

from clauder_product.services import build_recommendation, find_nearby_developers, read_profile_tags


class TestProductServices(unittest.TestCase):
    def test_product_flow_keeps_raw_data_in_private_state(self):
        private_state = {}
        nearby = find_nearby_developers("dev001", private_state)
        requester = read_profile_tags("dev001", private_state)
        candidates = []
        for item in nearby["nearby_developers"]:
            profile = read_profile_tags(item["developer_id"], private_state)
            candidates.append({**profile, "proximity": item["proximity"]})

        recommendation = build_recommendation("dev001", requester["tags"], candidates)

        self.assertEqual(recommendation["query_developer"], "dev001")
        self.assertEqual(recommendation["matches"][0]["developer_id"], "dev002")
        self.assertIn("locations", private_state)
        self.assertIn("raw_profiles", private_state)
        safe_text = json.dumps(recommendation).lower()
        self.assertNotIn("alex kumar", safe_text)
        self.assertNotIn("lat", safe_text)
        self.assertNotIn("display_name", safe_text)
        self.assertEqual(recommendation["reveal_on_consent"], ["contact_handle", "desk_location"])


if __name__ == "__main__":
    unittest.main()
