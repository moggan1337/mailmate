# MailMate - Claude Code Instructions

## Project Overview
MailMate is an AI-powered email assistant with drafting, summarization, and organization features.

## Architecture
- FastAPI application with in-memory email storage
- EmailAssistant class manages all email operations
- Sample emails auto-initialized on startup
- RESTful endpoints for all email operations

## Key Files
- `src/main.py` - Application with all endpoints
- `requirements.txt` - Dependencies

## Commands
```bash
# Run server on port 8004
python -m uvicorn src.main:app --reload --port 8004
```

## Data Model
- **Email**: id, subject, sender (EmailAddress), recipients (list), body, snippet, is_read, is_starred, is_draft, labels, timestamps
- **EmailAddress**: address, name (optional)

## Default Labels
inbox, sent, drafts, spam, archive, work, personal, important

## Features
- Full CRUD for emails
- Label management (add/remove labels)
- Star/unstar emails
- Archive processed emails
- Search across all email fields
- AI reply drafting (quote original + reply text)
- Email summarization
