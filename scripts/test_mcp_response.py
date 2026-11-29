import json
import unittest
from unittest.mock import Mock, patch

from cloud_pipeline import wait_for_carousel_item
from cloud_publish_test import MCP


STATUS_TOOL = "INSTAGRAM_GET_POST_STATUS"
PROFILE_TOOL = "INSTAGRAM_GET_USER_INFO"


def offline_client(*responses, successful=True):
    replies = []
    for data in responses:
        entry = {"response": {"successful": successful, "data": data}}
        body = json.dumps({"data": {"results": [entry]}})
        replies.append({"result": {"content": [{"type": "text", "text": body}]}})
    client = MCP.__new__(MCP)
    client.request = Mock(side_effect=replies)
    return client


class ProviderResponseTests(unittest.TestCase):
    def test_pending_then_finished_reaches_carousel_waiter(self):
        client = offline_client({"status_code": "IN_PROGRESS"}, {"status_code": "FINISHED"})
        with patch("cloud_pipeline.time.sleep") as sleep:
            wait_for_carousel_item(client, "offline-child")
        sleep.assert_called_once()
        self.assertEqual(client.request.call_count, 2)

    def test_container_status_payload_is_preserved(self):
        for state in ("IN_PROGRESS", "FINISHED", "ERROR", "EXPIRED", "PUBLISHED"):
            with self.subTest(state=state):
                data = {"id": "child", "status": state, "status_code": state}
                self.assertEqual(offline_client(data).tool(STATUS_TOOL, {}), data)

    def test_error_and_expired_reach_carousel_waiter(self):
        for state in ("ERROR", "EXPIRED"):
            with self.subTest(state=state), self.assertRaisesRegex(RuntimeError, "not usable"):
                wait_for_carousel_item(offline_client({"status_code": state}), "offline-child")

    def test_numeric_http_errors_are_rejected(self):
        for code in (400, "429", 500):
            for tool in (STATUS_TOOL, PROFILE_TOOL):
                with self.subTest(code=code, tool=tool), self.assertRaisesRegex(RuntimeError, "Provider tool failed"):
                    offline_client({"status_code": code}).tool(tool, {})

    def test_provider_failure_takes_precedence_over_finished(self):
        failed = offline_client({"status_code": "FINISHED"}, successful=False)
        http_error = offline_client({"status_code": "FINISHED", "http_error": True})
        for client in (failed, http_error):
            with self.assertRaisesRegex(RuntimeError, "Provider tool failed"):
                client.tool(STATUS_TOOL, {})

    def test_absent_and_successful_http_status_are_accepted(self):
        for data in ({"id": "profile"}, {"status_code": 200}, {"status_code": "200"}):
            with self.subTest(data=data):
                self.assertEqual(offline_client(data).tool(PROFILE_TOOL, {}), data)

    def test_unrecognized_status_is_rejected(self):
        for code in ("UNEXPECTED", None, {}):
            with self.subTest(code=code), self.assertRaisesRegex(RuntimeError, "Invalid provider status_code"):
                offline_client({"status_code": code}).tool(STATUS_TOOL, {})

    def test_other_actions_cannot_claim_container_status(self):
        with self.assertRaisesRegex(RuntimeError, "Invalid provider status_code"):
            offline_client({"status_code": "FINISHED"}).tool(PROFILE_TOOL, {})
