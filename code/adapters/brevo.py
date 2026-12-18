"""Brevo (ex-Sendinblue): one-to-one transactional emails, and opens.  STUB - not written yet.

TODO, to make it work:
  1. Brevo > SMTP & API > API keys: create a key. Store it: python secrets_store.py set BREVO_API_KEY
  2. Brevo only answers from authorised IP addresses (Security > Authorised IPs):
     add your network's IP, or calls fail with 401.
  3. Fill send(): POST https://api.brevo.com/v3/smtp/email with JSON
       {"sender": {...}, "to": [{"email": draft.to_email, "name": draft.to_name}],
        "subject": draft.subject, "textContent": draft.body, "tags": [draft.variant]}
     header "api-key: <key>". Return SendResult(ok=True, message_id=<messageId from the answer>).
     In dry run, return before the call.
  4. Fill get_opens(): GET https://api.brevo.com/v3/smtp/statistics/events?event=opened&messageId=...
  5. In config.toml: [adapters] email = "brevo".

Docs: https://developers.brevo.com/reference/sendtransacemail
      https://developers.brevo.com/reference/getemaileventreport-1
"""

from __future__ import annotations

from .base import Draft, EmailSender, SendResult


class BrevoEmailSender(EmailSender):
    def __init__(self, cfg: dict, dry_run: bool = True):
        super().__init__(dry_run)
        self.cfg = cfg

    def send(self, draft: Draft) -> SendResult:
        raise NotImplementedError(
            "The Brevo adapter is a stub. Open adapters/brevo.py and follow the TODO list, "
            "or use [adapters] email = \"smtp\" (Brevo also offers an SMTP relay) or \"csv\"."
        )

    def get_opens(self, since=None):
        raise NotImplementedError("Brevo opens are not written yet: see the TODO list in adapters/brevo.py.")
