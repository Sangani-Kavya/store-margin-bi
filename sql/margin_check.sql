SELECT
    CASE
        WHEN discount = 0 THEN 'No Discount'
        WHEN discount <= 0.15 THEN 'Low (1% - 15%)'
        WHEN discount <= 0.30 THEN 'Medium (16% - 30%)'
        ELSE 'High (Over 30%)'
    END AS discount_band,
    COUNT(*) AS line_items,
    ROUND(SUM(sales), 2) AS total_sales,
    ROUND(SUM(profit), 2) AS total_profit,
    ROUND(SUM(profit) * 100.0 / SUM(sales), 2) AS profit_margin_pct
FROM orders_fact
GROUP BY discount_band
ORDER BY total_sales DESC;