# SMS Sender: IT 120 Group Project

A simple website for sending text messages (SMS) to a phone number, built with Django for
IT 120 – Integrative Programming and Technologies.

## What the App Does

You open the website, type a phone number and a message, and click **Send SMS**. The
website passes your message to an SMS service, which sends it to the phone as a normal
text message. The website then tells you whether it worked, and keeps a list of every
message you tried to send.

**Who it is for:** staff of a small office, school or organization who need to send short
notices, such as reminders, announcements or alerts, to individual phone numbers from a
computer instead of from a personal phone.

**Which SMS service we use, and why:** the assignment suggests Twilio, but Twilio does not
offer free trial accounts in the Philippines. Its website shows "Trials are currently
unavailable in Philippines". We use **TextBee** instead. TextBee is free, works with
Philippine numbers, and sends each message from a real Android phone connected to the
service.

## How It Works

1. You open the **Send** page and type the recipient's phone number and your message.
2. The website checks what you typed before sending anything:
   - The phone number must be in international format: a `+`, the country code, then the
     number, for example `+639171234567`. Spaces, dashes and brackets are allowed and
     removed automatically.
   - The message cannot be empty and can be at most 1600 characters.
3. If something is wrong, the page explains the problem next to the field and keeps what
   you typed, so you only need to fix the mistake.
4. If everything is correct, the website sends the message to TextBee. TextBee passes it
   to our Android phone, and the phone sends it as a normal SMS.
5. The website shows a green message if TextBee accepted the text, or a red message
   explaining what went wrong.
6. Every attempt, successful or not, is saved. The **History** page shows them all,
   newest first.

**"Submitted" is not the same as "delivered".** When the website says a message was
*submitted*, it means TextBee accepted it and queued it for sending. It does not prove
the message reached the other phone, so the website never says "delivered".

## Main Features

- **Send an SMS** to one phone number from a simple web form.
- **Input checks** before sending, with a clear explanation next to each field.
- **Clear error messages** when something goes wrong: the SMS service is not set up, the
  access key is wrong, the phone is not found or offline, the free message limit is used
  up, or the internet connection fails. Secret keys are never shown on the page.
- **Character counter** that updates as you type and estimates how many SMS parts the
  message will use. One SMS holds 160 plain characters, or 70 if it contains emoji.
- **No double sending:** the Send button is disabled after the first click.
- **Message history** with the date, recipient, message, status (Submitted or Failed) and
  the reason for any failure.
- **Admin page** where saved messages can be viewed, filtered and searched.
- **Works on phones and computers**, and can be used with the keyboard alone.

## Group Members and Responsibilities

| Member | Name | Responsibilities |
|---|---|---|
| Member 1 | Ralph Dionson | Project setup and the "engine" of the website: settings, database, pages and links, sending logic, list of required packages, this README |
| Member 2 | Carl Ariza | What the user sees: the form and its checks, page layouts, styling, character counter |
| Member 3 | Ted Theone Cabanete | Connection to the SMS service, automated tests, example settings file (`.env.example`) |

## What We Used

| Tool | What it does in this project |
|---|---|
| **Python** (3.12 or newer) | The programming language the website is written in |
| **Django** 6.1 | A ready-made framework for building websites in Python |
| **TextBee** | The SMS service. A free app on an Android phone turns the phone into a sender that our website controls over the internet. |
| **Requests** | A Python package that lets the website talk to TextBee over the internet |
| **python-dotenv** | Reads secret settings, such as the TextBee key, from a private file named `.env` |
| **SQLite** | A small database, stored in one file, that keeps the message history |
| **HTML, CSS, JavaScript** | Build the pages, style them, and run the live character counter |

The exact versions are listed in `requirements.txt`.

## Setting It Up

You need:

- a computer with **Python 3.12 or newer** and **Git** installed
- a free **TextBee** account (see the next section)
- an **Android phone** with a SIM card that has load, to send the messages

The commands below are typed into a **terminal**: on Windows, open **PowerShell**.

**1. Download the project and go into its folder**

```powershell
git clone https://github.com/soxeeyeppeo/IT120-django-sms.git
cd IT120-django-sms
```

**2. Create a separate Python workspace for the project.** This is called a *virtual
environment*. It keeps this project's packages apart from the rest of the computer.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

On macOS or Linux, use `source venv/bin/activate` for the second line.

**3. Install the packages the project needs**

```powershell
pip install -r requirements.txt
```

**4. Create your private settings file.** Copy `.env.example` to a new file named `.env`
in the same folder, and fill in your own values:

```
SECRET_KEY=any-long-random-text-you-make-up
DEBUG=True
TEXTBEE_API_KEY=your-textbee-api-key
TEXTBEE_DEVICE_ID=your-textbee-device-id
TEXTBEE_SIM_SLOT=
```

| Setting | What to put there |
|---|---|
| `SECRET_KEY` | Any long random text. Django uses it to protect the website. |
| `DEBUG` | `True` while testing on your own computer. |
| `TEXTBEE_API_KEY` | Your TextBee access key. It works like a password: keep it private. |
| `TEXTBEE_DEVICE_ID` | The ID of your connected phone, shown in the TextBee dashboard. |
| `TEXTBEE_SIM_SLOT` | Only for phones with two SIM cards: `0` sends from SIM 1, `1` sends from SIM 2. Leave empty to use the phone's default SIM. |

