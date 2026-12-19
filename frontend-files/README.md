# IT120 Django SMS Sender

## Description and Intended Users

A small Django web application that sends SMS text messages through the Twilio API.
A user types a phone number and a message, submits the form, and the app passes the
message to Twilio. Every attempt is saved, so the user can see a history of sent and
failed messages.

Intended users: staff of a small office, school or organization who need to send short
notices (reminders, announcements, alerts) to individual phone numbers from a browser,
without using a personal phone.

## SMS Workflow

1. The user opens the **Send** page (`/`) and enters a recipient number and a message.
2. The form checks the input:
   - Spaces, hyphens and parentheses are removed from the number, and it must then be in
     international format, for example `+639171234567`.
   - The message is required, cannot be only spaces, and can be at most 1600 characters.
3. If the input is invalid, the page shows the errors and keeps what the user typed.
4. If the input is valid, the view calls `send_sms()` in `sms_app/services.py`, which asks
   Twilio to send the message.
5. The result is saved as a `Message` record with status **Submitted** or **Failed**
   (failures are saved with the error reason).
6. On success the user sees "Message ... was submitted" and gets an empty form. On failure
   the user sees the reason and the typed values are kept so they can try again.
7. The **History** page (`/history/`) lists all saved messages, newest first.

Note: "submitted" means Twilio accepted the message for sending. The app does not confirm
that the message was delivered to the phone.

## Group Members and Responsibilities

| Member | Name | Responsibilities |
|---|---|---|
| Member 1 | _[Name]_ | Backend and repository: project setup, settings, model, migrations, admin, URLs, views, requirements.txt, .gitignore, README skeleton |
| Member 2 | _[Name]_ | Frontend: form validation (`forms.py`), templates, CSS, character counter script |
| Member 3 | _[Name]_ | Twilio service (`services.py`), automated tests (`tests.py`), `.env.example` |

## Installation

Requirements: Python 3.12 or newer, Git, and a Twilio account (a trial account works).

```powershell
git clone <repository-url>
cd IT120-django-sms

python -m venv venv
.\venv\Scripts\Activate.ps1        # macOS/Linux: source venv/bin/activate

pip install -r requirements.txt
```

Create a file named `.env` in the project folder (next to `manage.py`). Copy
`.env.example` and fill in your own values:

```
DJANGO_SECRET_KEY=your-own-random-secret-key
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX
```

Never commit the `.env` file. It is listed in `.gitignore`.

Create the database tables:

```powershell
python manage.py migrate
```

Optional, to use the admin site:

```powershell
python manage.py createsuperuser
```

## Running the App

```powershell
python manage.py runserver
```

Then open:

- http://127.0.0.1:8000/ to send an SMS
- http://127.0.0.1:8000/history/ to see message history
- http://127.0.0.1:8000/admin/ for the Django admin

With a Twilio trial account, messages can only be sent to phone numbers that are verified
in the Twilio console.

## Main Features

- Send an SMS to one phone number from a web form (Twilio).
- Input checks before sending, with a clear message next to each field:
  - The phone number is cleaned (spaces, hyphens and parentheses removed) and must be in
    international format, for example `+639171234567`.
  - The message is required, cannot be only spaces, and is limited to 1600 characters.
- Live character counter (out of 1600) and an estimate of SMS segments: 160 characters for a
  single plain-text message, 153 per part when split; 70 and 67 if the text contains emoji
  or other non-GSM characters.
- The Send button is disabled after the first click, so a double-click cannot send twice.
- Success and error alerts after every attempt; typed values are kept when something fails.
- History page with date, recipient, message, status and error, newest first, with an
  empty-state message.
- Responsive, keyboard-friendly layout that works on desktop and phone widths.

## Known Limitations

- "Submitted" only means Twilio accepted the message. The app does not track delivery.
- The segment count is an estimate. The real number is decided by Twilio and the carrier.
- The character counter and double-click protection need JavaScript. Without it the server
  still validates everything, but the button is not disabled.
- Only one recipient per message; no bulk sending, scheduling or replies.
- No login: anyone who can open the site can send messages and see the history.
- The history page shows all messages on one page (no pagination or search).
- With a Twilio trial account, only verified numbers can receive messages.

## Configuration

_TODO (Member 3): explain each variable in `.env.example`._

## Running the Tests

_TODO (Member 3): `python manage.py test` and what the tests cover._

## Screenshots

_TODO: add screenshots of the Send page, a success message, an error message and the
History page. Do not show real credentials or phone numbers._
