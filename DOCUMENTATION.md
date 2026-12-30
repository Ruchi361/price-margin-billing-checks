# Documentation

## Business problem

Each channel has an agreed margin, and MRPs change during the year. If billing uses an old MRP or a wrong margin, the company is paid less and it is hard to claim the money later.

**Who would use it:** billing and finance teams, every day before invoices are sent.

## Data

**price_list.csv**

| Column | Meaning |
|---|---|
| product, channel | Price is set for each pair |
| mrp | Maximum retail price |
| channel_margin | Share kept by the channel, for example 0.32 |
| valid_from, valid_to | Dates when this price applies |

**billing.csv**

| Column | Meaning |
|---|---|
| invoice_no, invoice_date | Invoice details |
| channel, product, qty | What was billed |
| billed_mrp, billed_rate | MRP and rate used on the invoice |

## Rules

Correct rate = MRP × (1 - channel margin)

Each line gets one issue, checked in this order:

1. Billed twice
2. Price not in list
3. Old MRP used
4. Wrong margin (more than 0.5 points different, to ignore rounding)

Amount lost = (correct rate - billed rate) × quantity. It is 0 for double billing, because that amount has to be reversed, it is not a loss.

## Daily use

Run `python check_billing.py --date <today> --send` with Task Scheduler or cron. It needs the `SLACK_WEBHOOK_URL` variable.

## Known gaps

- An exact repeat line can be correct if the same product is really billed twice on one invoice. Someone has to check it.
- The script only reports. It does not change any invoice.
