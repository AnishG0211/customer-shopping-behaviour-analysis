# Power BI Dashboard Integration Guide

This guide details the step-by-step process of loading the generated `shopping_behavior_data.csv` dataset into **Power BI Desktop**, writing DAX measures, and configuring interactive reports.

---

## Step 1: Import the Dataset
1. Open **Power BI Desktop**.
2. Click **Get Data** on the Home ribbon and select **Text/CSV**.
3. Navigate to your project directory and select `shopping_behavior_data.csv`.
4. In the preview window, click **Transform Data** (do NOT click Load directly; transforming data ensures correct data types).

---

## Step 2: Data Transformation in Power Query
Perform these steps in the Power Query Editor to clean and shape the data:

1. **Verify Column Types**: Ensure Power BI has correctly detected the data types:
   - `TransactionID` and `CustomerID` $\rightarrow$ **Text**
   - `Age`, `Quantity`, `SatisfactionRating` $\rightarrow$ **Whole Number**
   - `PurchaseDate` $\rightarrow$ **Date** (if it shows Date/Time, change it to Date)
   - `ProductPrice`, `Subtotal`, `DiscountPercent`, `DiscountAmount`, `FinalAmount` $\rightarrow$ **Fixed Decimal Number** (Currency)
   - `Gender`, `Location`, `MembershipType`, `Category`, `PaymentMethod`, `DiscountApplied`, `PromoCodeUsed` $\rightarrow$ **Text**

2. **Handle Null Values (Membership Type)**:
   - In our generated dataset, some customers do not have a loyalty membership. In the `MembershipType` column, these might appear as `null` or `None`.
   - Right-click the `MembershipType` column, select **Replace Values**.
   - Enter `null` (or leave blank) in *Value to Find*, and type `Standard` (or `None`) in *Replace With* to represent non-members clearly.

3. **Rename Query**:
   - In the right-hand *Query Settings* pane, rename the table from `shopping_behavior_data` to `SalesTransactions`.

4. Click **Close & Apply** in the top-left corner.

---

## Step 3: Create a Date Calendar Table (Best Practice)
For optimal time intelligence calculations, it is best to create a dedicated Calendar table.

1. Go to the **Model View** or **Data View** in Power BI.
2. Under the **Table Tools** ribbon, click **New Table** and paste this DAX code:
   ```dax
   Calendar = 
   ADDCOLUMNS (
       CALENDAR(DATE(2024, 1, 1), DATE(2025, 5, 31)),
       "Year", YEAR([Date]),
       "Month Number", MONTH([Date]),
       "Month Name", FORMAT([Date], "MMM"),
       "Month Year", FORMAT([Date], "YYYY-MM"),
       "Quarter", "Q" & QUARTER([Date]),
       "Day of Week", FORMAT([Date], "dddd"),
       "Day of Week Num", WEEKDAY([Date])
   )
   ```
3. Mark this table as a Date table (Right-click `Calendar` table $\rightarrow$ **Mark as date table** $\rightarrow$ select `Date`).
4. Go to **Model View** and drag the `Date` column from the `Calendar` table to the `PurchaseDate` column in `SalesTransactions` to create a **1-to-many relationship**.

---

## Step 4: Write DAX Measures
Create a dedicated table to organize your measures:
1. Under the Home ribbon, click **Enter Data**. Name the table `_Measures` and load it.
2. Right-click `_Measures`, select **New Measure**, and write the following key DAX formulas:

### Core Financial KPIs
* **Total Gross Sales**:
  ```dax
  Total Gross Sales = SUM(SalesTransactions[Subtotal])
  ```
* **Total Discounts**:
  ```dax
  Total Discounts = SUM(SalesTransactions[DiscountAmount])
  ```
* **Total Net Sales (Revenue)**:
  ```dax
  Total Revenue = SUM(SalesTransactions[FinalAmount])
  ```
* **Average Order Value (AOV)**:
  ```dax
  Average Order Value = DIVIDE([Total Revenue], COUNTROWS(SalesTransactions))
  ```

