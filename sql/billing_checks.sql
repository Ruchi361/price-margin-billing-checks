-- One row per wrong billing line, with the reason and the money lost.
-- The price list has start and end dates, so each invoice is checked against
-- the price that was valid on the invoice date.
CREATE OR REPLACE TABLE billing_issues AS
WITH numbered AS (
    SELECT
        *,
        ROW_NUMBER() OVER (PARTITION BY invoice_no, product, qty, billed_rate) AS copy_no
    FROM billing
),
matched AS (
    SELECT
        b.*,
        p.mrp AS correct_mrp,
        p.channel_margin AS agreed_margin,
        ROUND(p.mrp * (1 - p.channel_margin), 2) AS correct_rate,
        ROUND(1 - b.billed_rate / b.billed_mrp, 3) AS billed_margin
    FROM numbered b
    LEFT JOIN price_list p
        ON p.product = b.product
        AND p.channel = b.channel
        AND b.invoice_date BETWEEN p.valid_from AND p.valid_to
),
checked AS (
    SELECT
        *,
        CASE
            WHEN copy_no > 1 THEN 'Billed twice'
            WHEN correct_mrp IS NULL THEN 'Price not in list'
            WHEN billed_mrp <> correct_mrp THEN 'Old MRP used'
            WHEN ABS(billed_margin - agreed_margin) > 0.005 THEN 'Wrong margin'
        END AS issue
    FROM matched
)
SELECT
    invoice_no, invoice_date, channel, product, qty,
    billed_mrp, correct_mrp, billed_margin, agreed_margin, billed_rate, correct_rate, issue,
    -- a double bill is not a loss, it is an amount to reverse
    CASE WHEN issue = 'Billed twice' THEN 0 ELSE ROUND((correct_rate - billed_rate) * qty, 2) END AS amount_lost
FROM checked
WHERE issue IS NOT NULL;
