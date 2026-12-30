---
name: ebay-price-history
description: Show how the eBay sold price of a product changed in the last 3 years - median per month, quarter or year, with a CSV file and a chart. Use when the user asks if a price goes up or down, what an item sold for last year, when to sell, or what buyers paid with accepted Best Offers. Needs a Barcodes.gg API token.
---

# eBay price history

`scripts/price_history.py` reads eBay sold listings per period through the Barcodes.gg API (Python 3.8 or later, no packages). It needs the environment variable `BARCODES_TOKEN`.
If the variable is not set, tell the user to make a token on https://barcodes.gg (250 test calls for 7 days, no payment method). Do not ask them to paste the token into the chat.

```sh
python scripts/price_history.py "lego 75192" --condition new --min-price 400
python scripts/price_history.py "iphone 15 pro 256gb" --condition used --every month --since 2026-01 --csv history.csv --svg chart.svg
```

## Before you start

- Tell the user the number of calls: 12 for 3 years in quarters, 36 in months. One account has 200 sold searches a day.
- Set `--condition`. A mix of new and used items gives a median that fits neither.
- Set `--min-price` for a product with many parts or accessories. Start at about half of the usual price.
- Choose the eBay site of the user's country with `--site`. The currency is the one of that site.

## When you give the answer

- Name the site, the condition and the date range.
- Do not use a period with the note `few sales` to show a trend. Say that the last period is not finished.
- `newest 500 listings` means that the median covers only the newest part of that period. Use `--every month`.
- One jump is not a trend. A new release, an end of production or the weeks before Christmas can move a price. State a reason only when you have a source for it.
- `--offers` compares accepted Best Offers with fixed prices and auctions. These are different items, so the difference is not a discount rate.
- The prices are before eBay fees, tax and shipping. They do not predict the next price.
