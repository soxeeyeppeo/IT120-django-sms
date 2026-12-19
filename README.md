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
| Member 1 | _[Ralph Dionson]_ | Backend and repository: project setup, settings, model, migrations, admin, URLs, views, requirements.txt, .gitignore, README skeleton |
| Member 2 | _[Carl Ariza]_ | Frontend: form validation (`forms.py`), templates, CSS, character counter script |
| Member 3 | _[Ted Theone Cabanete]_ | Twilio service (`services.py`), automated tests (`tests.py`), `.env.example` |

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

## Technologies and Dependencies

- Python 3.12 or newer
- Django
- Twilio Python SDK
- python-dotenv
- Requests
- SQLite

## Twilio Configuration

1. Create or sign in to a Twilio account.
2. Find the Account SID and Auth Token in the Twilio Console. Keep both private.
3. Get a Twilio sender number and copy it in E.164 format.
4. With a trial account, verify the recipient before any live test.
5. Check whether the Twilio account can send SMS to Philippine phone numbers.
6. Copy `.env.example` to `.env` and fill in the values yourself.
7. Never place real credentials in source code or screenshots.
8. Send no live SMS until the group owner explicitly requests testing to a verified recipient.

When Twilio accepts a message, the app records status `submitted`. It does not claim final
handset delivery.

## Running the Tests

Run:

```powershell
python manage.py test
```

The tests mock Twilio and do not send real SMS messages. They cover valid and invalid
form input, missing and wrong credentials, provider rejection, network timeout and
successful submission. No live SMS test has been performed yet.

## Screenshots

_TODO: add screenshots of the Send page, a success message, an error message and the
History page. Do not show real credentials or phone numbers._
