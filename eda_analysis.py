import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Set custom styling for visualizations
sns.set_theme(style="whitegrid")
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 14,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
    'figure.titlesize': 16
})

# Palette with rich aesthetics (sleek, modern colors)
PALETTE = sns.color_palette("viridis", 5)
ACCENT_COLOR = "#2C3E50"

def load_data(filepath):
    """Loads the shopping behavior dataset and displays basic information."""
    print("--- Loading Dataset ---")
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset not found at {filepath}. Please run generate_dataset.py first.")
        
    df = pd.read_csv(filepath)
    print(f"Dataset successfully loaded. Shape: {df.shape[0]} rows, {df.shape[1]} columns.\n")
    
    # Check for null values
    print("Missing Values Check:")
    print(df.isnull().sum())
    print("\n" + "="*50 + "\n")
    
    return df

def clean_data(df):
    """Cleans data by converting columns to correct data types."""
    print("--- Cleaning Data ---")
    # Convert PurchaseDate to datetime
    df['PurchaseDate'] = pd.to_datetime(df['PurchaseDate'])
    
    # Extract temporal features
    df['YearMonth'] = df['PurchaseDate'].dt.to_period('M')
    df['DayOfWeek'] = df['PurchaseDate'].dt.day_name()
    df['MonthName'] = df['PurchaseDate'].dt.strftime('%b')
    
    # Categorize age groups
    bins = [18, 25, 35, 50, 70]
    labels = ['18-24', '25-34', '35-49', '50-70']
    df['AgeGroup'] = pd.cut(df['Age'], bins=bins, labels=labels, include_lowest=True)
    
    print("Data cleaning completed. Temporal features and Age Groups added.\n")
    print(df.info())
    print("\n" + "="*50 + "\n")
    return df

def descriptive_statistics(df):
    """Prints key descriptive statistics of numerical features."""
    print("--- Descriptive Statistics ---")
    # Overall summary stats
    summary_cols = ['Age', 'ProductPrice', 'Quantity', 'Subtotal', 'DiscountAmount', 'FinalAmount', 'SatisfactionRating']
    print(df[summary_cols].describe().round(2))
    
    # Sales breakdown
    total_revenue = df['FinalAmount'].sum()
    total_orders = df['TransactionID'].nunique()
    avg_order_value = df.groupby('TransactionID')['FinalAmount'].sum().mean()
    avg_satisfaction = df['SatisfactionRating'].mean()
    
    print("\nKey Performance Indicators (KPIs):")
    print(f"Total Revenue: ${total_revenue:,.2f}")
    print(f"Total Transactions: {total_orders:,}")
    print(f"Average Order Value (AOV): ${avg_order_value:.2f}")
    print(f"Average Customer Satisfaction: {avg_satisfaction:.2f}/5.00")
    print("\n" + "="*50 + "\n")

