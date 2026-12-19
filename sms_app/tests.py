from unittest.mock import Mock, patch

import requests
from django.test import TestCase, override_settings
from django.urls import reverse
from twilio.base.exceptions import TwilioRestException

from .forms import SMSForm
from .models import Message
from .services import send_sms


def make_twilio_error(status, code, message):
    return TwilioRestException(
        status=status,
        code=code,
        method="POST",
        uri="/2010-04-01/Accounts/test/Messages.json",
        msg=message,
    )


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
    TWILIO_ACCOUNT_SID="test-account",
    TWILIO_AUTH_TOKEN="test-token",
    TWILIO_PHONE_NUMBER="+15551234567",
)
class SMSServiceTests(TestCase):
    def test_missing_credentials_fail_without_calling_twilio(self):
        with override_settings(
            TWILIO_ACCOUNT_SID="",
            TWILIO_AUTH_TOKEN="",
            TWILIO_PHONE_NUMBER="",
        ), patch("sms_app.services.Client") as client:
            result = send_sms("+639171234567", "Hello")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["sid"])
        self.assertIsNotNone(result["error"])
        client.assert_not_called()

    def test_wrong_credentials_return_safe_failure(self):
        error = make_twilio_error(401, 20003, "Authentication Error: sensitive details")
        with patch("sms_app.services.Client") as client:
            client.return_value.messages.create.side_effect = error
            result = send_sms("+639171234567", "Hello")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["sid"])
        self.assertEqual(result["error"], "Twilio rejected the account credentials.")

    def test_provider_rejection_returns_safe_failure(self):
        error = make_twilio_error(400, 21614, "The 'To' number is invalid")
        with patch("sms_app.services.Client") as client:
            client.return_value.messages.create.side_effect = error
            result = send_sms("+639171234567", "Hello")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["sid"])
        self.assertEqual(result["error"], "Twilio rejected the recipient or message.")

    def test_network_timeout_returns_safe_failure(self):
        with patch("sms_app.services.Client") as client:
            client.return_value.messages.create.side_effect = (
                requests.exceptions.Timeout("internal timeout details")
            )
            result = send_sms("+639171234567", "Hello")

        self.assertFalse(result["ok"])
        self.assertEqual(result["status"], "failed")
        self.assertIsNone(result["sid"])
        self.assertIn("network", result["error"].lower())

    def test_successful_submission_does_not_claim_delivery(self):
        message = Mock(sid="SM123456789")
        with patch("sms_app.services.Client") as client:
            client.return_value.messages.create.return_value = message
            result = send_sms("+639171234567", "Hello")

        self.assertEqual(result, {
            "ok": True,
            "status": "submitted",
            "sid": "SM123456789",
            "error": None,
        })
        client.return_value.messages.create.assert_called_once_with(
            to="+639171234567",
            from_="+15551234567",
            body="Hello",
        )


class SMSViewTests(TestCase):
    @override_settings(
        TWILIO_ACCOUNT_SID="test-account",
        TWILIO_AUTH_TOKEN="test-token",
        TWILIO_PHONE_NUMBER="+15551234567",
    )
    def test_success_message_uses_submitted_not_delivered(self):
        message = Mock(sid="SM987654321")
        with patch("sms_app.services.Client") as client:
            client.return_value.messages.create.return_value = message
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
        self.assertEqual(saved.provider_sid, "SM987654321")
