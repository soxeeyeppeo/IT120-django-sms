import requests
from django.conf import settings


# TextBee turns an Android phone into an SMS gateway: this request asks
# TextBee to have the connected phone send the SMS from its own SIM.
TEXTBEE_SEND_URL = "https://api.textbee.dev/api/v1/gateway/send-sms"
REQUEST_TIMEOUT_SECONDS = 15

# Readable messages for the HTTP errors TextBee documents.
HTTP_ERROR_MESSAGES = {
    400: "TextBee could not send the message. Check that the phone is connected, "
         "the device is enabled and the number is valid.",
    401: "TextBee rejected the API key.",
    403: "This TextBee account is not allowed to send messages.",
    404: "The TextBee device was not found. Check TEXTBEE_DEVICE_ID.",
    429: "The TextBee daily or monthly message limit has been reached.",
}


def _failed(error):
    return {
        "ok": False,
        "status": "failed",
        "sid": None,
        "error": error,
    }


def send_sms(recipient: str, body: str) -> dict:
    try:
        api_key = settings.TEXTBEE_API_KEY
        device_id = settings.TEXTBEE_DEVICE_ID
        sim_slot = settings.TEXTBEE_SIM_SLOT.strip()

        if not api_key:
            return _failed(
                "TextBee is not configured. Add the required credentials to .env."
            )
        if sim_slot and sim_slot not in {"0", "1"}:
            return _failed("TEXTBEE_SIM_SLOT in .env must be 0 (SIM 1) or 1 (SIM 2).")

        payload = {"recipients": [recipient], "message": body}
        if device_id:
            payload["deviceId"] = device_id
        if sim_slot:
            # Which SIM on a dual-SIM phone sends the SMS: 0 = SIM 1, 1 = SIM 2.
            payload["simSlotIndex"] = int(sim_slot)

        response = requests.post(
            TEXTBEE_SEND_URL,
            json=payload,
            headers={"x-api-key": api_key},
            timeout=REQUEST_TIMEOUT_SECONDS,
        )

        if response.status_code != 200:
            return _failed(
                HTTP_ERROR_MESSAGES.get(
                    response.status_code,
                    "TextBee could not process the message. Try again later.",
                )
            )

        data = response.json().get("data") or {}
        batch_id = data.get("smsBatchId")
        if data.get("success") is not True or not batch_id:
            return _failed("TextBee did not accept the message.")

        # Accepted and queued on the phone: "submitted", not "delivered".
        return {
            "ok": True,
            "status": "submitted",
            "sid": batch_id,
            "error": None,
        }
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
        return _failed("TextBee could not be reached. Check the network and try again.")
    except requests.exceptions.RequestException:
        return _failed("A network error occurred while contacting TextBee.")
    except Exception:
        return _failed("An unexpected error occurred while submitting the message.")