def run_visualizations(df, output_dir):
    """Generates and saves modern analytical plots."""
    print("--- Generating Visualizations ---")
    
    # 1. Age Distribution
    plt.figure(figsize=(9, 5))
    sns.histplot(data=df, x='Age', kde=True, color='#2C3E50', bins=25)
    plt.title('Distribution of Customer Age')
    plt.xlabel('Age')
    plt.ylabel('Count')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '1_age_distribution.png'), dpi=150)
    plt.close()
    
    # 2. Sales and Transaction Counts by Category
    category_summary = df.groupby('Category').agg(
        TotalSales=('FinalAmount', 'sum'),
        OrderCount=('TransactionID', 'count')
    ).reset_index().sort_values(by='TotalSales', ascending=False)
    
    fig, ax1 = plt.subplots(figsize=(10, 6))
    
    # Bar plot for sales
    sns.barplot(data=category_summary, x='Category', y='TotalSales', ax=ax1, palette="Blues_r")
    ax1.set_ylabel('Total Revenue ($)', color='b', fontweight='bold')
    ax1.set_xlabel('Product Category', fontweight='bold')
    ax1.tick_params(axis='y', labelcolor='b')
    ax1.set_title('Revenue and Volume by Product Category')
    
    # Line plot for order counts (twin axis)
    ax2 = ax1.twinx()
    sns.lineplot(data=category_summary, x='Category', y='OrderCount', ax=ax2, color='red', marker='o', sort=False, linewidth=2)
    ax2.set_ylabel('Transaction Volume (Count)', color='r', fontweight='bold')
    ax2.tick_params(axis='y', labelcolor='r')
    ax2.grid(False) # Turn off grid for the secondary axis
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '2_sales_by_category.png'), dpi=150)
    plt.close()
    
    # 3. Monthly Revenue Trend
    monthly_sales = df.groupby('YearMonth')['FinalAmount'].sum().reset_index()
    monthly_sales['YearMonth_Str'] = monthly_sales['YearMonth'].astype(str)
    
    plt.figure(figsize=(12, 6))
    sns.lineplot(data=monthly_sales, x='YearMonth_Str', y='FinalAmount', marker='s', color='#1ABC9C', linewidth=2.5)
    plt.title('Monthly Sales Trend (Jan 2024 - May 2025)')
    plt.xlabel('Month')
    plt.ylabel('Total Revenue ($)')
    plt.xticks(rotation=45)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '3_monthly_sales_trend.png'), dpi=150)
    plt.close()
    
    # 4. Spending Distribution by Membership Tier
    plt.figure(figsize=(9, 5))
    sns.boxplot(data=df, x='MembershipType', y='FinalAmount', palette="Set2", order=["None", "Bronze", "Silver", "Gold"])
    plt.title('Transaction Spending Distribution by Membership Tier')
    plt.xlabel('Membership Type')
    plt.ylabel('Purchase Amount ($)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '4_membership_vs_spend.png'), dpi=150)
    plt.close()
    
    # 5. Satisfaction vs. Discount Impact
    plt.figure(figsize=(9, 5))
    sns.pointplot(data=df, x='SatisfactionRating', y='FinalAmount', hue='DiscountApplied', palette={'Yes': '#E74C3C', 'No': '#34495E'}, markers=['o', 's'], linestyles=['-', '--'])
    plt.title('Average Spend by Customer Satisfaction & Discount Status')
    plt.xlabel('Satisfaction Rating (1-5)')
    plt.ylabel('Average Spending ($)')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '5_satisfaction_spend_discount.png'), dpi=150)
    plt.close()
    
    # 6. Payment Methods Breakdown
    payment_summary = df.groupby('PaymentMethod')['FinalAmount'].sum().reset_index()
    plt.figure(figsize=(7, 7))
    plt.pie(payment_summary['FinalAmount'], labels=payment_summary['PaymentMethod'], autopct='%1.1f%%', startangle=140, colors=sns.color_palette("pastel"))
    plt.title('Revenue Contribution by Payment Method')
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, '6_payment_method_distribution.png'), dpi=150)
    plt.close()
    
    print(f"Visualizations exported successfully to: {output_dir}\n")
    print("="*50 + "\n")

def customer_segmentation_insights(df):
    """Extracts customer segmentation insights."""
    print("--- Customer Segmentation Insights ---")
    
    # Spending by Membership Tier
    membership_group = df.groupby('MembershipType').agg(
        AvgSpend=('FinalAmount', 'mean'),
        TotalRevenue=('FinalAmount', 'sum'),
        CustomerSatisfaction=('SatisfactionRating', 'mean'),
        DiscountUsageRate=('DiscountApplied', lambda x: (x == 'Yes').mean() * 100)
    ).reset_index().round(2)
    print("Metrics by Membership Tier:")
    print(membership_group.to_string(index=False))
    print("\n")
    
    # Demographics and Category Popularity
    demographics_category = pd.crosstab(df['Category'], df['AgeGroup'], normalize='columns') * 100
    print("Product Category Preference by Age Group (in %):")
    print(demographics_category.round(1))
    print("\n" + "="*50 + "\n")

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(script_dir, "shopping_behavior_data.csv")
    
    output_dir = os.path.join(script_dir, "visualizations")
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    df = load_data(data_path)
    df_cleaned = clean_data(df)
    descriptive_statistics(df_cleaned)
    customer_segmentation_insights(df_cleaned)
    run_visualizations(df_cleaned, output_dir)
    print("EDA pipeline finished successfully!")

if __name__ == "__main__":
    main()
