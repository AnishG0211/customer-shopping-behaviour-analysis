import csv
import random
import os
from datetime import datetime, timedelta

def generate_customer_data(num_customers=1500):
    """Generates unique profiles for a pool of customers."""
    locations = ["New York", "California", "Texas", "Illinois", "Florida", "Washington", "Colorado"]
    genders = ["Male", "Female", "Non-Binary"]
    membership_tiers = ["None", "Bronze", "Silver", "Gold"]
    membership_weights = [0.45, 0.25, 0.20, 0.10] # Most have no membership, fewer are Gold
    
    customers = []
    for i in range(1, num_customers + 1):
        cust_id = f"CUST{i:04d}"
        age = int(random.triangular(18, 70, 35)) # Distribution skewed towards middle-aged
        gender = random.choices(genders, weights=[0.48, 0.48, 0.04])[0]
        location = random.choices(locations, weights=[0.25, 0.25, 0.15, 0.12, 0.11, 0.06, 0.06])[0]
        membership = random.choices(membership_tiers, weights=membership_weights)[0]
        
        # Age-based and membership-based income estimates (influences purchase amount)
        base_income = random.randint(30000, 120000)
        if age > 30 and age < 55:
            base_income += 25000
        if membership == "Gold":
            base_income += 30000
        elif membership == "Silver":
            base_income += 15000
            
        customers.append({
            "CustomerID": cust_id,
            "Age": age,
            "Gender": gender,
            "Location": location,
            "MembershipType": membership,
            "Income": base_income
        })
    return customers

