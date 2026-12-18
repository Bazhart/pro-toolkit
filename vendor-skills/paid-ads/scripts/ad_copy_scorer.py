#!/usr/bin/env python3
"""Score ad copy against platform character limits and conversion best practices.

Usage:
    python ad_copy_scorer.py --headline "..." --description "..." --platform google
    python ad_copy_scorer.py --file ads.json [--json]

ads.json format:
    [{"headline": "...", "description": "...", "platform": "google"}, ...]
"""
import argparse
import json
import re
import sys

# Approximate, commonly-cited character limits per platform.
PLATFORM_LIMITS = {
    "google": {"headline": 30, "description": 90},
    "meta": {"headline": 40, "description": 125},
    "linkedin": {"headline": 70, "description": 150},
    "twitter": {"headline": 50, "description": 280},
    "tiktok": {"headline": 20, "description": 100},
    "reddit": {"headline": 60, "description": 150},
}

CTA_VERBS = [
    "get", "start", "try", "book", "download", "join", "shop", "buy",
    "sign up", "signup", "learn", "discover", "see", "watch", "claim",
    "request", "schedule", "subscribe", "unlock", "explore", "compare",
]

URGENCY_WORDS = [
    "today", "now", "limited", "ends", "last chance", "only", "hurry",
    "deadline", "this week", "before", "final",
]

RISKY_CLAIM_WORDS = [
    "guaranteed", "guarantee", "#1", "best", "cure", "miracle",
    "risk-free", "100%", "instantly",
]

HAS_NUMBER_RE = re.compile(r"\d")


def score_single_ad(headline, description, platform):
    platform = (platform or "google").lower()
    limits = PLATFORM_LIMITS.get(platform, PLATFORM_LIMITS["google"])
    text = f"{headline or ''} {description or ''}".strip()
    text_lower = text.lower()

    breakdown = {}
    warnings = []

    # Length compliance (30 pts)
    length_points = 0
    if headline is not None:
        if len(headline) <= limits["headline"]:
            length_points += 15
        else:
            warnings.append(
                f"Headline is {len(headline)} chars, over the {platform} limit of {limits['headline']}."
            )
    if description is not None:
        if len(description) <= limits["description"]:
            length_points += 15
        else:
            warnings.append(
                f"Description is {len(description)} chars, over the {platform} limit of {limits['description']}."
            )
    breakdown["length_compliance"] = length_points

    # Contains a number or stat (15 pts)
    has_number = bool(HAS_NUMBER_RE.search(text))
    breakdown["has_number_or_stat"] = 15 if has_number else 0
    if not has_number:
        warnings.append("No number/stat found — specific numbers tend to lift CTR.")

    # Strong CTA verb (15 pts)
    has_cta = any(v in text_lower for v in CTA_VERBS)
    breakdown["has_cta_verb"] = 15 if has_cta else 0
    if not has_cta:
        warnings.append("No clear call-to-action verb detected (e.g. Get, Try, Book).")

    # Urgency/specificity (10 pts)
    has_urgency = any(w in text_lower for w in URGENCY_WORDS)
    breakdown["has_urgency"] = 10 if has_urgency else 0

    # ALL CAPS overuse (10 pts) — penalize words fully in caps (len > 2) beyond 1
    caps_words = [w for w in re.findall(r"[A-Za-z']+", text) if len(w) > 2 and w.isupper()]
    breakdown["avoids_caps_abuse"] = 10 if len(caps_words) <= 1 else 0
    if len(caps_words) > 1:
        warnings.append(f"Excessive ALL CAPS words ({len(caps_words)}) — several platforms flag this.")

    # Excessive punctuation (10 pts)
    excess_punct = bool(re.search(r"[!?]{2,}", text))
    breakdown["avoids_excess_punctuation"] = 0 if excess_punct else 10
    if excess_punct:
        warnings.append("Repeated ! or ? detected — often rejected by ad review.")

    # Readability: average word length under ~8 chars (10 pts)
    words = re.findall(r"[A-Za-z']+", text)
    avg_len = sum(len(w) for w in words) / len(words) if words else 0
    breakdown["readability"] = 10 if avg_len <= 8 else 5
    if avg_len > 8:
        warnings.append("Long average word length — consider simpler, punchier wording.")

    score = sum(breakdown.values())

    # Compliance flags (informational, not scored) for regulated/risky claims.
    flagged_claims = sorted({w for w in RISKY_CLAIM_WORDS if w in text_lower})
    if flagged_claims:
        warnings.append(
            "Contains claim language that platforms often require substantiation for: "
            + ", ".join(flagged_claims)
        )

    return {
        "platform": platform,
        "headline": headline,
        "description": description,
        "score": score,
        "breakdown": breakdown,
        "warnings": warnings,
    }


def render_human(result):
    lines = []
    lines.append(f"Platform: {result['platform']}")
    if result["headline"] is not None:
        lines.append(f"Headline ({len(result['headline'])} chars): {result['headline']}")
    if result["description"] is not None:
        lines.append(f"Description ({len(result['description'])} chars): {result['description']}")
    lines.append(f"Score: {result['score']}/100")
    lines.append("Breakdown:")
    for k, v in result["breakdown"].items():
        lines.append(f"  - {k}: {v}")
    if result["warnings"]:
        lines.append("Warnings:")
        for w in result["warnings"]:
            lines.append(f"  ! {w}")
    else:
        lines.append("No warnings.")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--headline", help="Ad headline text")
    parser.add_argument("--description", help="Ad description/body text")
    parser.add_argument("--platform", default="google",
                         choices=sorted(PLATFORM_LIMITS.keys()),
                         help="Target ad platform")
    parser.add_argument("--file", help="Path to a JSON file with a list of ads")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            ads = json.load(f)
        results = [
            score_single_ad(ad.get("headline"), ad.get("description"), ad.get("platform", "google"))
            for ad in ads
        ]
    elif args.headline or args.description:
        results = [score_single_ad(args.headline, args.description, args.platform)]
    else:
        parser.error("Provide --headline/--description or --file")
        return

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n\n".join(render_human(r) for r in results))


if __name__ == "__main__":
    sys.exit(main())
