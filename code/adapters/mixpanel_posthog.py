"""Usage from Mixpanel or PostHog (product analytics).  STUB - not written yet.

Both tools can give you "how many times did each user do <core action> each day".
That is all the toolkit needs: one Event(date, account, user_id, count) per user per day.

TODO, Mixpanel:
  1. Create a service account (Organization settings > Service accounts). Store the secret:
     python secrets_store.py set MIXPANEL_SECRET
  2. Fill get_events(): use the Raw Event Export API
       GET https://data.mixpanel.com/api/2.0/export?from_date=...&to_date=...&event=["<core action>"]
     (one JSON line per event), count per user per day, and read the account from an
     event or user property (for example "company_id").
  Docs: https://developer.mixpanel.com/reference/raw-event-export

TODO, PostHog:
  1. Create a personal API key with "query:read". Store it: python secrets_store.py set POSTHOG_API_KEY
  2. Fill get_events(): POST https://<your host>/api/projects/<id>/query with a HogQL query like
       SELECT toDate(timestamp) AS day, person.properties.company AS account, distinct_id, count()
       FROM events WHERE event = '<core action>' GROUP BY day, account, distinct_id
  Docs: https://posthog.com/docs/api/query

Then in config.toml: [adapters] usage = "mixpanel_posthog", and add [adapters.mixpanel_posthog]
settings (which tool, project id, event name) that this file reads from cfg["adapters"].
"""

from __future__ import annotations

from .base import UsageSource


class MixpanelPostHogUsageSource(UsageSource):
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.settings = cfg["adapters"].get("mixpanel_posthog", {})

    def get_events(self):
        raise NotImplementedError(
            "The Mixpanel / PostHog adapter is a stub. Open adapters/mixpanel_posthog.py and follow the "
            "TODO list, or export a daily count per user to data/events.csv and set [adapters] usage = \"csv\"."
        )
