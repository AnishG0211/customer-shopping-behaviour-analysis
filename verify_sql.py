import sqlite3
import pandas as pd
import os
import re

def load_csv_to_sqlite(csv_path, db_conn):
    """Loads CSV data into a SQLite database table named 'customer_shopping_data'."""
    print("Loading CSV into SQLite database...")
    df = pd.read_csv(csv_path)
    df.to_sql('customer_shopping_data', db_conn, if_exists='replace', index=False)
    print("Table 'customer_shopping_data' created and populated.")
    
    # Show database schema
    cursor = db_conn.cursor()
    cursor.execute("PRAGMA table_info(customer_shopping_data)")
    cols = cursor.fetchall()
    print("Schema details:")
    for col in cols:
        print(f" - {col[1]} ({col[2]})")
    print("="*60 + "\n")

def parse_sql_file(sql_path):
    """Reads the SQL file and splits it into individual queries."""
    with open(sql_path, 'r', encoding='utf-8') as f:
        sql_content = f.read()
        
    # Remove single line comments starting with --
    sql_clean = re.sub(r'--.*$', '', sql_content, flags=re.MULTILINE)
    
    # Split queries by semicolon
    raw_queries = sql_clean.split(';')
    
    queries = []
    current_title = "Query"
    query_count = 1
    
    # We want to match headers/titles in comments if possible to label outputs
    lines = sql_content.split('\n')
    titles = []
    temp_title = ""
    for line in lines:
        if line.strip().startswith('--'):
            # Check if it's a section header (e.g., "-- 1. OVERALL", "-- 2. SALES")
            match = re.search(r'--\s*(\d+\..*)$', line)
            if match:
                temp_title = match.group(1)
        elif line.strip() and not line.strip().startswith('--'):
            if temp_title:
                titles.append(temp_title)
                temp_title = ""
            elif not titles or len(titles) < query_count:
                # Default generic label if no header is found immediately before
                pass
                
    for query in raw_queries:
        query = query.strip()
        if query:
            # Clean up double spacing
            query = re.sub(r'\s+', ' ', query)
            queries.append(query)
            
    return queries

def execute_queries(queries, db_conn):
    """Executes each parsed SQL query and prints its output in a neat format."""
    cursor = db_conn.cursor()
    
    # Define query titles for output mapping
    titles = [
        "1. OVERALL sales & Order Volume KPIs",
        "2. SALES PERFORMANCE BY PRODUCT CATEGORY",
        "3. CUSTOMER DEMOGRAPHICS & SPENDING PROFILES (Top 10)",
        "4. MONTH-OVER-MONTH (MoM) SALES GROWTH",
        "5. DISCOUNT EFFECTIVENESS ANALYSIS",
        "6. MEMBERSHIP BENEFIT METRICS",
        "7. TOP 10 VALUABLE CUSTOMERS",
        "8. RFM SEGMENTATION (Recency, Frequency, Monetary) (Top 15)"
    ]
    
    for idx, query in enumerate(queries):
        title = titles[idx] if idx < len(titles) else f"Query {idx + 1}"
        print(f"Executing: {title}")
        print("-" * 60)
        
        try:
            # Read query results into pandas dataframe for pretty printing
            query_df = pd.read_sql_query(query, db_conn)
            print(query_df.to_string(index=False))
        except Exception as e:
            print(f"Error executing query: {e}")
            print(f"Offending Query:\n{query}")
            
        print("\n" + "="*60 + "\n")

def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_path = os.path.join(script_dir, "shopping_behavior_data.csv")
    sql_path = os.path.join(script_dir, "customer_analysis.sql")
    
    if not os.path.exists(csv_path):
        print("Error: shopping_behavior_data.csv not found. Please run generate_dataset.py first.")
        return
        
    if not os.path.exists(sql_path):
        print("Error: customer_analysis.sql not found.")
        return
        
    db_conn = sqlite3.connect(':memory:')
    
    load_csv_to_sqlite(csv_path, db_conn)
    queries = parse_sql_file(sql_path)
    print(f"Parsed {len(queries)} queries from {sql_path}.\n")
    execute_queries(queries, db_conn)
    
    db_conn.close()
    print("Verification complete!")

if __name__ == "__main__":
    main()
