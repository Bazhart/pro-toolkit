"""The five small "plugs" the toolkit needs. Every tool you will ever use
(a CRM, an email tool, an analytics product...) only has to fill ONE of them.

    UsageSource      -> who did the core action, when, how many times
    DirectorySource  -> the list of users (even those who never used it)
    CrmSource        -> the customer accounts (owner, status, paying or not)
    EmailSender      -> send one email (or pretend to), and read back opens
    FeedbackSource   -> ratings and comments from users

To plug a new tool: copy one csv_*.py file, keep the class shape, and replace
the part that reads the CSV with a call to your tool. The rest of the toolkit
never changes, because it only sees the records below.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import date, datetime
from typing import Iterable


# --------------------------------------------------------------------------- records

@dataclass
class Event:
    """Core actions done by one user on one day (count = how many)."""
    date: date
    account: str          # account id (must match Account.id)
    user_id: str
    user_name: str = ""
    email: str = ""
    count: int = 1
    version: str = ""     # product version, optional


@dataclass
class User:
    id: str
    email: str = ""
    name: str = ""
    account: str = ""     # account id
    role: str = ""
    version: str = ""
    active: bool = True   # False = seat removed / deactivated: ignored everywhere
    created: date | None = None  # when they got access (helps spot "Never Activated")


@dataclass
class Account:
    id: str
    name: str = ""
    owner: str = ""       # the CSM or account manager
    status: str = ""      # e.g. "customer", "trial", "churned"
    paying: bool = False
    # Any other column from the CRM (plan, region, mrr...). Money columns are
    # stripped from the team dashboard by name: see [team_build] in the config.
    extra: dict = field(default_factory=dict)


@dataclass
class Feedback:
    id: str
    date: date
    user_id: str = ""
    account: str = ""
    rating: int | None = None   # 1..rating_max stars, None if no rating
    comment: str = ""
    transcript: str = ""        # optional, kept in a separate table (may be sensitive)
    output: str = ""            # optional, what the product produced


@dataclass
class Draft:
    """One email, ready to read, edit or send."""
    draft_id: str               # stable id: user + week. Used to never send twice.
    user_id: str
    account: str
    to_email: str
    to_name: str
    subject: str
    body: str
    variant: str = "A"


@dataclass
class SendResult:
    ok: bool
    message_id: str = ""
    error: str = ""
    sent_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))


@dataclass
class Open:
    message_id: str
    email: str
    opened_at: str


# --------------------------------------------------------------------------- plugs

class UsageSource(ABC):
    @abstractmethod
    def get_events(self) -> Iterable[Event]:
        """Every core action you can get, oldest first or in any order."""


class DirectorySource(ABC):
    @abstractmethod
    def get_users(self) -> Iterable[User]:
        """Every user who has (or had) access."""


class CrmSource(ABC):
    @abstractmethod
    def get_accounts(self) -> Iterable[Account]:
        """Every customer account."""


class FeedbackSource(ABC):
    @abstractmethod
    def get_feedback(self) -> Iterable[Feedback]:
        """Every rating or comment."""


class EmailSender(ABC):
    def __init__(self, dry_run: bool = True):
        # Dry run is the default everywhere: nothing leaves your computer unless
        # you explicitly ask for it.
        self.dry_run = dry_run

    @abstractmethod
    def send(self, draft: Draft) -> SendResult:
        """Send one email (or, in dry run, only build it). Never raise for one bad
        address: return SendResult(ok=False, error=...) instead."""

    def get_opens(self, since: date | None = None) -> list[Open]:
        """Who opened what. Tools that cannot tell return an empty list."""
        return []
