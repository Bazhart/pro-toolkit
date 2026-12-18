"""Salesforce: customer accounts.  STUB - not written yet.

TODO, to make it work:
  1. Ask your Salesforce admin for a "Connected App" (OAuth client credentials flow)
     with read access to Account, or for an integration user.
  2. Store the secrets: python secrets_store.py set SALESFORCE_CLIENT_ID
                        python secrets_store.py set SALESFORCE_CLIENT_SECRET
  3. Fill get_accounts(): run one SOQL query, for example
       SELECT Id, Name, Owner.Name, Type, <your paying field> FROM Account WHERE ...
     via GET <instance>/services/data/vXX.X/query?q=...  and map each record to
     Account(id, name, owner, status, paying, extra).
  4. Agree with your manager which field means "paying" (contract signed? invoice issued?
     active subscription?) and write it in config [metrics] paying_source_of_truth.
  5. In config.toml: [adapters] crm = "salesforce".

Docs: https://developer.salesforce.com/docs/atlas.en-us.api_rest.meta/api_rest/resources_query.htm
      https://help.salesforce.com/s/articleView?id=sf.connected_app_client_credentials_setup.htm
"""

from __future__ import annotations

from .base import CrmSource


class SalesforceCrmSource(CrmSource):
    def __init__(self, cfg: dict):
        self.cfg = cfg

    def get_accounts(self):
        raise NotImplementedError(
            "The Salesforce adapter is a stub. Open adapters/salesforce.py and follow the TODO list, "
            "or export your accounts to data/accounts.csv and set [adapters] crm = \"csv\"."
        )
