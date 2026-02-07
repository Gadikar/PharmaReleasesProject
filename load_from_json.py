#!/usr/bin/env python3


import json
import mysql.connector
from pathlib import Path

# MySQL configuration
DB_CONFIG = {
    'host': 'localhost',
    'database': 'pressreleases',
    'user': 'root',
    'password': 'Raag@Lalat23',  
    'port': 3306
}

def load_to_mysql():
    json_file = Path(r"C:\pharmaHackathon\pharma_data.json")
    # Load JSON data
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            releases = json.load(f)
    except FileNotFoundError:
        print(f"Error: File not found at {json_file}")
        return
    
    print(f"Loaded {len(releases)} press releases from {json_file}\n")
    
    # Connect to MySQL
    conn = mysql.connector.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    # Insert data
    inserted = 0
    for i, r in enumerate(releases, 1):
        try:
            cur.execute("""
                INSERT INTO pharma (id, company, title, url, published_date, category)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE id=id
            """, (i, r['company'], r['title'], r['url'], r['published_date'], r['category']))
            
            if cur.rowcount > 0:
                inserted += 1
        except Exception as e:
            print(f"Error inserting record {i}: {e}")
    
    conn.commit()
    
    # Show results
    cur.execute("SELECT COUNT(*) FROM pharma")
    total = cur.fetchone()[0]
    
    print(f"✓ Inserted {inserted} new records")
    print(f"✓ Total in database: {total}\n")
    
    # Show sample data
    cur.execute("""
        SELECT company, published_date, title, category
        FROM pharma
        ORDER BY published_date DESC
        LIMIT 5
    """)
    
    print("Recent press releases:")
    for row in cur.fetchall():
        print(f"\n  {row[1]} | {row[0]} | {row[3]}")
        print(f"  {row[2][:70]}...")
    
    cur.close()
    conn.close()
    
    print("\n✓ Data loaded successfully!")

if __name__ == "__main__":
    try:
        load_to_mysql()
    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        print("\nMake sure:")
        print("  1. MySQL is running")
        print("  2. Database 'pharma_intel' exists")
        print("  3. Table 'pharma' is created")
        print("  4. Update DB_CONFIG with correct credentials")