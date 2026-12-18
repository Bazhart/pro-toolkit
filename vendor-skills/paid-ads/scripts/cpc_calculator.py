#!/usr/bin/env python3
"""Calculate CPC / CPA / ROAS / CVR / CPM from campaign data and compare to benchmarks.

Usage:
    python cpc_calculator.py --spend 5000 --clicks 1200 --conversions 45 --revenue 12000 --platform meta
    python cpc_calculator.py --file campaign.json [--json]

campaign.json format (single object or list of objects):
    {"spend": 5000, "clicks": 1200, "conversions": 45, "revenue": 12000,
     "impressions": 400000, "platform": "meta"}
"""
import argparse
import json
import sys

# Typical CPC ranges by platform, from the Platform Comparison table.
CPC_BENCHMARKS = {
    "google_search": (1, 8),
    "google_display": (0.30, 1.50),
    "meta": (0.50, 3.00),
    "linkedin": (5, 15),
    "twitter": (0.50, 3.00),
    "tiktok": (0.30, 1.50),
    "reddit": (0.50, 2.00),
}

# Generic conversion-objective benchmarks (B2B SaaS), from Key Metrics by Objective.
CPA_BENCHMARK = (50, 200)
CVR_BENCHMARK = (2, 5)  # percent
ROAS_GOOD_THRESHOLD = 3.0


def verdict(value, low, high):
    if value < low:
        return "below benchmark"
    if value > high:
        return "above benchmark"
    return "within benchmark"


def compute(spend, clicks, conversions, revenue=None, impressions=None, platform="meta"):
    platform = (platform or "meta").lower()
    metrics = {}

    if clicks:
        metrics["cpc"] = round(spend / clicks, 4)
    if conversions:
        metrics["cpa"] = round(spend / conversions, 2)
    if clicks and conversions:
        metrics["cvr_percent"] = round(conversions / clicks * 100, 2)
    if impressions:
        metrics["cpm"] = round(spend / impressions * 1000, 2)
        metrics["ctr_percent"] = round(clicks / impressions * 100, 2) if clicks else None
    if revenue is not None and spend:
        metrics["roas"] = round(revenue / spend, 2)

    benchmarks = {}
    cpc_range = CPC_BENCHMARKS.get(platform)
    if cpc_range and "cpc" in metrics:
        benchmarks["cpc"] = {
            "value": metrics["cpc"],
            "range": cpc_range,
            "verdict": verdict(metrics["cpc"], *cpc_range),
        }
    if "cpa" in metrics:
        benchmarks["cpa"] = {
            "value": metrics["cpa"],
            "range": CPA_BENCHMARK,
            "verdict": verdict(metrics["cpa"], *CPA_BENCHMARK),
        }
    if "cvr_percent" in metrics:
        benchmarks["cvr_percent"] = {
            "value": metrics["cvr_percent"],
            "range": CVR_BENCHMARK,
            "verdict": verdict(metrics["cvr_percent"], *CVR_BENCHMARK),
        }
    if "roas" in metrics:
        benchmarks["roas"] = {
            "value": metrics["roas"],
            "threshold": ROAS_GOOD_THRESHOLD,
            "verdict": "at or above target" if metrics["roas"] >= ROAS_GOOD_THRESHOLD else "below target",
        }

    return {
        "platform": platform,
        "inputs": {
            "spend": spend, "clicks": clicks, "conversions": conversions,
            "revenue": revenue, "impressions": impressions,
        },
        "metrics": metrics,
        "benchmarks": benchmarks,
    }


def render_human(result):
    lines = [f"Platform: {result['platform']}", "Metrics:"]
    for k, v in result["metrics"].items():
        lines.append(f"  - {k}: {v}")
    if result["benchmarks"]:
        lines.append("Benchmark comparison:")
        for k, b in result["benchmarks"].items():
            rng = b.get("range", b.get("threshold"))
            lines.append(f"  - {k}: {b['value']} vs {rng} -> {b['verdict']}")
    return "\n".join(lines)


def run_one(d):
    return compute(
        spend=float(d["spend"]),
        clicks=int(d.get("clicks", 0)) if d.get("clicks") is not None else None,
        conversions=int(d.get("conversions", 0)) if d.get("conversions") is not None else None,
        revenue=float(d["revenue"]) if d.get("revenue") is not None else None,
        impressions=int(d["impressions"]) if d.get("impressions") is not None else None,
        platform=d.get("platform", "meta"),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--spend", type=float, help="Total spend")
    parser.add_argument("--clicks", type=int, help="Total clicks")
    parser.add_argument("--conversions", type=int, help="Total conversions")
    parser.add_argument("--revenue", type=float, help="Total revenue attributed")
    parser.add_argument("--impressions", type=int, help="Total impressions")
    parser.add_argument("--platform", default="meta",
                         choices=sorted(CPC_BENCHMARKS.keys()),
                         help="Platform, for benchmark comparison")
    parser.add_argument("--file", help="Path to a JSON file (object or list of objects)")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.file:
        with open(args.file, "r", encoding="utf-8") as f:
            data = json.load(f)
        rows = data if isinstance(data, list) else [data]
        results = [run_one(row) for row in rows]
    elif args.spend is not None:
        results = [compute(args.spend, args.clicks, args.conversions, args.revenue,
                            args.impressions, args.platform)]
    else:
        parser.error("Provide --spend (with --clicks/--conversions/etc.) or --file")
        return

    if args.json:
        print(json.dumps(results, indent=2))
    else:
        print("\n\n".join(render_human(r) for r in results))


if __name__ == "__main__":
    sys.exit(main())
