"""Pick the right adapter for each kind of data, from the [adapters] section of the config.

    [adapters]
    usage = "csv"        -> adapters/csv_usage.py
    crm = "hubspot"      -> adapters/hubspot.py

To add a tool: write the adapter file, then add one line to REGISTRY below.
"""

from __future__ import annotations

import importlib

# kind -> choice in the config -> (module, class)
REGISTRY = {
    "usage": {
        "csv": ("adapters.csv_usage", "CsvUsageSource"),
        "mixpanel_posthog": ("adapters.mixpanel_posthog", "MixpanelPostHogUsageSource"),
    },
    "directory": {
        "csv": ("adapters.csv_directory", "CsvDirectorySource"),
        "hubspot": ("adapters.hubspot", "HubSpotDirectorySource"),
    },
    "crm": {
        "csv": ("adapters.csv_crm", "CsvCrmSource"),
        "hubspot": ("adapters.hubspot", "HubSpotCrmSource"),
        "salesforce": ("adapters.salesforce", "SalesforceCrmSource"),
    },
    "feedback": {
        "csv": ("adapters.csv_feedback", "CsvFeedbackSource"),
    },
    "email": {
        "csv": ("adapters.csv_email", "OutboxEmailSender"),
        "smtp": ("adapters.smtp", "SmtpEmailSender"),
        "brevo": ("adapters.brevo", "BrevoEmailSender"),
        "mailchimp": ("adapters.mailchimp", "MailchimpEmailSender"),
    },
}


def get_adapter(kind: str, cfg: dict, **kwargs):
    """Build the adapter chosen in the config for `kind` (usage, directory, crm, feedback, email)."""
    choice = cfg["adapters"].get(kind, "csv")
    options = REGISTRY.get(kind, {})
    if choice not in options:
        raise ValueError(f"[adapters] {kind} = '{choice}' is unknown. Choices: {', '.join(sorted(options))}")
    module_name, class_name = options[choice]
    cls = getattr(importlib.import_module(module_name), class_name)
    return cls(cfg, **kwargs)
