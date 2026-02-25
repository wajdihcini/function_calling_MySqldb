#!/usr/bin/env python3
"""
Bootstrap script to set up MySQL database, create products table, and load sample data.
"""
import os
import csv
import sys
import mysql.connector
from mysql.connector import Error

# MySQL configuration from environment or defaults
MYSQL_HOST = os.getenv('MYSQL_HOST', 'localhost')
MYSQL_PORT = int(os.getenv('MYSQL_PORT', 3306))
MYSQL_USER = os.getenv('MYSQL_USER', 'root')
MYSQL_PASSWORD = os.getenv('MYSQL_PASSWORD', '')
MYSQL_DATABASE = os.getenv('MYSQL_DATABASE', 'products_db')
CSV_FILE = 'products.csv'

def create_database():
    """Create the database if it doesn't exist."""
    try:
        # Connect to MySQL server (without specifying database)
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD
        )
        cur = conn.cursor()
        
        print(f"[1/3] Creating database '{MYSQL_DATABASE}'...")
        cur.execute(f"CREATE DATABASE IF NOT EXISTS {MYSQL_DATABASE}")
        print(f"✓ Database '{MYSQL_DATABASE}' ready.")
        
        cur.close()
        conn.close()
    except Error as e:
        print(f"✗ Error creating database: {e}")
        sys.exit(1)

def create_table():
    """Create the products table."""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        cur = conn.cursor()
        
        print(f"[2/3] Creating 'products' table...")
        create_table_query = """
        CREATE TABLE IF NOT EXISTS products (
            product_id INT PRIMARY KEY AUTO_INCREMENT,
            product_name VARCHAR(255) NOT NULL,
            category VARCHAR(100),
            price DECIMAL(10, 2),
            stock INT DEFAULT 0,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
        cur.execute(create_table_query)
        conn.commit()
        print("✓ Table 'products' created.")
        
        cur.close()
        conn.close()
    except Error as e:
        print(f"✗ Error creating table: {e}")
        sys.exit(1)

def load_csv_data():
    """Load sample data from CSV file."""
    if not os.path.exists(CSV_FILE):
        print(f"✗ CSV file '{CSV_FILE}' not found.")
        sys.exit(1)
    
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        cur = conn.cursor()
        
        print(f"[3/3] Loading data from '{CSV_FILE}'...")
        
        # Clear existing data
        cur.execute("TRUNCATE TABLE products")
        conn.commit()
        
        # Read CSV and insert data
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            csv_reader = csv.DictReader(f)
            insert_count = 0
            for row in csv_reader:
                insert_query = """
                INSERT INTO products (product_id, product_name, category, price, stock, description)
                VALUES (%s, %s, %s, %s, %s, %s)
                """
                values = (
                    int(row['product_id']),
                    row['product_name'],
                    row['category'],
                    float(row['price']),
                    int(row['stock']),
                    row['description']
                )
                cur.execute(insert_query, values)
                insert_count += 1
        
        conn.commit()
        print(f"✓ Loaded {insert_count} rows into products table.")
        
        cur.close()
        conn.close()
    except Error as e:
        print(f"✗ Error loading CSV data: {e}")
        sys.exit(1)

def test_connection():
    """Test the database connection and verify data."""
    try:
        conn = mysql.connector.connect(
            host=MYSQL_HOST,
            port=MYSQL_PORT,
            user=MYSQL_USER,
            password=MYSQL_PASSWORD,
            database=MYSQL_DATABASE
        )
        cur = conn.cursor()
        
        print("\n" + "="*60)
        print("CONNECTION TEST & DATA VERIFICATION")
        print("="*60)
        
        # Test 1: Connection successful
        print(f"✓ Connected to MySQL at {MYSQL_HOST}:{MYSQL_PORT}")
        print(f"✓ Using database: {MYSQL_DATABASE}")
        
        # Test 2: Count rows
        cur.execute("SELECT COUNT(*) FROM products")
        count = cur.fetchone()[0]
        print(f"✓ Total products in database: {count}")
        
        # Test 3: Show sample data
        print("\nSample data (first 3 products):")
        cur.execute("SELECT product_id, product_name, category, price, stock FROM products LIMIT 3")
        for row in cur.fetchall():
            print(f"  - ID {row[0]}: {row[1]} ({row[2]}) - ${row[3]:.2f} - Stock: {row[4]}")
        
        # Test 4: Sample query
        print("\nSample query: Products in price range $100-$500:")
        cur.execute("""
            SELECT product_name, price, stock 
            FROM products 
            WHERE price BETWEEN 100 AND 500 
            ORDER BY price DESC
        """)
        for row in cur.fetchall():
            print(f"  - {row[0]}: ${row[1]:.2f} (stock: {row[2]})")
        
        print("\n" + "="*60)
        print("✓ ALL TESTS PASSED - Database is ready!")
        print("="*60)
        
        cur.close()
        conn.close()
    except Error as e:
        print(f"✗ Connection test failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    print("MySQL Database Setup & Data Load")
    print("=" * 60)
    print(f"Target: {MYSQL_HOST}:{MYSQL_PORT}/{MYSQL_DATABASE}")
    print("=" * 60 + "\n")
    
    create_database()
    create_table()
    load_csv_data()
    test_connection()
