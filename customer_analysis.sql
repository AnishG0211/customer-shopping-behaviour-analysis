-- Customer Shopping Behaviour Analysis - SQL Queries
-- Designed to analyze purchasing patterns, trends, and demographics.
-- Compatible with SQLite, PostgreSQL, MySQL, and SQL Server.

-------------------------------------------------------------------------------
-- 1. OVERALL sales & Order Volume KPIs
-------------------------------------------------------------------------------
-- Summary of total revenue, total transactions, total quantity sold, and Average Order Value (AOV)
SELECT 
    ROUND(SUM(FinalAmount), 2) AS Total_Revenue,
    COUNT(DISTINCT TransactionID) AS Total_Transactions,
    SUM(Quantity) AS Total_Items_Sold,
    ROUND(SUM(FinalAmount) / COUNT(DISTINCT TransactionID), 2) AS Average_Order_Value
FROM customer_shopping_data;


-------------------------------------------------------------------------------
-- 2. SALES PERFORMANCE BY PRODUCT CATEGORY
-------------------------------------------------------------------------------
-- Ranks product categories by total revenue and items sold
SELECT 
    Category,
    COUNT(DISTINCT TransactionID) AS Order_Volume,
    SUM(Quantity) AS Units_Sold,
    ROUND(SUM(Subtotal), 2) AS Gross_Revenue,
    ROUND(SUM(DiscountAmount), 2) AS Total_Discount_Given,
    ROUND(SUM(FinalAmount), 2) AS Net_Revenue,
    ROUND(AVG(SatisfactionRating), 2) AS Avg_Customer_Rating
FROM customer_shopping_data
GROUP BY Category
ORDER BY Net_Revenue DESC;


-------------------------------------------------------------------------------
-- 3. CUSTOMER DEMOGRAPHICS & SPENDING PROFILES
-------------------------------------------------------------------------------
-- Analyzes sales and transaction size by Gender and Location
SELECT 
    Gender,
    Location,
    COUNT(DISTINCT CustomerID) AS Unique_Customers,
    COUNT(TransactionID) AS Total_Orders,
    ROUND(SUM(FinalAmount), 2) AS Total_Spend,
    ROUND(AVG(FinalAmount), 2) AS Avg_Spend_Per_Order
FROM customer_shopping_data
GROUP BY Gender, Location
ORDER BY Total_Spend DESC;


-------------------------------------------------------------------------------
-- 4. MONTH-OVER-MONTH (MoM) SALES GROWTH
-------------------------------------------------------------------------------
-- Tracks sales revenue and growth on a monthly basis
-- Note: Substring extraction is used to ensure SQLite compatibility (YYYY-MM)
WITH MonthlySales AS (
    SELECT 
        SUBSTR(PurchaseDate, 1, 7) AS Order_Month,
        ROUND(SUM(FinalAmount), 2) AS Current_Month_Sales
    FROM customer_shopping_data
    GROUP BY SUBSTR(PurchaseDate, 1, 7)
),
SalesWithLag AS (
    SELECT 
        Order_Month,
        Current_Month_Sales,
        LAG(Current_Month_Sales, 1) OVER (ORDER BY Order_Month) AS Previous_Month_Sales
    FROM MonthlySales
)
SELECT 
    Order_Month,
    Current_Month_Sales,
    Previous_Month_Sales,
    ROUND(Current_Month_Sales - Previous_Month_Sales, 2) AS Net_MoM_Change,
    ROUND(
        ((Current_Month_Sales - Previous_Month_Sales) / Previous_Month_Sales) * 100, 
        2
    ) AS MoM_Growth_Percentage
FROM SalesWithLag;


-------------------------------------------------------------------------------
-- 5. DISCOUNT EFFECTIVENESS ANALYSIS
-------------------------------------------------------------------------------
-- Compares average order size, quantities, and satisfaction for discounted vs non-discounted sales
SELECT 
    DiscountApplied,
    COUNT(TransactionID) AS Order_Count,
    SUM(Quantity) AS Total_Units,
    ROUND(AVG(Quantity), 2) AS Avg_Units_Per_Order,
    ROUND(AVG(FinalAmount), 2) AS Avg_Order_Spend,
    ROUND(AVG(SatisfactionRating), 2) AS Avg_Satisfaction
