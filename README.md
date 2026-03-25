# 📦 Telegram Shipment Tracking Agent (v3.0)

An automated Python agent that monitors your Gmail inbox for shipping emails, extracts tracking numbers using regex, and delivers real-time clickable tracking alerts directly to Telegram.

---

## Features

- **Gmail OAuth2 Authentication** — secure, token-cached access via the Gmail API
- **Deep Email Body Parsing** — recursively decodes multipart MIME payloads (`text/plain` preferred, `text/html` fallback)
- **Regex Tracking Extraction** — detects Royal Mail (`AB123456789GB`) and generic numeric formats (10–22 digits)
- **Duplicate Prevention** — persists processed message IDs in `processed_ids.json` so alerts are never sent twice
- **Clickable Tracking Links** — sends formatted Telegram HTML messages with a direct Royal Mail tracking URL
- **Cron-ready** — designed to run on a schedule with zero manual intervention

---

## Tech Stack

| Layer | Library |
| --- | --- |
| Gmail API | `google-api-python-client` `google-auth-oauthlib` `google-auth-httplib2` |
| Telegram Bot | `python-telegram-bot` |
| Env Config | `python-dotenv` |
| Language | Python 3.13 |

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/telegram-shipment-tracking-agent.git
cd telegram-shipment-tracking-agent
```

### 2. Create and activate a virtual environment

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_CHAT_ID=your_telegram_chat_id_here
```

### 5. Add Google API credentials

- Go to the [Google Cloud Console](https://console.cloud.google.com/)
- Create a project, enable the **Gmail API**, and create an **OAuth 2.0 Client ID** (Desktop app)
- Download the credentials and save as `credentials.json` in the project root

### 6. Authenticate Gmail (first run only)

```bash
python gmail_auth.py
```

This opens your browser for OAuth consent and saves a `token.json` for future runs.

### 7. Run the agent

```bash
python main.py
```

### 8. Automate with cron

To poll every 15 minutes, add this to your crontab (`crontab -e`):

```cron
*/15 * * * * /path/to/your/project/venv/bin/python /path/to/your/project/main.py >> /path/to/your/project/automation.log 2>&1
```

*Note: You must replace `/path/to/your/project/` with the absolute path to your local repository folder (e.g., `/Users/yourname/projects/...`).*

---

## Project Structure

```text
telegram-shipment-tracking-agent/
├── gmail_auth.py          # Gmail OAuth2 authentication, token management
├── gmail_parser.py        # Email fetching, body decoding, tracking number extraction
├── main.py                # Orchestrator: connects Gmail → tracking logic → Telegram
├── credentials.json       # Google OAuth client secrets (not committed)
├── token.json             # Cached Gmail access token (not committed)
├── processed_ids.json     # State file: tracks already-sent email IDs
├── .env                   # Telegram secrets (not committed)
├── .gitignore             # Excludes all sensitive files from version control
└── requirements.txt       # Python dependencies
```

---

## Security

Sensitive files are excluded from version control via `.gitignore`:

```text
.env
token.json
credentials.json
processed_ids.json
venv/
```

- **`.env`** — contains Telegram bot token and chat ID
- **`credentials.json`** — Google OAuth client secrets; never share or commit this file
- **`token.json`** — auto-generated Gmail access/refresh token; treat it like a password

---

## How It Works

```text
  credentials.json
        │
        ▼
  gmail_auth.py  ──► token.json (cached)
        │
        ▼
  gmail_parser.py ──► Gmail API (full message fetch)
        │                └── recursive MIME body decode
        │                └── regex tracking number extraction
        ▼
  main.py         ──► processed_ids.json (dedup check)
        │
        ▼
  Telegram Bot    ──► 📦 Alert with clickable Royal Mail link
```
