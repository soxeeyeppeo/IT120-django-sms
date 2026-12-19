import requests
from django.conf import settings
from twilio.base.exceptions import TwilioRestException
from twilio.http.http_client import TwilioHttpClient
from twilio.rest import Client


AUTH_ERROR_CODES = {20003, 20008}
REJECTED_REQUEST_CODES = {21211, 21212, 21610, 21612, 21614, 21617, 21602}


def _failed(error):
    return {
        "ok": False,
        "status": "failed",
        "sid": None,
        "error": error,
    }


def send_sms(recipient: str, body: str) -> dict:
    try:
        account_sid = settings.TWILIO_ACCOUNT_SID
        auth_token = settings.TWILIO_AUTH_TOKEN
        from_number = settings.TWILIO_PHONE_NUMBER

        if not account_sid or not auth_token or not from_number:
            return _failed(
                "Twilio is not configured. Add the required credentials to .env."
            )

        http_client = TwilioHttpClient(timeout=10)
        client = Client(account_sid, auth_token, http_client=http_client)
        message = client.messages.create(
            to=recipient,
            from_=from_number,
            body=body,
        )

        if not getattr(message, "sid", None):
            return _failed("Twilio did not return a submission ID.")

        return {
            "ok": True,
            "status": "submitted",
            "sid": message.sid,
            "error": None,
        }
    except TwilioRestException as exc:
        try:
            code = int(getattr(exc, "code", 0) or 0)
        except (TypeError, ValueError):
            code = 0

        if code in AUTH_ERROR_CODES:
            return _failed("Twilio rejected the account credentials.")
        if code in REJECTED_REQUEST_CODES:
            return _failed("Twilio rejected the recipient or message.")
        return _failed("Twilio could not submit the message.")
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
        return _failed("Twilio could not be reached. Check the network and try again.")
    except requests.exceptions.RequestException:
        return _failed("A network error occurred while contacting Twilio.")
    except Exception:
        return _failed("An unexpected error occurred while submitting the message.")