FROM customer_shopping_data
GROUP BY DiscountApplied;


-------------------------------------------------------------------------------
-- 6. MEMBERSHIP BENEFIT METRICS
-------------------------------------------------------------------------------
-- Checks spending and engagement levels of different loyalty membership tiers
SELECT 
    MembershipType,
    COUNT(DISTINCT CustomerID) AS Member_Count,
    COUNT(TransactionID) AS Total_Orders,
    ROUND(SUM(FinalAmount), 2) AS Total_Spent,
    ROUND(AVG(FinalAmount), 2) AS Avg_Order_Value,
    ROUND(SUM(DiscountAmount) / SUM(Subtotal) * 100, 2) AS Effective_Discount_Rate,
    ROUND(AVG(SatisfactionRating), 2) AS Avg_Satisfaction
FROM customer_shopping_data
GROUP BY MembershipType
ORDER BY Avg_Order_Value DESC;


-------------------------------------------------------------------------------
-- 7. TOP 10 VALUABLE CUSTOMERS
-------------------------------------------------------------------------------
-- Identifies VIP customers with high transactional value and volume
SELECT 
    CustomerID,
    Age,
    Gender,
    MembershipType,
    COUNT(TransactionID) AS Total_Purchases,
    ROUND(SUM(FinalAmount), 2) AS Total_Monetary_Spend,
    ROUND(AVG(SatisfactionRating), 2) AS Avg_Satisfaction
FROM customer_shopping_data
GROUP BY CustomerID, Age, Gender, MembershipType
ORDER BY Total_Monetary_Spend DESC
LIMIT 10;


-------------------------------------------------------------------------------
-- 8. RFM SEGMENTATION (Recency, Frequency, Monetary)
-------------------------------------------------------------------------------
-- Ranks customers on Recency (how recently they bought), Frequency (how often they buy), and Monetary (how much they spend).
-- We use a reference date of '2025-06-01' (immediately after our dataset end date of May 31, 2025).

WITH CustomerRFM AS (
    SELECT 
        CustomerID,
        -- Recency: Days since last purchase
        JULIANDAY('2025-06-01') - JULIANDAY(MAX(PurchaseDate)) AS Recency,
        -- Frequency: Count of transactions
        COUNT(TransactionID) AS Frequency,
        -- Monetary: Total spend
        SUM(FinalAmount) AS Monetary
    FROM customer_shopping_data
    GROUP BY CustomerID
),
RFM_Scores AS (
    SELECT 
        CustomerID,
        Recency,
        Frequency,
        Monetary,
        -- Binning Recency: Lower is better (1 is oldest, 5 is most recent)
        NTILE(5) OVER (ORDER BY Recency DESC) AS R_Score,
        -- Binning Frequency: Higher is better (5 is most frequent)
        NTILE(5) OVER (ORDER BY Frequency ASC) AS F_Score,
        -- Binning Monetary: Higher is better (5 is highest spend)
        NTILE(5) OVER (ORDER BY Monetary ASC) AS M_Score
    FROM CustomerRFM
)
SELECT 
    CustomerID,
    ROUND(Recency, 0) AS Recency_Days,
    Frequency AS Order_Count,
    ROUND(Monetary, 2) AS Total_Spend,
    R_ScoreValue || F_ScoreValue || M_ScoreValue AS RFM_Cell,
    CASE 
        WHEN R_ScoreValue >= 4 AND F_ScoreValue >= 4 AND M_ScoreValue >= 4 THEN 'Champions'
        WHEN R_ScoreValue >= 3 AND F_ScoreValue >= 3 THEN 'Loyal Customers'
        WHEN R_ScoreValue >= 4 AND F_ScoreValue = 1 THEN 'New Customers'
        WHEN R_ScoreValue = 1 THEN 'Lost / At Risk'
        ELSE 'Regular Shoppers'
    END AS Customer_Segment
FROM (
    SELECT 
        CustomerID, Recency, Frequency, Monetary,
        R_Score AS R_ScoreValue, F_Score AS F_ScoreValue, M_Score AS M_ScoreValue
    FROM RFM_Scores
) AS SegData
ORDER BY Total_Spend DESC
LIMIT 15;
