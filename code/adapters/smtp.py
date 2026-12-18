"""Send emails through any SMTP server (Gmail, Outlook / Microsoft 365, your own server...).

This one WORKS. It is still safe by default: with dry_run = true (in the config
AND unless outreach.py is run with --send), it builds the email and stops there.

Settings (config.toml):
    [adapters]
    email = "smtp"
    [adapters.smtp]
    host = "smtp.example.com"     port = 587     use_tls = true
    username = "you@example.com"  from_address = "you@example.com"  from_name = "Your name"
    password_secret = "SMTP_PASSWORD"   # stored with: python secrets_store.py set SMTP_PASSWORD
    dry_run = true

Gmail and Microsoft 365 usually need an "app password", not your normal password.
SMTP cannot tell you who opened an email: get_opens() returns an empty list.
Docs: https://docs.python.org/3/library/smtplib.html
"""

from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage
from email.utils import make_msgid

from .base import Draft, EmailSender, SendResult


class SmtpEmailSender(EmailSender):
    def __init__(self, cfg: dict, dry_run: bool = True):
        settings = cfg["adapters"].get("smtp", {})
        # Dry run if EITHER the caller or the config asks for it.
        super().__init__(dry_run or bool(settings.get("dry_run", True)))
        self.settings = settings

    def build(self, draft: Draft) -> EmailMessage:
        s = self.settings
        message = EmailMessage()
        sender = s.get("from_address", "")
        message["From"] = f"{s.get('from_name', '')} <{sender}>" if s.get("from_name") else sender
        message["To"] = draft.to_email
        message["Subject"] = draft.subject
        message["Message-ID"] = make_msgid(domain=sender.split("@")[-1] if "@" in sender else None)
        message.set_content(draft.body)
        return message

    def send(self, draft: Draft) -> SendResult:
        message = self.build(draft)
        if self.dry_run:
            return SendResult(ok=True, message_id=f"dry-run-{draft.draft_id}")
        from secrets_store import get_secret  # local import: only needed for a real send

        s = self.settings
        password = get_secret(s.get("password_secret", "SMTP_PASSWORD"))
        if not password:
            return SendResult(ok=False, error="No SMTP password stored. Run: python secrets_store.py set SMTP_PASSWORD")
        try:
            with smtplib.SMTP(s["host"], int(s.get("port", 587)), timeout=30) as server:
                if s.get("use_tls", True):
                    server.starttls(context=ssl.create_default_context())
                server.login(s["username"], password)
                server.send_message(message)
            return SendResult(ok=True, message_id=message["Message-ID"])
        except (smtplib.SMTPException, OSError) as exc:
            return SendResult(ok=False, error=f"{type(exc).__name__}: {exc}")
