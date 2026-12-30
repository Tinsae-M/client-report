#!/usr/bin/env python3
"""Compare this month's marketing numbers with last month's and with targets.

Usage:
    python3 scripts/compare.py metrics.csv
    python3 scripts/compare.py metrics.csv --currency AED

The CSV needs these columns:
    channel, metric, unit, last_month, this_month, target, better

unit is one of: count, percent, currency
target is optional. Leave it empty if there is none.
better is "up" (higher is better, the default) or "down" (lower is
better, for example cost per click or spend against a budget).

The script only does arithmetic. It never guesses a missing number.
If any row has a problem (a value that isn't a number, an unknown unit
or direction), it stops and lists every problem, so no row is ever
dropped from the report without you knowing.
"""

import argparse
import csv
import math
import sys

BIG_SWING = 50.0   # percent change that gets flagged as a big swing
SMALL_BASE = 100   # counts below this are flagged as a small sample
UNITS = {"count", "percent", "currency"}
DIRECTIONS = {"", "up", "down"}
NEEDED = {"channel", "metric", "unit", "last_month", "this_month"}


def number(value):
    """Return a float, None for empty, or raise ValueError."""
    value = (value or "").strip().replace(",", "").replace("$", "").replace("%", "")
    if value == "":
        return None
    x = float(value)
    if math.isnan(x) or math.isinf(x):
        raise ValueError("not a real number")
    return x


def main():
    p = argparse.ArgumentParser()
    p.add_argument("csv")
    p.add_argument("--currency", default="$", help='currency label, for example "AED", "EUR" or "$" (default)')
    a = p.parse_args()
    cur = a.currency.strip()

    def show(value, unit):
        if value is None:
            return "missing"
        if unit == "percent":
            return f"{value:.1f}%"
        if unit == "currency":
            return f"${value:,.2f}" if cur == "$" else f"{cur} {value:,.2f}"
        return f"{value:,.0f}"

    def gap(value, unit):
        return f"{value:.1f} pts" if unit == "percent" else show(value, unit)

    with open(a.csv, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        fields = {h.strip() for h in (reader.fieldnames or [])}
        rows = list(reader)

    if not NEEDED.issubset(fields):
        sys.exit("The CSV needs these columns: channel, metric, unit, last_month, this_month "
                 "(target and better are optional)")
    if not rows:
        sys.exit("The CSV has no rows.")

    # Check every row first, so nothing is silently skipped.
    problems, parsed = [], []
    for i, r in enumerate(rows, start=2):  # row 1 is the header
        r = {(k or "").strip(): (v or "") for k, v in r.items()}
        name = f"row {i} ({r.get('channel', '').strip()} {r.get('metric', '').strip()})".replace(" ()", "")
        unit = r.get("unit", "").strip().lower()
        better = r.get("better", "").strip().lower()
        if not r.get("channel", "").strip() or not r.get("metric", "").strip():
            problems.append(f"{name}: channel or metric is empty")
        if unit not in UNITS:
            problems.append(f"{name}: unit is \"{r.get('unit', '')}\"; use count, percent or currency")
        if better not in DIRECTIONS:
            problems.append(f"{name}: better is \"{r.get('better', '')}\"; use up, down or leave it empty")
        vals = {}
        for col in ("last_month", "this_month", "target"):
            try:
                vals[col] = number(r.get(col))
            except ValueError:
                problems.append(f"{name}: {col} is \"{r.get(col)}\", which isn't a number")
        parsed.append((r, unit, better, vals))

    if problems:
        print("Stopped: fix these rows in the CSV, then run again. No report was made.\n", file=sys.stderr)
        for x in problems:
            print(f"- {x}", file=sys.stderr)
        sys.exit(1)

    table = ["| Channel | Metric | Last month | This month | Change | Target | vs target |",
             "| --- | --- | --- | --- | --- | --- | --- |"]
    flags = []

    for r, unit, better, vals in parsed:
        channel, metric = r["channel"].strip(), r["metric"].strip()
        name = f"{channel} {metric}"
        last, now, target = vals["last_month"], vals["this_month"], vals.get("target")
        lower_is_better = better == "down"

        if last is None or now is None:
            change = "n/a"
            flags.append(f"{name}: a month is missing, so there is no comparison.")
        elif unit == "percent":
            change = f"{now - last:+.1f} pts"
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
    main()
