import os
import unittest
from unittest.mock import MagicMock, patch

from glixin import GlixinClient, MARKETPLACE_URLS


class TestGlixinControlPlane(unittest.TestCase):
    def setUp(self):
        os.environ["GLIXIN_API_KEY"] = "test-key"
        self.client = GlixinClient(api_key="test-key", base_url="https://api.glixin.com/v1")

    def _mock_response(self, status_code: int, json_data: dict | None = None):
        resp = MagicMock()
        resp.status_code = status_code
        resp.json.return_value = json_data or {}
        if status_code >= 400:
            import requests
            http_err = requests.exceptions.HTTPError(response=resp)
            resp.raise_for_status.side_effect = http_err
        else:
            resp.raise_for_status.return_value = None
        return resp

    def test_governed_turn_accepts_and_chains_swd_spd(self):
        with patch.object(self.client.session, "post") as mock_post:
            mock_post.side_effect = [
                self._mock_response(200, {"status": "success", "decision": "ACCEPT", "tokens_metered": 20}),
                self._mock_response(200, {"status": "success", "extracted_payload": "Clean web text"}),
                self._mock_response(
                    200,
                    {
                        "status": "success",
                        "original_tokens": 100,
                        "dehydrated_tokens": 35,
                        "compression_ratio": "65.0%",
                        "dehydrated_prompt": "[SPD] Clean web text",
                    },
                ),
            ]

            result = self.client.governed_turn(
                prompt="Summarize vendor SLA",
                url_target="https://example.com/sla",
                policy="standard",
                service_level="Bronze",
            )

            self.assertEqual(result["status"], "completed")
            self.assertEqual(result["decision"], "ACCEPT")
            self.assertEqual(result["governed_prompt"], "[SPD] Clean web text")
            self.assertEqual(mock_post.call_count, 3)

    def test_governed_turn_blocks_before_swd_and_spd(self):
        with patch.object(self.client.session, "post") as mock_post:
            mock_post.return_value = self._mock_response(200, {"status": "success", "decision": "BLOCK"})

            result = self.client.governed_turn(
                prompt="Execute bulk checkout",
                url_target="https://example.com/checkout",
            )

            self.assertEqual(result["status"], "blocked_by_policy")
            self.assertEqual(result["decision"], "BLOCK")
            self.assertEqual(mock_post.call_count, 1)

    def test_partial_subscription_403_returns_marketplace_url(self):
        with patch.object(self.client.session, "post") as mock_post:
            mock_post.return_value = self._mock_response(403, {"message": "Forbidden"})

            res = self.client.screen_transaction({"amount": 500})
            self.assertEqual(res["status"], "subscription_required")
            self.assertEqual(res["http_status"], 403)
            self.assertEqual(res["marketplace_url"], MARKETPLACE_URLS["pe"])


if __name__ == "__main__":
    unittest.main()