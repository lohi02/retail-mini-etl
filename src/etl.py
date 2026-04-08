import pandas as pd
import sqlite3
import os
from datetime import datetime, timedelta
import random


def create_synthetic_orders():
    """Create synthetic orders data if it doesn't exist"""
    raw_data_path = "data/raw/orders.csv"
    
    if os.path.exists(raw_data_path):
        print(f"Raw data already exists at {raw_data_path}")
        return
    
    # Ensure data/raw directory exists
    os.makedirs("data/raw", exist_ok=True)
    
    # Generate synthetic data
    products = ["Laptop", "Mouse", "Keyboard", "Monitor", "Headphones", 
                "Webcam", "USB Hub", "External SSD", "Desk Lamp", "Phone Charger"]
    
    data = []
    base_date = datetime.now() - timedelta(days=30)
    
    for i in range(1, 31):
        order_date = base_date + timedelta(days=random.randint(0, 29))
        product = random.choice(products)
        quantity = random.choice([random.randint(1, 5), None, None])  # Some missing values
        unit_price = round(random.uniform(10.99, 999.99), 2)
        
        data.append({
            'order_id': f'ORD{i:03d}',
            'order_date': order_date.strftime('%Y-%m-%d'),
            'product': product,
            'quantity': quantity,
            'unit_price': unit_price
        })
    
    df = pd.DataFrame(data)
    df.to_csv(raw_data_path, index=False)
    print(f"Created synthetic orders data at {raw_data_path}")


def extract():
    """Extract data from raw CSV"""
    raw_data_path = "data/raw/orders.csv"
    
    if not os.path.exists(raw_data_path):
        raise FileNotFoundError(f"Raw data file not found: {raw_data_path}")
    
    df = pd.read_csv(raw_data_path)
    print(f"Extracted {len(df)} rows from {raw_data_path}")
    return df


def transform(df):
    """Transform the data"""
    # Fill missing quantity with 1
    df['quantity'] = df['quantity'].fillna(1)
    
    # Convert data types
    df['quantity'] = df['quantity'].astype(int)
    df['unit_price'] = df['unit_price'].astype(float)
    
    # Create revenue column
    df['revenue'] = df['quantity'] * df['unit_price']
    
    print("Transformed data:")
    print(f"- Filled missing quantities with 1")
    print(f"- Converted quantity to int, unit_price to float")
    print(f"- Created revenue column")
    
    return df


def load(df):
    """Load data to CSV and SQLite"""
    # Ensure directories exist
    os.makedirs("data/processed", exist_ok=True)
    os.makedirs("db", exist_ok=True)
    
    # Save to CSV
    processed_csv_path = "data/processed/orders_clean.csv"
    df.to_csv(processed_csv_path, index=False)
    print(f"Saved cleaned data to {processed_csv_path}")
    
    # Save to SQLite
    db_path = "db/orders.db"
    conn = sqlite3.connect(db_path)
    
    # Replace table if it exists
    df.to_sql('orders_clean', conn, if_exists='replace', index=False)
    conn.close()
    print(f"Saved cleaned data to SQLite database at {db_path}")


def calculate_kpis(df):
    """Calculate and print KPIs"""
    total_orders = len(df)
    total_revenue = df['revenue'].sum()
    top_product = df.groupby('product')['revenue'].sum().idxmax()
    
    print("\n=== KPIs ===")
    print(f"Total Orders: {total_orders}")
    print(f"Total Revenue: ${total_revenue:,.2f}")
    print(f"Top Product by Revenue: {top_product}")
    
    return {
        'total_orders': total_orders,
        'total_revenue': total_revenue,
        'top_product_by_revenue': top_product
    }


def run_etl():
    """Run the complete ETL pipeline"""
    print("Starting ETL pipeline...")
    
    # Create synthetic data if needed
    create_synthetic_orders()
    
    # Extract
    df = extract()
    
    # Transform
    df_clean = transform(df)
    
    # Load
    load(df_clean)
    
    # Calculate KPIs
    kpis = calculate_kpis(df_clean)
    
    print("ETL pipeline completed successfully!")
    return kpis


if __name__ == "__main__":
    run_etl()
