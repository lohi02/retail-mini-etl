import pytest
import pandas as pd
import os
import tempfile
import sqlite3
from src.etl import transform, load, create_synthetic_orders, extract


@pytest.fixture
def sample_dataframe():
    """Create a sample DataFrame for testing"""
    data = {
        'order_id': ['ORD001', 'ORD002', 'ORD003', 'ORD004'],
        'order_date': ['2024-01-01', '2024-01-02', '2024-01-03', '2024-01-04'],
        'product': ['Laptop', 'Mouse', 'Keyboard', 'Monitor'],
        'quantity': [2, None, 1, 3],  # One missing quantity
        'unit_price': [999.99, 25.50, 49.99, 299.99]
    }
    return pd.DataFrame(data)


@pytest.fixture
def temp_directories():
    """Create temporary directories for testing"""
    with tempfile.TemporaryDirectory() as temp_dir:
        raw_dir = os.path.join(temp_dir, "data", "raw")
        processed_dir = os.path.join(temp_dir, "data", "processed")
        db_dir = os.path.join(temp_dir, "db")
        
        os.makedirs(raw_dir, exist_ok=True)
        os.makedirs(processed_dir, exist_ok=True)
        os.makedirs(db_dir, exist_ok=True)
        
        yield temp_dir, raw_dir, processed_dir, db_dir


def test_revenue_column_exists_and_non_negative(sample_dataframe):
    """Test that revenue column exists and has no negative values"""
    # Transform the data
    df_transformed = transform(sample_dataframe)
    
    # Check that revenue column exists
    assert 'revenue' in df_transformed.columns, "Revenue column should exist after transformation"
    
    # Check that all revenue values are non-negative
    assert (df_transformed['revenue'] >= 0).all(), "All revenue values should be non-negative"
    
    # Check specific revenue calculations
    expected_revenues = [2 * 999.99, 1 * 25.50, 1 * 49.99, 3 * 299.99]  # Missing quantity filled with 1
    actual_revenues = df_transformed['revenue'].tolist()
    
    for expected, actual in zip(expected_revenues, actual_revenues):
        assert abs(expected - actual) < 0.01, f"Expected revenue {expected}, got {actual}"


def test_missing_quantity_filled_with_one(sample_dataframe):
    """Test that missing quantity values are filled with 1"""
    # Transform the data
    df_transformed = transform(sample_dataframe)
    
    # Check that no quantity values are missing
    assert df_transformed['quantity'].isna().sum() == 0, "No quantity values should be missing after transformation"
    
    # Check that the missing value (None) was filled with 1
    original_quantities = sample_dataframe['quantity'].tolist()
    transformed_quantities = df_transformed['quantity'].tolist()
    
    # Find the index where original quantity was None
    for i, (orig, trans) in enumerate(zip(original_quantities, transformed_quantities)):
        if orig is None:
            assert trans == 1, f"Missing quantity should be filled with 1, got {trans}"
    
    # Check that quantity is integer type
    assert df_transformed['quantity'].dtype == 'int64', "Quantity should be converted to integer type"


def test_load_functionality(temp_directories):
    """Test that load function saves data to CSV and SQLite correctly"""
    temp_dir, raw_dir, processed_dir, db_dir = temp_directories
    
    # Create sample data
    data = {
        'order_id': ['ORD001', 'ORD002'],
        'order_date': ['2024-01-01', '2024-01-02'],
        'product': ['Laptop', 'Mouse'],
        'quantity': [2, 1],
        'unit_price': [999.99, 25.50],
        'revenue': [1999.98, 25.50]
    }
    df = pd.DataFrame(data)
    
    # Change to temp directory for load function
    original_cwd = os.getcwd()
    try:
        os.chdir(temp_dir)
        
        # Run load function
        load(df)
        
        # Check CSV file exists and has correct data
        csv_path = os.path.join(processed_dir, "orders_clean.csv")
        assert os.path.exists(csv_path), "CSV file should be created"
        
        df_csv = pd.read_csv(csv_path)
        assert len(df_csv) == 2, "CSV should have 2 rows"
        assert 'revenue' in df_csv.columns, "CSV should have revenue column"
        
        # Check SQLite database exists and has correct data
        db_path = os.path.join(db_dir, "orders.db")
        assert os.path.exists(db_path), "SQLite database should be created"
        
        conn = sqlite3.connect(db_path)
        df_db = pd.read_sql_query("SELECT * FROM orders_clean", conn)
        conn.close()
        
        assert len(df_db) == 2, "Database table should have 2 rows"
        assert 'revenue' in df_db.columns, "Database table should have revenue column"
        
    finally:
        os.chdir(original_cwd)


def test_create_synthetic_orders(temp_directories):
    """Test that synthetic orders are created correctly"""
    temp_dir, raw_dir, processed_dir, db_dir = temp_directories
    
    # Change to temp directory
    original_cwd = os.getcwd()
    try:
        os.chdir(temp_dir)
        
        # Run create_synthetic_orders
        create_synthetic_orders()
        
        # Check that orders.csv was created
        csv_path = os.path.join(raw_dir, "orders.csv")
        assert os.path.exists(csv_path), "Synthetic orders CSV should be created"
        
        # Check CSV structure
        df = pd.read_csv(csv_path)
        expected_columns = ['order_id', 'order_date', 'product', 'quantity', 'unit_price']
        assert list(df.columns) == expected_columns, f"CSV should have columns {expected_columns}"
        assert len(df) == 30, "CSV should have 30 rows"
        
        # Check that some quantities are missing (to simulate dirty data)
        missing_quantities = df['quantity'].isna().sum()
        assert missing_quantities > 0, "Should have some missing quantities to simulate dirty data"
        
    finally:
        os.chdir(original_cwd)


def test_extract_function(temp_directories):
    """Test that extract function reads data correctly"""
    temp_dir, raw_dir, processed_dir, db_dir = temp_directories
    
    # Change to temp directory
    original_cwd = os.getcwd()
    try:
        os.chdir(temp_dir)
        
        # Create test CSV file
        csv_path = os.path.join(raw_dir, "orders.csv")
        test_data = pd.DataFrame({
            'order_id': ['ORD001', 'ORD002'],
            'order_date': ['2024-01-01', '2024-01-02'],
            'product': ['Laptop', 'Mouse'],
            'quantity': [2, 1],
            'unit_price': [999.99, 25.50]
        })
        test_data.to_csv(csv_path, index=False)
        
        # Test extract function
        df = extract()
        
        assert len(df) == 2, "Extract should return 2 rows"
        assert list(df.columns) == ['order_id', 'order_date', 'product', 'quantity', 'unit_price']
        
    finally:
        os.chdir(original_cwd)
