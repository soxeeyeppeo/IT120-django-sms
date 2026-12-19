from unittest.mock import Mock, patch

import requests
from django.test import TestCase, override_settings
from django.urls import reverse

from .forms import SMSForm
from .models import Message
from .services import TEXTBEE_SEND_URL, send_sms


def make_response(status_code, json_data=None):
    """A fake HTTP response, so the tests never contact TextBee."""
    response = Mock(status_code=status_code)
    response.json.return_value = json_data if json_data is not None else {}
    return response


SUCCESS_RESPONSE = make_response(200, {
    "data": {
        "success": True,
        "message": "SMS added to queue for processing",
        "smsBatchId": "66b1f2c3a4d5e6f7a8b9c0d2",
        "recipientCount": 1,
    }
})


class SMSFormTests(TestCase):
    def test_valid_input_normalizes_recipient(self):
        form = SMSForm(data={
            "recipient": "+63 (917) 123-4567",
            "message": "A valid message",
        })
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["recipient"], "+639171234567")

    def test_empty_number_is_invalid(self):
        form = SMSForm(data={"recipient": "", "message": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)

    def test_empty_message_is_invalid(self):
        form = SMSForm(data={"recipient": "+639171234567", "message": ""})
        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_whitespace_only_message_is_invalid(self):
        form = SMSForm(data={"recipient": "+639171234567", "message": "   "})
        self.assertFalse(form.is_valid())
        self.assertIn("message", form.errors)

    def test_invalid_number_is_invalid(self):
        form = SMSForm(data={"recipient": "09171234567", "message": "Hello"})
        self.assertFalse(form.is_valid())
        self.assertIn("recipient", form.errors)


@override_settings(
    TEXTBEE_API_KEY="test-api-key",
    TEXTBEE_DEVICE_ID="test-device",
    TEXTBEE_SIM_SLOT="",
)
class SMSServiceTests(TestCase):
    def assertFailed(self, result, expected_text):
        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["sid"])
        self.assertIn(expected_text, result["error"])

    def test_missing_api_key_fails_without_calling_textbee(self):
        with override_settings(TEXTBEE_API_KEY=""), \
                patch("sms_app.services.requests.post") as post:
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "not configured")
        post.assert_not_called()

    def test_wrong_api_key_returns_safe_failure(self):
        with patch("sms_app.services.requests.post",
                   return_value=make_response(401, {"message": "Unauthorized"})):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "rejected the API key")
        self.assertNotIn("test-api-key", result["error"])

    def test_unknown_device_returns_clear_failure(self):
        with patch("sms_app.services.requests.post",
                   return_value=make_response(404, {"message": "Device not found"})):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "device was not found")

    def test_provider_rejection_returns_safe_failure(self):
        with patch("sms_app.services.requests.post",
                   return_value=make_response(400, {"error": "No enabled device found."})):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "could not send the message")

    def test_message_limit_returns_clear_failure(self):
        with patch("sms_app.services.requests.post",
                   return_value=make_response(429, {"message": "Daily limit reached"})):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "limit has been reached")

    def test_server_error_returns_safe_failure(self):
        with patch("sms_app.services.requests.post", return_value=make_response(500)):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "could not process the message")

    def test_unexpected_success_body_is_not_treated_as_submitted(self):
        with patch("sms_app.services.requests.post",
                   return_value=make_response(200, {"data": {"success": False}})):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "did not accept")

    def test_network_timeout_returns_safe_failure(self):
        with patch("sms_app.services.requests.post",
                   side_effect=requests.exceptions.Timeout("internal timeout details")):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "network")

    def test_connection_error_returns_safe_failure(self):
        with patch("sms_app.services.requests.post",
                   side_effect=requests.exceptions.ConnectionError("no route")):
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "could not be reached")

    def test_successful_submission_does_not_claim_delivery(self):
        with patch("sms_app.services.requests.post", return_value=SUCCESS_RESPONSE) as post:
            result = send_sms("+639171234567", "Hello")

        self.assertEqual(result, {
            "ok": True,
            "status": "submitted",
            "sid": "66b1f2c3a4d5e6f7a8b9c0d2",
            "error": None,
        })
        post.assert_called_once_with(
            TEXTBEE_SEND_URL,
            json={
                "recipients": ["+639171234567"],
                "message": "Hello",
                "deviceId": "test-device",
            },
            headers={"x-api-key": "test-api-key"},
            timeout=15,
        )

    def test_sim_slot_is_sent_when_configured(self):
        with override_settings(TEXTBEE_SIM_SLOT="1"), \
                patch("sms_app.services.requests.post", return_value=SUCCESS_RESPONSE) as post:
            result = send_sms("+639171234567", "Hello")

        self.assertTrue(result["ok"])
        self.assertEqual(post.call_args.kwargs["json"]["simSlotIndex"], 1)

    def test_invalid_sim_slot_fails_without_calling_textbee(self):
        with override_settings(TEXTBEE_SIM_SLOT="SIM2"), \
                patch("sms_app.services.requests.post") as post:
            result = send_sms("+639171234567", "Hello")

        self.assertFailed(result, "TEXTBEE_SIM_SLOT")
        post.assert_not_called()

    def test_device_id_is_optional(self):
        with override_settings(TEXTBEE_DEVICE_ID=""), \
                patch("sms_app.services.requests.post", return_value=SUCCESS_RESPONSE) as post:
            result = send_sms("+639171234567", "Hello")

        self.assertTrue(result["ok"])
        self.assertNotIn("deviceId", post.call_args.kwargs["json"])


@override_settings(TEXTBEE_SIM_SLOT="")
class SMSViewTests(TestCase):
    @override_settings(TEXTBEE_API_KEY="test-api-key", TEXTBEE_DEVICE_ID="test-device")
    def test_success_message_uses_submitted_not_delivered(self):
        with patch("sms_app.services.requests.post", return_value=SUCCESS_RESPONSE):
            response = self.client.post(
                reverse("send"),
                {"recipient": "+639171234567", "message": "Hello"},
                follow=True,
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "submitted")
        self.assertNotContains(response, "delivered")
        saved = Message.objects.get()
        self.assertEqual(saved.status, "submitted")
        self.assertEqual(saved.provider_sid, "66b1f2c3a4d5e6f7a8b9c0d2")

    @override_settings(TEXTBEE_API_KEY="test-api-key")
    def test_failure_is_saved_and_typed_values_are_kept(self):
        with patch("sms_app.services.requests.post", return_value=make_response(401)):
            response = self.client.post(
                reverse("send"),
                {"recipient": "+639171234567", "message": "Keep this text"},
            )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "rejected the API key")
        self.assertContains(response, "Keep this text")
        self.assertEqual(Message.objects.get().status, "failed")

    def test_invalid_input_is_not_sent_or_saved(self):
        with patch("sms_app.services.requests.post") as post:
            response = self.client.post(reverse("send"), {"recipient": "", "message": ""})

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Enter the recipient phone number.")
        self.assertContains(response, "Enter a message to send.")
        post.assert_not_called()
        self.assertEqual(Message.objects.count(), 0)
