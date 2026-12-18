"""Mailchimp Transactional (Mandrill): one-to-one emails, and opens.  STUB - not written yet.

Note: normal Mailchimp sends campaigns to lists, not one email per person.
For one-to-one outreach you need Mailchimp Transactional (a paid add-on).

TODO, to make it work:
  1. Create an API key in Mailchimp Transactional. Store it: python secrets_store.py set MANDRILL_API_KEY
  2. Fill send(): POST https://mandrillapp.com/api/1.0/messages/send with JSON
       {"key": <key>, "message": {"from_email": ..., "to": [{"email": draft.to_email}],
        "subject": draft.subject, "text": draft.body, "tags": [draft.variant]}}
     Return SendResult(ok=True, message_id=<_id from the answer>). In dry run, return before the call.
  3. Fill get_opens(): POST https://mandrillapp.com/api/1.0/messages/search (opens are in the result).
  4. In config.toml: [adapters] email = "mailchimp".

Docs: https://mailchimp.com/developer/transactional/api/messages/send-new-message/
      https://mailchimp.com/developer/transactional/api/messages/list-messages/
"""

from __future__ import annotations

from .base import Draft, EmailSender, SendResult


class MailchimpEmailSender(EmailSender):
    def __init__(self, cfg: dict, dry_run: bool = True):
        super().__init__(dry_run)
        self.cfg = cfg

    def send(self, draft: Draft) -> SendResult:
        raise NotImplementedError(
            "The Mailchimp adapter is a stub. Open adapters/mailchimp.py and follow the TODO list, "
            "or use [adapters] email = \"smtp\" or \"csv\"."
        )

    def get_opens(self, since=None):
        raise NotImplementedError("Mailchimp opens are not written yet: see the TODO list in adapters/mailchimp.py.")
