# Price and Margin Billing Checks

A script that checks every billing line against the price list and reports the wrong ones, so they can be corrected before the invoice goes out.

## What it checks

| Issue | Meaning | Found |
|---|---|---|
| Old MRP used | The MRP changed but billing still used the old one | 67 lines, Rs 1,29,718 |
| Wrong margin | The channel got more margin than agreed | 58 lines, Rs 81,404 |
| Billed twice | Same invoice, product, quantity and rate | 9 lines |
| Price not in list | No price for this product and channel | 0 |

Total: 134 of 2,103 lines, Rs 2,11,123 billed too low (made-up data, April to June 2025).

## Run it

```
pip install duckdb pandas
python check_billing.py                      # all dates, saves billing_issues.csv
python check_billing.py --date 2025-06-12    # one day
python check_billing.py --send               # also posts to Slack
```

Output for one day:

```
Billing check 2025-06-12: 2 lines to correct, Rs 6,569 under-billed
- Old MRP used: 2 lines, Rs 6,569
Largest:
  INV5666 | Quick Commerce B | Filter Coffee | billed 253.5, should be 276.25
  INV5664 | Quick Commerce A | Sesame Oil | billed 268.8, should be 294.4
```

For `--send`, set `SLACK_WEBHOOK_URL` first. The link is not saved in the code.

## The main part

Prices change during the year, so joining only on product and channel gives wrong results. The price list has start and end dates, and each invoice is matched to the price valid on its own date:

```sql
LEFT JOIN price_list p
    ON p.product = b.product
    AND p.channel = b.channel
    AND b.invoice_date BETWEEN p.valid_from AND p.valid_to
```

Full query: [`sql/billing_checks.sql`](sql/billing_checks.sql)

## Not covered

- GST is left out to keep the example simple
- If two price rows overlap for the same dates, a line would be checked twice. The price list should be checked for this first
- I have not connected it to a real Slack channel

Columns, rules and assumptions are in [DOCUMENTATION.md](DOCUMENTATION.md).
