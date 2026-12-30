# Creates a made-up price list and billing file for April to June 2025
import numpy as np
import pandas as pd
from pathlib import Path

rng = np.random.default_rng(5)
here = Path(__file__).parent
products = {"Rolled Oats": 160, "Peanut Butter": 340, "Green Tea": 250, "Trail Mix": 480, "Protein Bar": 120,
            "Sesame Oil": 420, "Pasta": 180, "Filter Coffee": 390, "Red Lentils": 210, "Tomato Paste": 90}
margins = {"Marketplace A": 0.32, "Marketplace B": 0.30, "Quick Commerce A": 0.36, "Quick Commerce B": 0.35}
price = []
for product, mrp in products.items():
    changed = rng.random() < 0.5
    for channel, margin in margins.items():
        if changed:                                   # new MRP from 15 May
            price.append((product, channel, mrp, margin, "2025-01-01", "2025-05-14"))
            price.append((product, channel, int(mrp * 1.1 // 5 * 5), margin, "2025-05-15", "2099-12-31"))
        else:
            price.append((product, channel, mrp, margin, "2025-01-01", "2099-12-31"))
price = pd.DataFrame(price, columns=["product", "channel", "mrp", "channel_margin", "valid_from", "valid_to"])
price.to_csv(here / "price_list.csv", index=False)

rows, inv = [], 5000
for day in pd.date_range("2025-04-01", "2025-06-30"):
    for _ in range(rng.poisson(9)):
        inv += 1
        channel = rng.choice(list(margins))
        for product in rng.choice(list(products), rng.integers(1, 5), replace=False):
            p = price[(price["product"] == product) & (price.channel == channel)]
            now = p[(p.valid_from <= str(day.date())) & (p.valid_to >= str(day.date()))].iloc[0]
            mrp, margin, r = now.mrp, now.channel_margin, rng.random()
            if len(p) > 1 and day >= pd.Timestamp("2025-05-15") and r < 0.12:
                mrp = p.iloc[0].mrp                   # old MRP still used
            elif r > 0.975:
                margin = margin + rng.choice([0.03, 0.05])   # too much margin given
            rate = round(mrp * (1 - margin), 2)
            row = (f"INV{inv}", day.date(), channel, product, int(rng.integers(2, 40) * 6), mrp, rate)
            rows.append(row)
            if rng.random() < 0.004:
                rows.append(row)                      # billed twice
cols = ["invoice_no", "invoice_date", "channel", "product", "qty", "billed_mrp", "billed_rate"]
pd.DataFrame(rows, columns=cols).to_csv(here / "billing.csv", index=False)