Write each line as `NAME=value`, with no spaces around `=`, no quotes and no `< >`.

The `.env` file stays on your computer and is never uploaded to GitHub, because the
project's `.gitignore` file excludes it. If the TextBee key is missing, the website still
opens, and it tells you "TextBee is not configured" when you try to send.

**5. Create the database**

```powershell
python manage.py migrate
```

**6. Optional: create an admin account** to use the admin page

```powershell
python manage.py createsuperuser
```

## Connecting the SMS Service (TextBee)

1. Create a free account at https://textbee.dev and confirm your email.
2. On the Android phone that will send the messages, install the TextBee app using
   **Download APK** in the TextBee dashboard. Allow it to send SMS.
3. Connect the phone to your account by signing in inside the app, or with **Add device**
   in the dashboard. The dashboard should then show 1 device.
4. Choose the **Free** plan.
5. In the dashboard, click **New API key** and copy the key. Copy the device ID from the
   list of devices.
6. Put both values in your `.env` file (step 4 above).
7. If the phone has two SIM cards, set `TEXTBEE_SIM_SLOT` to the SIM that has load.
   Otherwise the phone may use the wrong SIM and the message fails.

Keep in mind:

- Each message is sent from the phone's SIM card, so the SIM needs load or a text promo.
- The phone must stay on and connected to the internet, with the TextBee app allowed to run.
- Never show the API key in code, screenshots or the demo video.
- Only send test messages to people who agreed to receive them.

## Running the App

In the terminal, inside the project folder, with the virtual environment active:

```powershell
python manage.py runserver
```

Then open these addresses in a web browser:

- http://127.0.0.1:8000/ to send an SMS
- http://127.0.0.1:8000/history/ to see past messages
- http://127.0.0.1:8000/admin/ for the admin page

To stop the website, press `Ctrl+C` in the terminal. If you change the `.env` file, stop
the website and start it again so it reads the new values.

## Testing: How We Tested and Results

### Automated tests

The project includes 21 automated tests. They replace TextBee with fake answers, so no
real SMS is sent and no load is used. They check the form's input rules, every error
message, the success message, and that the website never claims a message was delivered.

To run them:

```powershell
python manage.py test
```

**Result (2026-12-19): all 21 tests passed.**

### Test cases from the assignment

We also checked each case through the actual web pages, with TextBee replaced by fake
answers.

| Test case | What should happen | Result |
|---|---|---|
| Valid phone number and message | The message is sent to TextBee and the result is shown | Passed |
| Empty phone number | Not sent; shows "Enter the recipient phone number." | Passed |
| Empty message, or only spaces | Not sent; shows "Enter a message to send." | Passed |
| Wrong number format, e.g. `09171234567` | Not sent; explains the international format; keeps what you typed | Passed |
| Message over 1600 characters | Not sent; shows "The message is too long" | Passed |
| TextBee key missing | Shows "TextBee is not configured..."; nothing is sent; saved as Failed | Passed |
| TextBee key wrong | Shows "TextBee rejected the API key."; the key itself is never shown | Passed |
| Phone not found | Shows "The TextBee device was not found..." | Passed |
| Phone offline or number rejected | Shows "TextBee could not send the message..." | Passed |
| Free message limit used up | Shows "The TextBee daily or monthly message limit has been reached." | Passed |
| No internet connection | Shows "TextBee could not be reached..."; keeps the typed message | Passed |
| Message accepted | Shows "Message to ... was submitted."; saved as Submitted; never says "delivered" | Passed |
| Form sent without its security token | Refused | Passed |
| History page | Lists every attempt, newest first, with status and reason | Passed |

### Real SMS test

On 2026-12-19 we sent real messages through TextBee from our Android phone to a group
member's phone:

- The first attempts failed because the dual-SIM phone sent from SIM 1, which is not the
  SIM we use for sending. We added the `TEXTBEE_SIM_SLOT` setting to choose the SIM.
- After setting it to SIM 2, TextBee reported both test messages as **sent** by the phone.

## Known Limitations

- **"Submitted" is not proof of delivery.** The website records that TextBee accepted the
  message. If the phone later fails to send it, the History page still shows Submitted.
- **Sending depends on the Android phone.** It must be on, online, with the TextBee app
  running, and its SIM must have load. Each SMS is charged to that SIM.
- **Free plan limits:** TextBee's free plan allows 50 messages a day and 300 a month.
- **One recipient per message.** There is no bulk sending, scheduling or reading of replies.
- **No login.** Anyone who can open the website can send messages and see the history.
- **The history is one long page,** with no page numbers or search.
- **The character counter is an estimate.** It needs JavaScript to work, and it counts an
  emoji as 2 characters while the website counts it as 1. The website always does its own
  final check.
- **For local use only.** The website is set up to run on your own computer, not on a
  public web server.
