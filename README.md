# eBay price history API: sold prices of the last 3 years

## Short answer

To get the price history of a product on eBay, ask for its sold listings between two dates and read the median.
`GET https://barcodes.gg/api/v2/prices/sold` takes `sold_after` and `sold_before`, up to 3 years (1,095 days) back.
The script in this repository does that for each month, quarter or year, and writes a CSV file and a chart.

```sh
curl "https://barcodes.gg/api/v2/prices/sold?q=lego%2075192&condition=new&min_price=400&sold_after=2024-01-01&sold_before=2024-03-31" \
  -H "Authorization: Bearer YOUR_TOKEN" -H "Accept: application/json"
```

The [eBay sold listings API](https://barcodes.gg/ebay-sold-listings-api) is a service of Barcodes.gg. We run it, and this repository is ours. You do not need an eBay developer account.

Other languages: [Español](README.es.md), [Deutsch](README.de.md)

## Example: five products from 2024 to 2026

Median sold price on ebay.com, read on 30 December 2026. The full table with 63 rows is in [data/ebay-price-history-2024-2026.csv](data/ebay-price-history-2024-2026.csv).

| Product | Q1 2024 | Q1 2025 | Q1 2026 | Q4 2026 | Change |
|---|---|---|---|---|---|
| Charizard ex 199, PSA 10 | $335 | $915 | $1,675 | $1,151.25 | +243.7% |
| LEGO 75192, new, from $400 | $710 | $722.52 | $736.67 | $850 | +19.7% |
| Nintendo Switch OLED, used, from $80 | $229 | $208.72 | $179.99 | $184.39 | -19.5% |
| Air Jordan 1 Chicago Lost and Found, new, from $80 | $395 | $349.99 | $290 | $249 | -37.0% |

An iPhone 15 Pro 256 GB, used, went from $592 in October 2025 to $450 in December 2026 (-24.0%).

![Median eBay sold price of a Charizard ex 199 in PSA 10 for each quarter from 2024 to 2026](charts/charizard-ex-199-psa-10.svg)

One day of prices does not show this. The Charizard card had its highest quarter in Q2 2026 ($1,700) and lost a third of that by December.

## Quick start

1. Make an account on [barcodes.gg](https://barcodes.gg/pricing). A new account has 250 test calls for 7 days, without a payment method.
2. Make an API token with the ability "Resale Prices": `export BARCODES_TOKEN=...`
3. Run the script. It needs Python 3.8 or later and no packages.

```sh
python price_history.py "lego 75192" --condition new --min-price 400
python price_history.py "iphone 15 pro 256gb" --condition used --every month --since 2025-10 --csv history.csv --svg chart.svg
```

```text
2026 Q1     736.67 USD    159 units
2026 Q2        700 USD    126 units
2026 Q3     699.99 USD    123 units
2026 Q4        850 USD    457 units  not finished
2024 Q1 to 2026 Q4: +19.7 %
```

| Option | Use |
|---|---|
| `--every` | `month`, `quarter` (default) or `year` |
| `--since` | first month, `YYYY-MM`. Without it: 3 years |
| `--condition`, `--min-price`, `--max-price`, `--category` | leave out parts, boxes and accessories |
| `--site` | `com`, `co.uk`, `de`, `fr`, `it`, `es` and 10 more |
| `--barcode`, `--style-code`, `--size` | a sneaker instead of a keyword |
| `--csv`, `--svg` | write a table or a bar chart |
| `--offers` | compare accepted Best Offers with fixed prices and auctions |

One period costs one API call: 12 calls for 3 years in quarters, 36 calls in months.

### Node.js, one period

```js
const url = new URL("https://barcodes.gg/api/v2/prices/sold");
url.search = new URLSearchParams({ q: "charizard ex 199 psa 10", sold_after: "2024-01-01", sold_before: "2024-03-31" });
const answer = await fetch(url, { headers: { Authorization: `Bearer ${process.env.BARCODES_TOKEN}`, Accept: "application/json" } });
const { summary } = await answer.json();
console.log(summary.median, summary.currency, summary.units_sold); // 335 USD 420
```

## The price that the buyer paid with a Best Offer

When a seller accepts a Best Offer, the page on eBay can show the old asking price. The field `price` of this API is the price that the buyer paid.
Example: the eBay page of a Rolex 16610 that sold on 28 November 2026 shows $6,900. The API gives $5,865 for the same sale.

`buying_format=best_offer` gives only sales with an accepted offer:

```sh
python price_history.py "rolex 16610" --condition used --offers
```

```text
accepted offers  median      8650 USD  29 units
fixed price      median      8995 USD  81 units
auctions         median      8950 USD  43 units
```

These are different watches, so the difference is not a discount rate.

## How to read the numbers

- **Newest 500 listings.** The median covers the newest 500 sold listings of a period. For a product with more sales, use `--every month`. The column `note` marks these periods.
- **Few sales.** The script marks a period with fewer than 10 sales. `--min-sales` changes the limit.
- **Periods that eBay holds only in part** stay out. The last period is marked as "not finished".
- **Parts and accessories.** The API leaves out listings that lack a word of the search or have an extreme price. Some stay. Set `--min-price`, as in the table above.
- **Sell-through** (sold against unsold listings) is empty for a period that starts more than 365 days ago, because eBay counts unsold listings only that far back.
- **Older than 3 years:** this API cannot give it. Nor can Terapeak, the research tool in the Seller Hub of eBay.

## Other ways to get eBay price history

| Route | How far back | Who can use it |
|---|---|---|
| This API | 3 years | Everybody with a Barcodes.gg token |
| Product research (Terapeak) in Seller Hub | 3 years, on screen | eBay sellers |
| Marketplace Insights API | 90 days | Developers that eBay approves |
| Sold items filter on ebay.com | about 90 days, on screen | Everybody |

For a few products, Terapeak is enough and costs nothing for many sellers.

## Agent skill and Apify Actor

For Claude Code, Codex, Cursor and other agents that read `SKILL.md` files: `npx skills add disable-0001/ebay-price-history-api`.
Then ask: "Did the price of LEGO 75192 go up on eBay in the last two years?"

Without code: the [Apify Actor](https://apify.com/barcodesgg/ebay-sold-prices) has the output "Price history" and exports CSV, Excel or JSON.
The data of this page is also a [Kaggle data set](https://www.kaggle.com/datasets/reactivesystemssl/ebay-price-history-2024-2026).

## Cost and limits

An account has 200 sold searches a day. Paid plans start at EUR 19 a month for 6,000 calls: [plans](https://barcodes.gg/pricing). A `503` answer costs nothing, and the script tries again.

## Related

- [ebay-sold-prices-api](https://github.com/disable-0001/ebay-sold-prices-api): all parameters, CSV lists, agent skill
- [n8n-ebay-sold-prices](https://github.com/disable-0001/n8n-ebay-sold-prices): a weekly price watch without code
- [ebay-marketplace-insights-api-alternative](https://github.com/disable-0001/ebay-marketplace-insights-api-alternative): keep old `item_sales/search` code
- [ebay-sold-prices-mcp-server](https://github.com/disable-0001/ebay-sold-prices-mcp-server): ask Claude, ChatGPT or Cursor
- [sneaker-price-api](https://github.com/disable-0001/sneaker-price-api): asks, bids and sales per size on StockX and GOAT

Test: `python test_price_history.py`. License: MIT. The data file is free to use with a link to this page.
