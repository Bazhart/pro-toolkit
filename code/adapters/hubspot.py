"""HubSpot: accounts (companies) and users (contacts).  STUB - not written yet.

TODO, to make it work (about one hour with the docs):
  1. In HubSpot: Settings > Integrations > Private apps > create one with read access
     to companies and contacts. Copy the token.
  2. Store it: python secrets_store.py set HUBSPOT_TOKEN
  3. Fill get_accounts(): GET https://api.hubapi.com/crm/v3/objects/companies
     (properties=name,hubspot_owner_id,lifecyclestage + your paying field), page with "after".
     Map each company to Account(id, name, owner, status, paying, extra).
  4. Fill get_users(): GET https://api.hubapi.com/crm/v3/objects/contacts, with the
     association to their company as the account.
  5. In config.toml: [adapters] crm = "hubspot" (and directory = "hubspot" if wanted).

Docs: https://developers.hubspot.com/docs/api/crm/companies
      https://developers.hubspot.com/docs/api/crm/contacts
      https://developers.hubspot.com/docs/api/private-apps
Use urllib.request (built in) like adapters/smtp.py uses smtplib: no extra package needed.
"""

from __future__ import annotations

from .base import CrmSource, DirectorySource

_HELP = ("The HubSpot adapter is a stub. Open adapters/hubspot.py and follow the TODO list, "
         "or keep using the CSV export: [adapters] crm = \"csv\" with data/accounts.csv.")


class HubSpotCrmSource(CrmSource):
    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_accounts(self):
        raise NotImplementedError(_HELP)


class HubSpotDirectorySource(DirectorySource):
    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_users(self):
        raise NotImplementedError(_HELP.replace("crm", "directory").replace("accounts.csv", "users.csv"))