### Volume & Customer Metrics
* **Total Units Sold**:
  ```dax
  Total Units Sold = SUM(SalesTransactions[Quantity])
  ```
* **Total Transactions**:
  ```dax
  Total Transactions = DISTINCTCOUNT(SalesTransactions[TransactionID])
  ```
* **Unique Customers**:
  ```dax
  Unique Customers = DISTINCTCOUNT(SalesTransactions[CustomerID])
  ```

### Satisfaction & Discount Behaviour
* **Average Customer Rating**:
  ```dax
  Average Customer Rating = AVERAGE(SalesTransactions[SatisfactionRating])
  ```
* **Effective Discount Rate**:
  ```dax
  Effective Discount Rate = DIVIDE([Total Discounts], [Total Gross Sales], 0)
  ```
* **Promo Code Usage Rate**:
  ```dax
  Promo Code Usage Rate = 
  DIVIDE(
      CALCULATE(COUNTROWS(SalesTransactions), SalesTransactions[PromoCodeUsed] = "Yes"),
      COUNTROWS(SalesTransactions),
      0
  )
  ```

---

## Step 5: Dashboard Layout Design
We recommend a three-page interactive dashboard with a modern dark or minimalist gray design.

### Page 1: Sales & Executive Overview
* **KPI Cards (Top Banner)**: 
  - `Total Revenue`, `Total Transactions`, `Average Order Value`, and `Average Customer Rating`.
* **Monthly Sales Trend (Line Chart)**: 
  - X-Axis: `Calendar[Month Year]` (sorted chronologically)
  - Y-Axis: `Total Revenue`
  - *Insight*: Shows temporal spikes in holiday seasons.
* **Category Sales (Clustered Bar Chart)**:
  - Y-Axis: `SalesTransactions[Category]`
  - X-Axis: `Total Revenue`
* **Sales by Location (Map or Treemap)**:
  - Location: `SalesTransactions[Location]`
  - Values: `Total Revenue`

### Page 2: Customer Segmentation & Demographics
* **Membership Contribution (Donut Chart)**:
  - Legend: `SalesTransactions[MembershipType]`
  - Values: `Total Revenue`
* **Spending by Age Group & Gender (Clustered Column Chart)**:
  - X-Axis: `SalesTransactions[AgeGroup]` (or `Age` mapped to bins)
  - Y-Axis: `Total Revenue`
  - Legend: `SalesTransactions[Gender]`
* **Payment Methods Breakdown (Donut or Tree Map)**:
  - Legend: `SalesTransactions[PaymentMethod]`
  - Values: `Total Revenue`
* **Slicers (Filter Pane)**:
  - Location, Membership Type, Gender.

### Page 3: Behavioral Insights & Satisfaction
* **Customer Satisfaction vs Spend (Scatter Chart)**:
  - X-Axis: `SalesTransactions[SatisfactionRating]`
  - Y-Axis: `Total Revenue`
  - Details: `SalesTransactions[CustomerID]`
* **Discount Impact (Clustered Column Chart)**:
  - X-Axis: `SalesTransactions[DiscountApplied]`
  - Y-Axis: `Average Order Value` & `Average Customer Rating` (Dual Axis)
  - *Insight*: Clearly displays how discounts boost average satisfaction rating but lower average transactional value.
* **Top 10 Customers Table (Matrix)**:
  - Rows: `CustomerID`, `MembershipType`
  - Values: `Total Revenue`, `Total Transactions`, `Average Customer Rating`

---

## Tips for a Premium Design
- **Color Theme**: Use a custom theme. A sleek slate gray background (`#F3F4F6`) with dark teal (`#0D9488`) or indigo (`#4F46E5`) accents looks extremely professional.
- **Visual Spacing**: Turn on **Shadows** and **Border** (very subtle light gray) on cards and charts to create a "card layout" aesthetic.
- **Tooltips**: Create custom tooltip pages that show a customer's favorite product category when hovering over points on charts.
- **Bookmarks**: Use bookmarks to create toggle buttons between "Revenue View" and "Transaction Volume View".
