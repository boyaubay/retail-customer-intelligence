-- SQLite. Run pipeline first. Period = 0-based observation block of 30 days.
-- 1 Revenue and AOV: aggregate on baskets, never after item-level fanout.
WITH monthly AS (
 SELECT period_30d, SUM(revenue) AS revenue,
        COUNT(DISTINCT BASKET_ID) AS basket_count,
        COUNT(DISTINCT household_key) AS households
 FROM baskets GROUP BY period_30d
)
SELECT period_30d, ROUND(revenue,2) AS net_sales, basket_count, households,
       ROUND(revenue/NULLIF(basket_count,0),2) AS aov
FROM monthly ORDER BY period_30d;

-- 2 JOINS + CTE, product category contributions.
WITH cat_sales AS (
 SELECT li.period_30d, p.DEPARTMENT,
        SUM(li.SALES_VALUE) AS sales, COUNT(DISTINCT li.BASKET_ID) AS basket_count
 FROM line_items li JOIN products p ON li.PRODUCT_ID=p.PRODUCT_ID
 GROUP BY li.period_30d,p.DEPARTMENT
)
SELECT period_30d, DEPARTMENT, ROUND(sales,2) AS sales,basket_count
FROM cat_sales ORDER BY period_30d,sales DESC;

-- 3 CTE + DENSE_RANK/NTILE window functions.
WITH per_household AS (
 SELECT household_key, SUM(revenue) AS lifetime_observed_sales,
        COUNT(*) AS basket_count FROM baskets GROUP BY household_key
)
SELECT household_key,ROUND(lifetime_observed_sales,2) AS observed_sales,basket_count,
       DENSE_RANK() OVER (ORDER BY lifetime_observed_sales DESC) AS sales_rank,
       NTILE(5) OVER (ORDER BY lifetime_observed_sales DESC) AS quintile
FROM per_household ORDER BY sales_rank LIMIT 50;

-- 4 SUM() OVER(PARTITION): department share of observed period sales.
WITH d AS (
 SELECT period_30d,DEPARTMENT,SUM(SALES_VALUE) AS sales
 FROM line_items GROUP BY period_30d,DEPARTMENT
)
SELECT period_30d,DEPARTMENT,ROUND(sales,2) AS sales,
       ROUND(100.0*sales/NULLIF(SUM(sales) OVER(PARTITION BY period_30d),0),2) AS share_pct
FROM d ORDER BY period_30d,sales DESC;

-- 5 Coupon redemption per targeted HOUSEHOLD x CAMPAIGN (not web conversion).
WITH targeted AS (
 SELECT DISTINCT household_key,CAMPAIGN FROM campaigns
), used_coupon AS (
 SELECT DISTINCT household_key,CAMPAIGN FROM redemptions
), joined AS (
 SELECT t.CAMPAIGN,t.household_key,
        CASE WHEN r.household_key IS NULL THEN 0 ELSE 1 END AS redeemed
 FROM targeted t LEFT JOIN used_coupon r
 ON t.household_key=r.household_key AND t.CAMPAIGN=r.CAMPAIGN
)
SELECT CAMPAIGN,COUNT(*) AS targeted_pairs,SUM(redeemed) AS redeemed_pairs,
       ROUND(100.0*SUM(redeemed)/NULLIF(COUNT(*),0),2) AS redemption_pct
FROM joined GROUP BY CAMPAIGN ORDER BY redemption_pct DESC;
