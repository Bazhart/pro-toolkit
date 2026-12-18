"""The safe default email "sender": it never sends anything.

Each email is written as an .eml file in output/outbox/. You can double-click
one to open it in Outlook / Apple Mail, check it, and send it by hand.
Opens can be imported from data/opens.csv (columns: message_id, email, opened_at)
if your email tool lets you export them.
"""

from __future__ import annotations

from email.message import EmailMessage

from common import path_of

from ._csv import load
from .base import Draft, EmailSender, Open, SendResult


class OutboxEmailSender(EmailSender):
    def __init__(self, cfg: dict, dry_run: bool = True):
        super().__init__(dry_run)
        self.cfg = cfg

    def send(self, draft: Draft) -> SendResult:
        message = EmailMessage()
        message["To"] = f"{draft.to_name} <{draft.to_email}>" if draft.to_name else draft.to_email
        message["Subject"] = draft.subject
        message["X-Toolkit-Draft"] = draft.draft_id
        message.set_content(draft.body)
        outbox = path_of(self.cfg, "output_dir") / "outbox"
        outbox.mkdir(parents=True, exist_ok=True)
        safe = "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in draft.draft_id)
        (outbox / f"{safe}.eml").write_bytes(bytes(message))
        return SendResult(ok=True, message_id=f"outbox-{safe}")

    def get_opens(self, since=None) -> list[Open]:
        rows = load(self.cfg, "opens.csv", {"message_id"}, optional_file=True)
        return [Open(r["message_id"], r.get("email", ""), r.get("opened_at", "")) for r in rows]
