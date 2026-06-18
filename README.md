# Customer Shopping Behaviour Analysis (May 2025)

An end-to-end data analytics project using **Python**, **SQL**, and **Power BI** to analyze customer shopping demographics, loyalty patterns, purchase frequencies, and transaction values. This analysis helps identify high-value customer segments, evaluate the effectiveness of loyalty/membership programs, and understand the impact of seasonal discounts on consumer behavior.

---

## 🚀 Key Business Insights
After running the analytics pipeline on our 8,000-transaction dataset, we discovered the following key findings:
* **Core Financial KPIs**: The store generated **$4.15M** in total revenue over 17 months, with an Average Order Value (AOV) of **$518.85** and an average customer satisfaction rating of **3.87 / 5.00**.
* **Seasonality**: Sales peak significantly in **November and December** (holiday shopping) and **May** (spring sales).
* **Loyalty Tiers**: Gold members have the highest customer satisfaction (4.05/5.00) and are heavily discount-driven (71.2% discount usage rate), but have a slightly lower AOV ($494.03) due to effective discount deductions (12.7% effective discount rate).
* **Demographic Preferences**:
  - **Younger shoppers (18-24)** prioritize **Electronics (36.1%)** and **Apparel (34.1%)**.
  - **Older shoppers (50-70)** prioritize **Home & Kitchen (36.0%)** and **Sports & Outdoors (20.1%)**.
* **Discount Impact**: Applying discounts boosts customer satisfaction (from **3.71** to **4.21**) but results in a lower average order spend (**$484.60** vs **$534.46** for full-price transactions).

---

## 📁 Repository Structure
```text
customer_shopping_analysis/
│
├── generate_dataset.py         # Generates a synthetic CSV dataset with realistic correlations
├── shopping_behavior_data.csv  # The generated CSV dataset (8,000 rows, 18 columns)
├── eda_analysis.py             # Python script for data cleaning, EDA, and statistical plotting
├── customer_analysis.sql       # Advanced SQL queries (RFM analysis, MoM growth, Cohorts)
├── verify_sql.py               # SQL verification script running queries locally via SQLite
├── powerbi_guide.md           # Visual design, DAX measures, and setup instructions for Power BI
└── README.md                   # Main project documentation
```

---

## 📊 Dataset Dictionary
The generated dataset contains **8,000 rows** and **18 columns**:

| Column Name | Data Type | Description |
| :--- | :--- | :--- |
| **TransactionID** | Text | Unique identifier for the transaction (e.g., `TXN100001`) |
| **CustomerID** | Text | Unique identifier for the customer (e.g., `CUST0001`) |
| **Age** | Integer | Age of the customer (18 to 70) |
| **Gender** | Text | Customer gender (`Male`, `Female`, `Non-Binary`) |
| **Location** | Text | Customer's US state/region (e.g., `California`, `New York`) |
| **MembershipType** | Text | Customer loyalty tier (`None`, `Bronze`, `Silver`, `Gold`) |
| **PurchaseDate** | Date | Transaction date (YYYY-MM-DD) |
| **Category** | Text | Product category (`Electronics`, `Apparel`, `Home & Kitchen`, `Beauty`, `Sports & Outdoors`) |
| **ProductPrice** | Decimal | Price per single unit of the product |
| **Quantity** | Integer | Number of items purchased (1 to 5) |
| **Subtotal** | Decimal | Order subtotal before discounts (`ProductPrice` × `Quantity`) |
| **DiscountApplied**| Text | Indicates if a discount was applied (`Yes`, `No`) |
| **DiscountPercent**| Decimal | Percentage of discount applied (0.00 to 0.25) |
| **DiscountAmount** | Decimal | Deducted savings amount |
| **FinalAmount** | Decimal | Net transaction amount paid by the customer |
| **PaymentMethod** | Text | Payment type (`Credit Card`, `Debit Card`, `PayPal`, `Cash`) |
| **SatisfactionRating**| Integer | Post-purchase customer rating (1 to 5) |
| **PromoCodeUsed** | Text | Indicates if a promo code was entered (`Yes`, `No`) |

---

## ⚙️ Getting Started & Execution

### 1. Prerequisites
Ensure you have Python 3 installed. You will need the `pandas`, `matplotlib`, and `seaborn` libraries for the EDA script. Install them via terminal:
```bash
pip install pandas matplotlib seaborn
```

### 2. Generate the Dataset
Run the data generator to create the CSV file `shopping_behavior_data.csv`:
```bash
python generate_dataset.py
```

### 3. Run Exploratory Data Analysis (EDA)
Run the EDA script to output descriptive metrics to the terminal and export visual plots into a newly created `visualizations/` folder:
```bash
python eda_analysis.py
```
This will generate files like `1_age_distribution.png`, `2_sales_by_category.png`, `3_monthly_sales_trend.png`, etc.

### 4. Run SQL Queries Locally
To run and verify the analytical SQL queries directly on your system, execute the verification script:
```bash
python verify_sql.py
```
This runs the queries inside `customer_analysis.sql` using an in-memory SQLite database loaded with the generated CSV.

### 5. Build the Power BI Dashboard
Follow the step-by-step documentation in [powerbi_guide.md](file:///C:/Users/hp/.gemini/antigravity/scratch/customer_shopping_analysis/powerbi_guide.md) to load the CSV, set up your Calendar table, write DAX measures, and design an interactive report page.
