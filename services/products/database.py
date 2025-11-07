"""
Database Module - Product Catalog
==================================

Simple SQLite database with product catalog.
Instrumented with OpenTelemetry SQLite3Instrumentor.
"""

import sqlite3
import logging
import os
from contextlib import contextmanager
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

# Database file location
DB_PATH = os.getenv("DB_PATH", "/tmp/products.db")


@contextmanager
def get_db_connection():
    """
    Context manager for database connections.
    The SQLite3Instrumentor will automatically trace these connections!
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_database() -> None:
    """
    Initialize the database schema and load sample data.
    """
    logger.info(f"Initializing database at {DB_PATH}")
    
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Create products table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                category TEXT,
                stock INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Check if we already have data
        cursor.execute("SELECT COUNT(*) FROM products")
        count = cursor.fetchone()[0]
        
        if count == 0:
            # Load sample products
            logger.info("Loading sample products...")
            sample_products = [
                {
                    "product_id": "prod_1",
                    "name": "MacBook Pro 16\"",
                    "description": "Powerful laptop for developers",
                    "price": 2499.99,
                    "category": "electronics",
                    "stock": 15
                },
                {
                    "product_id": "prod_2",
                    "name": "Ergonomic Keyboard",
                    "description": "Mechanical keyboard with cherry MX switches",
                    "price": 149.99,
                    "category": "electronics",
                    "stock": 50
                },
                {
                    "product_id": "prod_3",
                    "name": "USB-C Hub",
                    "description": "7-in-1 USB-C hub with 4K HDMI",
                    "price": 79.99,
                    "category": "electronics",
                    "stock": 100
                },
                {
                    "product_id": "prod_4",
                    "name": "Wireless Mouse",
                    "description": "Logitech MX Master 3S",
                    "price": 99.99,
                    "category": "electronics",
                    "stock": 75
                },
                {
                    "product_id": "prod_5",
                    "name": "Monitor 27\" 4K",
                    "description": "Dell UltraSharp 27\" 4K monitor",
                    "price": 599.99,
                    "category": "electronics",
                    "stock": 20
                },
                {
                    "product_id": "prod_6",
                    "name": "Laptop Stand",
                    "description": "Adjustable aluminum laptop stand",
                    "price": 49.99,
                    "category": "accessories",
                    "stock": 200
                },
                {
                    "product_id": "prod_7",
                    "name": "Webcam HD",
                    "description": "1080p webcam with autofocus",
                    "price": 129.99,
                    "category": "electronics",
                    "stock": 45
                },
                {
                    "product_id": "prod_8",
                    "name": "Desk Lamp LED",
                    "description": "Adjustable LED desk lamp with USB charging",
                    "price": 39.99,
                    "category": "accessories",
                    "stock": 150
                },
            ]
            
            for product in sample_products:
                cursor.execute("""
                    INSERT INTO products (product_id, name, description, price, category, stock)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (
                    product["product_id"],
                    product["name"],
                    product["description"],
                    product["price"],
                    product["category"],
                    product["stock"]
                ))
            
            logger.info(f"✅ Loaded {len(sample_products)} sample products")
        else:
            logger.info(f"✅ Database already contains {count} products")


def get_all_products() -> List[Dict[str, Any]]:
    """
    Get all products from the database.
    This query will be automatically traced by SQLite3Instrumentor!
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT product_id, name, description, price, category, stock
            FROM products
            ORDER BY name
        """)
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def get_product_by_id(product_id: str) -> Optional[Dict[str, Any]]:
    """
    Get a specific product by ID.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT product_id, name, description, price, category, stock
            FROM products
            WHERE product_id = ?
        """, (product_id,))
        
        row = cursor.fetchone()
        return dict(row) if row else None


def search_products(query: str) -> List[Dict[str, Any]]:
    """
    Search products by name or description.
    Demonstrates a slightly more complex query for tracing.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Use LIKE for simple text search
        search_term = f"%{query}%"
        
        cursor.execute("""
            SELECT product_id, name, description, price, category, stock
            FROM products
            WHERE name LIKE ? OR description LIKE ? OR category LIKE ?
            ORDER BY 
                CASE 
                    WHEN name LIKE ? THEN 1
                    WHEN category LIKE ? THEN 2
                    ELSE 3
                END,
                name
        """, (search_term, search_term, search_term, search_term, search_term))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def get_products_by_category(category: str) -> List[Dict[str, Any]]:
    """
    Get products filtered by category.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute("""
            SELECT product_id, name, description, price, category, stock
            FROM products
            WHERE category = ?
            ORDER BY name
        """, (category,))
        
        rows = cursor.fetchall()
        return [dict(row) for row in rows]


def update_product_stock(product_id: str, quantity_change: int) -> bool:
    """
    Update product stock (for checkout simulation).
    Returns True if successful, False if insufficient stock.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Get current stock
        cursor.execute("SELECT stock FROM products WHERE product_id = ?", (product_id,))
        row = cursor.fetchone()
        
        if not row:
            return False
        
        current_stock = row[0]
        new_stock = current_stock + quantity_change
        
        if new_stock < 0:
            logger.warning(f"Insufficient stock for {product_id}")
            return False
        
        # Update stock
        cursor.execute("""
            UPDATE products
            SET stock = ?
            WHERE product_id = ?
        """, (new_stock, product_id))
        
        logger.info(f"Updated stock for {product_id}: {current_stock} -> {new_stock}")
        return True



