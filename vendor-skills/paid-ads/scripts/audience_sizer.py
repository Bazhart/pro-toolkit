#!/usr/bin/env python3
"""Estimate reachable audience size and recommend a starting budget.

This is a heuristic planning aid, NOT a query against any ad platform API.
Always verify the real number in Ads Manager / Campaign Manager before
finalizing a budget — treat this as a rough order-of-magnitude sanity check.

Usage:
    python audience_sizer.py --platform linkedin --targeting "CMOs at SaaS companies 50-500 employees"
    python audience_sizer.py --file targeting.json [--json]

targeting.json format (single object or list of objects):
    {"platform": "linkedin", "targeting": "CMOs at SaaS companies 50-500 employees"}
"""
import argparse
import json
import re
import sys

# Rough, publicly-cited platform-wide monthly active users used only as an
# order-of-magnitude starting pool. Google Search has no equivalent "audience
# pool" concept (it's query-volume driven), so it's handled separately.
PLATFORM_POOL = {
    "meta": 3_000_000_000,
    "linkedin": 950_000_000,
    "twitter": 500_000_000,
    "tiktok": 1_500_000_000,
    "reddit": 500_000_000,
    "google_display": 2_000_000_000,
}

MINIMUM_BUDGET = {
    "google_search": 1500,
    "google_display": 1000,
    "meta": 1000,
    "linkedin": 2000,
    "twitter": 500,
    "tiktok": 1000,
    "reddit": 500,
}

LINKEDIN_MIN_AUDIENCE = {"awareness": 50_000, "conversion": 20_000}

# Each recognized targeting signal narrows the pool by roughly this factor.
# Narrower/more specific signals (title, company size) narrow more than
# broad ones (industry, interest).
NARROWING_FACTORS = [
    (r"\b(cmo|ceo|cfo|coo|cto|vp|vice president|director|head of|founder|manager)s?\b", 0.03, "seniority/title"),
    (r"\b\d+\s*-\s*\d+\s*employees?\b", 0.15, "company size range"),
    (r"\bsaas\b", 0.2, "industry: SaaS"),
    (r"\b(healthcare|fintech|retail|manufacturing|education|logistics|e-commerce|ecommerce)\b", 0.25, "industry vertical"),
    (r"\b(marketing|engineering|sales|finance|hr|human resources|it|product)\b", 0.3, "job function"),
    (r"\b(18|25|35|45|55)\s*-\s*(24|34|44|54|65)\b", 0.4, "age range"),
    (r"\b(women|men|parents|students)\b", 0.5, "demographic"),
]


def estimate_audience(platform, targeting):
    platform = (platform or "meta").lower()
    targeting_lower = (targeting or "").lower()

    if platform in ("google_search", "google"):
        return {
            "platform": platform,
            "targeting": targeting,
            "note": (
                "Google Search has no fixed audience pool — reach is driven by "
                "keyword search volume. Use Google Keyword Planner to estimate "
                "monthly searches for your target keywords instead."
            ),
            "recommended_min_monthly_budget": MINIMUM_BUDGET["google_search"],
        }

    pool = PLATFORM_POOL.get(platform, PLATFORM_POOL["meta"])
    matched_signals = []
    size = pool
    for pattern, factor, label in NARROWING_FACTORS:
        if re.search(pattern, targeting_lower):
            size *= factor
            matched_signals.append(label)

    if not matched_signals:
        # No recognizable signal — treat as broad/untargeted.
        size *= 0.5
        matched_signals.append("broad targeting (no specific signal detected)")

    low = int(size * 0.4)
    high = int(size * 2.5)

    result = {
        "platform": platform,
        "targeting": targeting,
        "matched_signals": matched_signals,
        "estimated_audience_range": [low, high],
        "recommended_min_monthly_budget": MINIMUM_BUDGET.get(platform, 1000),
        "disclaimer": (
            "Heuristic order-of-magnitude estimate only. Verify actual audience "
            "size in the platform's own ads manager before setting budget."
        ),
    }

    if platform == "linkedin":
        warnings = []
        if high < LINKEDIN_MIN_AUDIENCE["conversion"]:
            warnings.append(
                f"Estimated audience is below LinkedIn's ~{LINKEDIN_MIN_AUDIENCE['conversion']:,} "
                "minimum for conversion campaigns — consider broadening targeting."
            )
        elif high < LINKEDIN_MIN_AUDIENCE["awareness"]:
            warnings.append(
                f"Estimated audience is below LinkedIn's ~{LINKEDIN_MIN_AUDIENCE['awareness']:,} "
                "minimum for awareness campaigns, though it may be fine for conversion."
            )
        if warnings:
            result["warnings"] = warnings

    return result


def render_human(result):
    lines = [f"Platform: {result['platform']}", f"Targeting: {result['targeting']}"]
    if "note" in result:
        lines.append(f"Note: {result['note']}")
    else:
        lines.append(f"Matched signals: {', '.join(result['matched_signals'])}")
        low, high = result["estimated_audience_range"]
        lines.append(f"Estimated audience: {low:,} - {high:,}")
        if "warnings" in result:
            for w in result["warnings"]:
                lines.append(f"Warning: {w}")
        lines.append(f"Disclaimer: {result['disclaimer']}")
    lines.append(f"Recommended min monthly budget: ${result['recommended_min_monthly_budget']:,}")
    return "\n".join(lines)


def run_one(d):
    return estimate_audience(d.get("platform", "meta"), d.get("targeting", ""))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform", default="meta",
                         choices=sorted(set(list(PLATFORM_POOL.keys()) + ["google_search", "google"])),
                         help="Target ad platform")
    parser.add_argument("--targeting", help="Free-text description of the targeting criteria")
    parser.add_argument("--file", help="Path to a JSON file (object or list of objects)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            data = json.load(f)
        rows = data if isinstance(data, list) else [data]
        results = [run_one(row) for row in rows]
    elif args.targeting is not None:
        results = [estimate_audience(args.platform, args.targeting)]
    else:
        parser.error("Provide --targeting (with --platform) or --file")
        return

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n\n".join(render_human(r) for r in results))


if __name__ == "__main__":
    sys.exit(main())
