"""
MailMate - AI Email Assistant
Smart email management with AI-powered drafting, summarization, and organization.
"""
import os
import uuid
from datetime import datetime, timedelta
from typing import Optional
from enum import Enum
from pydantic import BaseModel, Field, EmailStr
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

app = FastAPI(title="MailMate", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class EmailAddress(BaseModel):
    address: str
    name: Optional[str] = None


class Email(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    subject: str
    sender: EmailAddress
    recipients: list[EmailAddress]
    body: str
    snippet: str = ""
    is_read: bool = False
    is_starred: bool = False
    is_draft: bool = False
    labels: list[str] = []
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())
    read_at: Optional[str] = None


class DraftRequest(BaseModel):
    to: list[str]
    subject: str
    body: str = ""


class ReplyContext(BaseModel):
    original_email: Email
    reply_text: str = ""
    reply_all: bool = False


class EmailFilter(BaseModel):
    label: Optional[str] = None
    unread_only: bool = False
    starred_only: bool = False
    from_address: Optional[str] = None
    to_address: Optional[str] = None
    search_query: Optional[str] = None


class EmailAssistant:
    """AI-powered email assistant for drafting and organization."""
    
    def __init__(self):
        self.emails: dict[str, Email] = {}
        self.labels = ["inbox", "sent", "drafts", "spam", "archive", "work", "personal", "important"]
        self._init_sample_data()
    
    def _init_sample_data(self):
        """Initialize with sample emails."""
        sample_emails = [
            Email(
                id="email_1",
                subject="Q4 Planning Meeting",
                sender=EmailAddress(address="alice@company.com", name="Alice"),
                recipients=[EmailAddress(address="me@example.com", name="Me")],
                body="Hi,\n\nLet's schedule the Q4 planning meeting for next week. Please let me know your availability.\n\nBest,\nAlice",
                snippet="Let's schedule the Q4 planning meeting...",
                is_read=True,
                labels=["inbox", "work"]
            ),
            Email(
                id="email_2",
                subject="Project Update Required",
                sender=EmailAddress(address="bob@client.com", name="Bob"),
                recipients=[EmailAddress(address="me@example.com", name="Me")],
                body="Hi,\n\nWe need the project status update by Friday. Can you send over the latest progress report?\n\nThanks,\nBob",
                snippet="We need the project status update by Friday...",
                is_read=False,
                labels=["inbox", "work", "important"]
            ),
            Email(
                id="email_3",
                subject=" Weekend Plans",
                sender=EmailAddress(address="friend@mail.com", name="Friend"),
                recipients=[EmailAddress(address="me@example.com", name="Me")],
                body="Hey!\n\nStill on for dinner Saturday? Let me know if 7pm works.\n\nSee you!",
                snippet="Still on for dinner Saturday?...",
                is_read=True,
                labels=["inbox", "personal"]
            )
        ]
        
        for email in sample_emails:
            self.emails[email.id] = email
    
    def get_inbox(self, unread_only: bool = False) -> list[Email]:
        emails = [e for e in self.emails.values() if "inbox" in e.labels and not e.is_draft]
        if unread_only:
            emails = [e for e in emails if not e.is_read]
        return sorted(emails, key=lambda x: x.created_at, reverse=True)
    
    def get_sent(self) -> list[Email]:
        return sorted(
            [e for e in self.emails.values() if "sent" in e.labels],
            key=lambda x: x.created_at, reverse=True
        )
    
    def get_drafts(self) -> list[Email]:
        return sorted(
            [e for e in self.emails.values() if e.is_draft],
            key=lambda x: x.created_at, reverse=True
        )
    
    def get_by_label(self, label: str) -> list[Email]:
        return sorted(
            [e for e in self.emails.values() if label in e.labels],
            key=lambda x: x.created_at, reverse=True
        )
    
    def get_starred(self) -> list[Email]:
        return sorted(
            [e for e in self.emails.values() if e.is_starred],
            key=lambda x: x.created_at, reverse=True
        )
    
    def search(self, query: str) -> list[Email]:
        query_lower = query.lower()
        results = []
        for email in self.emails.values():
            if (query_lower in email.subject.lower() or 
                query_lower in email.body.lower() or
                query_lower in email.sender.address.lower() or
                query_lower in email.sender.name.lower()):
                results.append(email)
        return sorted(results, key=lambda x: x.created_at, reverse=True)
    
    def send_email(self, email: Email) -> Email:
        email.labels = [l for l in email.labels if l != "drafts"]
        if "sent" not in email.labels:
            email.labels.append("sent")
        email.is_draft = False
        email.labels = [l for l in email.labels if l != "inbox"]
        self.emails[email.id] = email
        return email
    
    def save_draft(self, email: Email) -> Email:
        email.is_draft = True
        email.labels = ["drafts"]
        self.emails[email.id] = email
        return email
    
    def mark_read(self, email_id: str) -> Email:
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        email.is_read = True
        email.read_at = datetime.utcnow().isoformat()
        return email
    
    def toggle_star(self, email_id: str) -> Email:
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        email.is_starred = not email.is_starred
        return email
    
    def add_label(self, email_id: str, label: str) -> Email:
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        if label not in email.labels:
            email.labels.append(label)
        return email
    
    def remove_label(self, email_id: str, label: str) -> Email:
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        email.labels = [l for l in email.labels if l != label]
        return email
    
    def delete_email(self, email_id: str) -> bool:
        if email_id not in self.emails:
            return False
        del self.emails[email_id]
        return True
    
    def archive_email(self, email_id: str) -> Email:
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        email.labels = [l for l in email.labels if l != "inbox"]
        if "archive" not in email.labels:
            email.labels.append("archive")
        return email
    
    def draft_reply(self, original: Email, text: str, reply_all: bool = False) -> Email:
        """Generate a reply email draft."""
        reply_body = f"On {original.created_at[:10]}, {original.sender.name} wrote:\n\n> {original.body.replace(chr(10), chr(10) + '> ')}\n\n{text}"
        
        recipients = [original.sender]
        if reply_all:
            recipients = [original.sender] + [r for r in original.recipients if r.address != "me@example.com"]
        
        return Email(
            sender=EmailAddress(address="me@example.com", name="Me"),
            recipients=recipients,
            subject=f"Re: {original.subject}" if not original.subject.startswith("Re:") else original.subject,
            body=reply_body,
            is_draft=True
        )
    
    def summarize_email(self, email_id: str) -> str:
        """Generate a summary of an email."""
        email = self.emails.get(email_id)
        if not email:
            raise ValueError("Email not found")
        
        word_count = len(email.body.split())
        lines = email.body.split("\n")[:3]
        preview = " ".join(lines)
        
        return f"From: {email.sender.name}\nSubject: {email.subject}\nPreview: {preview}...\nWord count: {word_count}"


# Global email assistant instance
assistant = EmailAssistant()


@app.get("/")
async def root():
    return {"message": "MailMate API", "version": "1.0.0"}


@app.get("/health")
async def health():
    total = len(assistant.emails)
    unread = len([e for e in assistant.emails.values() if not e.is_read and "inbox" in e.labels])
    return {
        "status": "healthy",
        "total_emails": total,
        "unread": unread
    }


# Email endpoints
@app.get("/emails/inbox", response_model=list[Email])
async def get_inbox(unread_only: bool = False):
    return assistant.get_inbox(unread_only)


@app.get("/emails/sent", response_model=list[Email])
async def get_sent():
    return assistant.get_sent()


@app.get("/emails/drafts", response_model=list[Email])
async def get_drafts():
    return assistant.get_drafts()


@app.get("/emails/starred", response_model=list[Email])
async def get_starred():
    return assistant.get_starred()


@app.get("/emails/label/{label}", response_model=list[Email])
async def get_by_label(label: str):
    return assistant.get_by_label(label)


@app.get("/emails/search", response_model=list[Email])
async def search_emails(q: str = Query(..., min_length=1)):
    return assistant.search(q)


@app.get("/emails/{email_id}", response_model=Email)
async def get_email(email_id: str):
    email = assistant.emails.get(email_id)
    if not email:
        raise HTTPException(status_code=404, detail="Email not found")
    return email


@app.post("/emails/send", response_model=Email)
async def send_email(email: Email):
    return assistant.send_email(email)


@app.post("/emails/draft", response_model=Email)
async def save_draft(email: Email):
    return assistant.save_draft(email)


@app.post("/emails/{email_id}/read")
async def mark_read(email_id: str):
    try:
        return assistant.mark_read(email_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/emails/{email_id}/star")
async def toggle_star(email_id: str):
    try:
        return assistant.toggle_star(email_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.post("/emails/{email_id}/archive")
async def archive_email(email_id: str):
    try:
        return assistant.archive_email(email_id)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/emails/{email_id}")
async def delete_email(email_id: str):
    if not assistant.delete_email(email_id):
        raise HTTPException(status_code=404, detail="Email not found")
    return {"message": "Email deleted"}


# Labels endpoints
@app.get("/labels")
async def get_labels():
    return assistant.labels


@app.post("/emails/{email_id}/labels/{label}")
async def add_label(email_id: str, label: str):
    try:
        return assistant.add_label(email_id, label)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@app.delete("/emails/{email_id}/labels/{label}")
async def remove_label(email_id: str, label: str):
    try:
        return assistant.remove_label(email_id, label)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


# AI Assistant endpoints
@app.post("/assistant/reply")
async def draft_reply(context: ReplyContext):
    reply = assistant.draft_reply(context.original_email, context.reply_text, context.reply_all)
    return assistant.save_draft(reply)


@app.get("/emails/{email_id}/summary")
async def summarize_email(email_id: str):
    try:
        summary = assistant.summarize_email(email_id)
        return {"summary": summary}
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


if __name__ == "__main__":
    port = int(os.getenv("PORT", 8004))
    uvicorn.run(app, host="0.0.0.0", port=port)
