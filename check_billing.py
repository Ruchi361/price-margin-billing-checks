"""Check billing against the price list and send a summary to Slack.

python check_billing.py                      all dates, prints the summary
python check_billing.py --date 2025-06-12    one day, for a daily run
python check_billing.py --send               also posts to Slack

For --send, set the SLACK_WEBHOOK_URL environment variable first.
"""
import argparse
import json
import os
import urllib.request

import duckdb


def find_issues():
    con = duckdb.connect()
    con.execute("CREATE TABLE billing AS SELECT * FROM read_csv('data/billing.csv')")
    con.execute("CREATE TABLE price_list AS SELECT * FROM read_csv('data/price_list.csv')")
    con.execute(open("sql/billing_checks.sql").read())
    return con.execute("SELECT * FROM billing_issues ORDER BY amount_lost DESC").df()


def make_message(issues, label):
    if issues.empty:
        return f"Billing check {label}: no issues found"
    lines = [f"Billing check {label}: {len(issues)} lines to correct, Rs {issues.amount_lost.sum():,.0f} under-billed"]
    for issue, group in issues.groupby("issue"):
        lines.append(f"- {issue}: {len(group)} lines, Rs {group.amount_lost.sum():,.0f}")
    lines.append("Largest:")
    for row in issues.head(5).itertuples():
        lines.append(f"  {row.invoice_no} | {row.channel} | {row.product} | billed {row.billed_rate}, should be {row.correct_rate}")
    return "\n".join(lines)


def send(message):
    url = os.environ.get("SLACK_WEBHOOK_URL")
    if not url:
        raise SystemExit("SLACK_WEBHOOK_URL is not set")
    data = json.dumps({"text": message}).encode()
    request = urllib.request.Request(url, data, {"Content-Type": "application/json"})
    urllib.request.urlopen(request, timeout=20)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date")
    parser.add_argument("--send", action="store_true")
    args = parser.parse_args()

    issues = find_issues()
    if args.date:
        issues = issues[issues.invoice_date.astype(str).str[:10] == args.date]
    else:
        issues.to_csv("billing_issues.csv", index=False)

    message = make_message(issues, args.date or "April to June 2025")
    print(message)
    if args.send:
        send(message)
