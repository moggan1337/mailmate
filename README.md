# MailMate

AI-powered email assistant for smart drafting, summarization, and organization.

## About

MailMate provides intelligent email management with features like AI-assisted reply drafting, email summarization, smart labeling, and powerful search. Built as a FastAPI application with in-memory storage.

## Features

- **Inbox Management**: View, filter, and organize incoming emails
- **Compose & Send**: Create new emails and save drafts
- **AI Reply Drafting**: Generate context-aware reply drafts
- **Email Summarization**: Quick summaries of email content
- **Smart Labels**: Organize emails with custom labels
- **Star & Archive**: Mark important emails and archive processed ones
- **Full-text Search**: Search across subjects, senders, and body content
- **Sent & Drafts**: Manage outgoing emails and drafts

## Install

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

### Start the server

```bash
python -m uvicorn src.main:app --reload --port 8004
```

### API Examples

#### Get Inbox
```bash
curl http://localhost:8004/emails/inbox
curl "http://localhost:8004/emails/inbox?unread_only=true"
```

#### Get Sent/Drafts/Starred
```bash
curl http://localhost:8004/emails/sent
curl http://localhost:8004/emails/drafts
curl http://localhost:8004/emails/starred
```

#### Search Emails
```bash
curl "http://localhost:8004/emails/search?q=meeting"
```

#### Get Email by ID
```bash
curl http://localhost:8004/emails/<email_id>
```

#### Send Email
```bash
curl -X POST http://localhost:8004/emails/send \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Hello",
    "sender": {"address": "me@example.com", "name": "Me"},
    "recipients": [{"address": "friend@example.com", "name": "Friend"}],
    "body": "Hi! Just wanted to say hello."
  }'
```

#### Save Draft
```bash
curl -X POST http://localhost:8004/emails/draft \
  -H "Content-Type: application/json" \
  -d '{
    "subject": "Draft Email",
    "sender": {"address": "me@example.com"},
    "recipients": [{"address": "test@example.com"}],
    "body": "Work in progress..."
  }'
```

#### Mark as Read / Toggle Star / Archive
```bash
curl -X POST http://localhost:8004/emails/<email_id>/read
curl -X POST http://localhost:8004/emails/<email_id>/star
curl -X POST http://localhost:8004/emails/<email_id>/archive
```

#### Delete Email
```bash
curl -X DELETE http://localhost:8004/emails/<email_id>
```

#### Draft AI Reply
```bash
curl -X POST http://localhost:8004/assistant/reply \
  -H "Content-Type: application/json" \
  -d '{
    "original_email": <email_object>,
    "reply_text": "Thanks for the update!",
    "reply_all": false
  }'
```

#### Get Email Summary
```bash
curl http://localhost:8004/emails/<email_id>/summary
```

### API Documentation

Visit http://localhost:8004/docs for Swagger UI.

## Project Structure

```
mailmate/
├── src/
│   └── main.py          # Email assistant application
├── requirements.txt
├── README.md
└── CLAUDE.md
```
