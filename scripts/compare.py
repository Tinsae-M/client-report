#!/usr/bin/env python3
"""Compare this month's marketing numbers with last month's and with targets.

Usage:
    python3 scripts/compare.py metrics.csv

The CSV needs these columns:
    channel, metric, unit, last_month, this_month, target, better

unit is one of: count, percent, currency
target is optional. Leave it empty if there is none.
better is "up" (higher is better, the default) or "down" (lower is
better, for example cost per click or spend against a budget).

The script prints a markdown table and a list of flags. It only does
arithmetic. It never guesses a missing number.
"""

import csv
import sys

BIG_SWING = 50.0   # percent change that gets flagged as a big swing
SMALL_BASE = 100   # counts below this are flagged as a small sample


def number(value):
    value = (value or "").strip().replace(",", "").replace("$", "").replace("%", "")
    if value == "":
        return None
    try:
        return float(value)
    except ValueError:
        return "bad"


def gap(value, unit):
    return f"{value:.1f} pts" if unit == "percent" else show(value, unit)


def show(value, unit):
    if value is None:
        return "missing"
    if unit == "percent":
        return f"{value:.1f}%"
    if unit == "currency":
        return f"${value:,.2f}"
    return f"{value:,.0f}"


def main(path):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    needed = {"channel", "metric", "unit", "last_month", "this_month"}
    if not rows or not needed.issubset(rows[0].keys()):
        sys.exit("The CSV needs these columns: channel, metric, unit, last_month, this_month (target and better are optional)")

    table = ["| Channel | Metric | Last month | This month | Change | Target | vs target |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    flags = []

    for r in rows:
        channel, metric = r["channel"].strip(), r["metric"].strip()
        unit = r["unit"].strip().lower() or "count"
        lower_is_better = (r.get("better") or "").strip().lower() == "down"
        name = f"{channel} {metric}"
        last, now, target = number(r["last_month"]), number(r["this_month"]), number(r.get("target"))

        if "bad" in (last, now, target):
            flags.append(f"{name}: a value is not a number. Fix it in the CSV.")
            continue

        if last is None or now is None:
            change = "n/a"
            flags.append(f"{name}: a month is missing, so there is no comparison.")
        elif unit == "percent":
            diff = now - last
            change = f"{diff:+.1f} pts"
        elif last == 0:
            change = "new" if now else "0"
        else:
            pct = (now - last) / last * 100
            change = f"{pct:+.1f}%"
            if abs(pct) >= BIG_SWING:
                flags.append(f"{name}: changed {pct:+.1f}%. Check the data before explaining it.")

        if unit == "count" and now is not None and 0 < now < SMALL_BASE:
            flags.append(f"{name}: only {now:,.0f} this month. Too small to read much into.")

        if target is None:
            vs = ""
        elif now is None:
            vs = "n/a"
        else:
            met = now <= target if lower_is_better else now >= target
            vs = "met" if met else f"missed by {gap(abs(target - now), unit)}"
            if not met:
                flags.append(f"{name}: missed target ({show(now, unit)} vs {show(target, unit)}).")

        table.append(f"| {channel} | {metric} | {show(last, unit)} | {show(now, unit)} | "
                     f"{change} | {show(target, unit) if target is not None else ''} | {vs} |")

    print("\n".join(table))
    print("\n**Flags**\n")
    print("\n".join(f"- {x}" for x in flags) if flags else "- None")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python3 scripts/compare.py metrics.csv")
    main(sys.argv[1])
