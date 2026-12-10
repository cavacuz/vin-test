#!/usr/bin/env python3
import sqlite3

conn = sqlite3.connect('/home/cavacuz/orca/workspaces/vin-test/albacore/auto_ref.db')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables in database:")
for t in tables:
    print(f"  - {t[0]}")

# Check customers
cursor.execute("SELECT * FROM customers")
customers = cursor.fetchall()
print("\nCustomers in database:")
for c in customers:
    print(f"  {c}")

# Check lookups
cursor.execute("SELECT * FROM vin_lookups")
lookups = cursor.fetchall()
print("\nVIN Lookups in database:")
for l in lookups:
    print(f"  {l}")

conn.close()
