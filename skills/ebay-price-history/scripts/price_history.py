#!/usr/bin/env python3
"""eBay sold price history: the median sold price per month, quarter or year, up to 3 years back.

    export BARCODES_TOKEN=...
    python price_history.py "lego 75192" --condition new --min-price 400
    python price_history.py "iphone 15 pro 256gb" --condition used --every month --since 2025-01 --csv history.csv --svg chart.svg
    python price_history.py "rolex 16610" --condition used --offers

Python 3.8 or later. No packages. One period costs one API call.
"""
import argparse
import csv
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://barcodes.gg/api/v2/prices/sold"
MONTHS = {"month": 1, "quarter": 3, "year": 12}
FIELDS = ["period", "from", "to", "median", "average", "min", "max", "currency", "units_sold", "listings_sold", "listings_used", "note"]


def search(token, tries=4, **params):
    """Return the JSON answer of one search. Wait and try again after a 429 or a 503."""
    query = urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    request = urllib.request.Request(f"{API}?{query}", headers={
        "Authorization": f"Bearer {token}", "Accept": "application/json", "User-Agent": "ebay-price-history-api/1"})
    for attempt in range(tries):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            wait = int(error.headers.get("Retry-After") or 5)
            # A long wait is the daily limit of the account. Do not sleep until midnight.
            if error.code not in (429, 503) or wait > 120 or attempt == tries - 1:
                raise SystemExit(f"HTTP {error.code}: {error.read().decode('utf-8', 'replace')[:300]}")
            time.sleep(wait)


def add_months(day, n):
    index = day.year * 12 + day.month - 1 + n
    return dt.date(index // 12, index % 12 + 1, 1)


def periods(every, since, today):
    """Calendar periods from `since` to today: [(name, first day, last day)]. The API goes back 3 years."""
    step = MONTHS[every]
    oldest = today - dt.timedelta(days=1094)
    start = dt.date(since.year, (since.month - 1) // step * step + 1, 1)
    rows = []
    while start <= today:
        end = add_months(start, step) - dt.timedelta(days=1)
        if start >= oldest:  # A period that eBay holds only in part gives a wrong picture. Leave it out.
            name = {"month": f"{start:%Y-%m}", "quarter": f"{start.year} Q{(start.month - 1) // 3 + 1}", "year": str(start.year)}[every]
            rows.append((name, start, min(end, today)))
        start = add_months(start, step)
    return rows


def history(token, every="quarter", since=None, today=None, min_sales=10, **params):
    today = today or dt.datetime.now(dt.timezone.utc).date()
    since = since or today - dt.timedelta(days=1094)
    rows = []
    for name, start, end in periods(every, since, today):
        s = search(token, sold_after=start, sold_before=end, count=10, **params)["summary"]
        notes = []
        if s["sales_used"] < min_sales:
            notes.append("few sales")
        if end == today:
            notes.append("not finished")
        if s["listings_used"] >= 500:  # The API reads the newest 500 listings of a period.
            notes.append("newest 500 listings")
        rows.append({**{k: s.get(k) for k in FIELDS}, "period": name, "from": start, "to": end, "note": ", ".join(notes)})
    return rows


def change(rows):
    """Percent from the first to the last period that has enough sales."""
    good = [r for r in rows if r["median"] and "few sales" not in r["note"]]
    return None if len(good) < 2 else (good[0], good[-1], round((good[-1]["median"] / good[0]["median"] - 1) * 100, 1))


def svg(rows, title):
    """A bar chart without packages. Periods with few sales are light."""
    top = max((r["median"] or 0) for r in rows) or 1
    w, h, bar = 60 + 56 * len(rows), 320, 40
    esc = lambda s: str(s).replace("&", "&amp;").replace("<", "&lt;")
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" font-family="sans-serif" font-size="11">',
           f'<rect width="{w}" height="{h}" fill="#fff"/><text x="30" y="24" font-size="14" fill="#111">{esc(title)}</text>']
    for i, r in enumerate(rows):
        x, size = 30 + i * 56, 210 * (r["median"] or 0) / top
        y = 270 - size
        out.append(f'<rect x="{x}" y="{y:.0f}" width="{bar}" height="{size:.0f}" fill="{"#c9d3e6" if "few" in r["note"] or "not" in r["note"] else "#2f5fb3"}"/>'
                   f'<text x="{x + bar / 2}" y="{y - 5:.0f}" text-anchor="middle" fill="#111">{"" if r["median"] is None else format(r["median"], ".0f")}</text>'
                   f'<text x="{x + bar / 2}" y="288" text-anchor="middle" fill="#444">{esc(r["period"])}</text>')
    return "\n".join(out + ['<text x="30" y="310" fill="#666">Light bar: few sales, or a period that is not finished.</text></svg>'])


def main():
    sys.stdout.reconfigure(errors="replace")
    p = argparse.ArgumentParser(description="eBay sold price history per month, quarter or year.")
    p.add_argument("q", nargs="?", help='keyword; put "-" before a word to leave it out')
    p.add_argument("--barcode", help="UPC or EAN of a sneaker or a streetwear item")
    p.add_argument("--style-code")
    p.add_argument("--every", choices=MONTHS, default="quarter")
    p.add_argument("--since", type=lambda s: dt.date.fromisoformat(s + "-01"), help="first month, YYYY-MM")
    p.add_argument("--min-sales", type=int, default=10, help="mark a period with fewer sales")
    for name in ("site", "condition", "category", "buying-format", "min-price", "max-price", "size"):
        p.add_argument("--" + name)
    p.add_argument("--offers", action="store_true", help="compare accepted Best Offers with the other sales, last 90 days")
    p.add_argument("--csv")
    p.add_argument("--svg")
    a = p.parse_args()
    if sum(map(bool, (a.q, a.barcode, a.style_code))) != 1:
        p.error("send exactly one of: a keyword, --barcode, --style-code")
    token = os.environ.get("BARCODES_TOKEN") or sys.exit("Set BARCODES_TOKEN. Make a token on https://barcodes.gg")
    params = {k: getattr(a, k) for k in ("q", "barcode", "style_code", "site", "condition", "category", "min_price", "max_price", "size")}

    if a.offers:
        for label, kind in (("accepted offers", "best_offer"), ("fixed price", "fixed_price"), ("auctions", "auction")):
            s = search(token, buying_format=kind, count=10, **params)["summary"]
            print(f"{label:16} median {s['median'] if s['median'] is not None else '-':>9} {s['currency'] or ''}  {s['units_sold']} units")
        return

    rows = history(token, a.every, a.since, min_sales=a.min_sales, buying_format=a.buying_format, **params)
    for r in rows:
        print(f"{r['period']:8} {r['median'] if r['median'] is not None else '-':>9} {r['currency'] or '':3} {r['units_sold']:>6} units  {r['note']}")
    trend = change(rows)
    if trend:
        print(f"{trend[0]['period']} to {trend[1]['period']}: {trend[2]:+} %")
    if a.csv:
        with open(a.csv, "w", newline="", encoding="utf-8-sig") as file:
            writer = csv.DictWriter(file, FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    if a.svg:
        with open(a.svg, "w", encoding="utf-8") as file:
            file.write(svg(rows, f"Median eBay sold price: {a.q or a.barcode or a.style_code}"))


if __name__ == "__main__":
    main()