def generate_transactions(customers, num_transactions=7500):
    """Generates transaction history for the customer pool with realistic trends."""
    categories = ["Electronics", "Apparel", "Home & Kitchen", "Beauty", "Sports & Outdoors"]
    payment_methods = ["Credit Card", "Debit Card", "PayPal", "Cash"]
    
    # Date range: Jan 1, 2024 to May 31, 2025
    start_date = datetime(2024, 1, 1)
    end_date = datetime(2025, 5, 31)
    date_delta = (end_date - start_date).days
    
    transactions = []
    
    for i in range(1, num_transactions + 1):
        txn_id = f"TXN{100000 + i}"
        customer = random.choice(customers)
        cust_id = customer["CustomerID"]
        age = customer["Age"]
        membership = customer["MembershipType"]
        income = customer["Income"]
        
        # Determine Purchase Date (add seasonality peaks: Nov/Dec and May)
        while True:
            random_days = random.randint(0, date_delta)
            txn_date = start_date + timedelta(days=random_days)
            month = txn_date.month
            
            # Holiday season (Nov, Dec) and Spring season (May) have higher traffic
            peak_chance = random.random()
            if month in [11, 12] and peak_chance > 0.15: # 85% approval
                break
            elif month == 5 and peak_chance > 0.3: # 70% approval
                break
            elif peak_chance > 0.5: # 50% approval for regular months
                break
                
        # Category preference based on age and income
        if age < 30:
            category_weights = [0.35, 0.35, 0.10, 0.12, 0.08] # More Electronics, Apparel
        elif age > 50:
            category_weights = [0.15, 0.15, 0.35, 0.15, 0.20] # More Home & Kitchen, Sports
        else:
            category_weights = [0.25, 0.25, 0.20, 0.15, 0.15] # Balanced
            
        category = random.choices(categories, weights=category_weights)[0]
        
        # Base Price by Category
        if category == "Electronics":
            base_price = random.uniform(150, 1200)
        elif category == "Apparel":
            base_price = random.uniform(15, 180)
        elif category == "Home & Kitchen":
            base_price = random.uniform(25, 450)
        elif category == "Beauty":
            base_price = random.uniform(10, 120)
        else: # Sports & Outdoors
            base_price = random.uniform(20, 350)
            
        # Adjust price based on customer income (wealthier spend slightly more per item)
        price_modifier = 1.0 + (income - 30000) / 200000 * 0.2
        price = round(base_price * price_modifier, 2)
        
        quantity = random.choices([1, 2, 3, 4, 5], weights=[0.55, 0.25, 0.12, 0.05, 0.03])[0]
        subtotal = round(price * quantity, 2)
        
        # Discount logic based on membership level
        discount_applied = "No"
        discount_pct = 0.0
        promo_code = "No"
        
        if membership == "Gold":
            discount_applied = "Yes" if random.random() < 0.7 else "No"
            discount_pct = round(random.choice([0.10, 0.15, 0.20, 0.25]), 2) if discount_applied == "Yes" else 0.0
        elif membership == "Silver":
            discount_applied = "Yes" if random.random() < 0.5 else "No"
            discount_pct = round(random.choice([0.05, 0.10, 0.15]), 2) if discount_applied == "Yes" else 0.0
        elif membership == "Bronze":
            discount_applied = "Yes" if random.random() < 0.3 else "No"
            discount_pct = round(random.choice([0.05, 0.10]), 2) if discount_applied == "Yes" else 0.0
        else: # None
            discount_applied = "Yes" if random.random() < 0.15 else "No"
            discount_pct = 0.05 if discount_applied == "Yes" else 0.0
            
        if discount_applied == "Yes" and random.random() < 0.8:
            promo_code = "Yes"
            
        discount_amount = round(subtotal * discount_pct, 2)
        final_amount = round(subtotal - discount_amount, 2)
        
        # Payment Method based on purchase size
        if final_amount > 500:
            pay_weights = [0.70, 0.15, 0.13, 0.02] # High amounts = Credit Card
        else:
            pay_weights = [0.35, 0.35, 0.20, 0.10]
        payment_method = random.choices(payment_methods, weights=pay_weights)[0]
        
        # Satisfaction rating correlated with discount & membership
        sat_weights = [0.05, 0.05, 0.20, 0.40, 0.30] # default general positive
        if discount_applied == "Yes":
            sat_weights = [0.02, 0.03, 0.10, 0.40, 0.45] # more satisfied with discounts
        elif final_amount > 800 and discount_applied == "No":
            sat_weights = [0.15, 0.15, 0.25, 0.30, 0.15] # slightly lower rating for expensive full price items
            
        satisfaction = random.choices([1, 2, 3, 4, 5], weights=sat_weights)[0]
        
        transactions.append({
            "TransactionID": txn_id,
            "CustomerID": cust_id,
            "Age": age,
            "Gender": customer["Gender"],
            "Location": customer["Location"],
            "MembershipType": membership,
            "PurchaseDate": txn_date.strftime("%Y-%m-%d"),
            "Category": category,
            "ProductPrice": price,
            "Quantity": quantity,
            "Subtotal": subtotal,
            "DiscountApplied": discount_applied,
            "DiscountPercent": discount_pct,
            "DiscountAmount": discount_amount,
            "FinalAmount": final_amount,
            "PaymentMethod": payment_method,
            "SatisfactionRating": satisfaction,
            "PromoCodeUsed": promo_code
        })
        
    # Sort transactions by date
    transactions.sort(key=lambda x: x["PurchaseDate"])
    return transactions

def main():
    print("Initializing synthetic dataset generation...")
    # Seed for reproducibility
    random.seed(42)
    
    # 1,200 unique customers, 8,000 transactions
    customers = generate_customer_data(1200)
    transactions = generate_transactions(customers, 8000)
    
    output_dir = os.path.dirname(os.path.abspath(__file__))
    output_file = os.path.join(output_dir, "shopping_behavior_data.csv")
    
    headers = [
        "TransactionID", "CustomerID", "Age", "Gender", "Location", 
        "MembershipType", "PurchaseDate", "Category", "ProductPrice", 
        "Quantity", "Subtotal", "DiscountApplied", "DiscountPercent", 
        "DiscountAmount", "FinalAmount", "PaymentMethod", "SatisfactionRating", 
        "PromoCodeUsed"
    ]
    
    with open(output_file, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(transactions)
        
    print(f"Dataset generation complete! Generated {len(transactions)} rows.")
    print(f"File saved to: {output_file}")

if __name__ == "__main__":
    main()
