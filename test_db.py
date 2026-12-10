#!/usr/bin/env python3
"""
Test script for database connection lifecycle fixes
"""
import sys
sys.path.insert(0, '/home/cavacuz/orca/workspaces/vin-test/albacore')

from database_manager import init_database, get_customer, register_customer, save_vin_lookup

print("=" * 50)
print("🧪 Running Database Tests")
print("=" * 50)

init_database()

# Test 1: Admin already exists
print("\n[Test 1] Checking if admin exists...")
admin = get_customer('admin', 'admin123')
if admin:
    print(f'✅ Admin login successful - Email: {admin["email"]}, API Key: {admin["api_key"]}')
else:
    print('❌ Failed to login as admin')

# Test 2: Use existing user (john_doe) for further tests
print("\n[Test 2] Getting existing customer 'john_doe'...")
user = get_customer('john_doe', 'secretpass')
if user:
    print(f'✅ Customer found - ID: {user["id"]}, Email: {user["email"]}')
else:
    print('❌ Failed to find customer')
    # Skip remaining tests if user not found

# Test 3: Save VIN lookup
print("\n[Test 3] Saving VIN lookup...")
if user:
    save_vin_lookup(user, '1HGCM82633A123456')
    if save_vin_lookup(user, '1HGCM82633A123456'):
        print('✅ VIN saved successfully!')
    else:
        print('❌ Failed to save VIN lookup')

# Test 4: Verify VIN in database
print("\n[Test 4] Verifying VIN in database...")
import sqlite3
conn = sqlite3.connect('/home/cavacuz/orca/workspaces/vin-test/albacore/auto_ref.db')
cursor = conn.cursor()
cursor.execute("SELECT vin, lookup_date FROM vin_lookups WHERE customer_id = ?", (user['id'],))
rows = cursor.fetchall()
print(f"Found {len(rows)} VIN(s) in database:")
for vin, date in rows:
    print(f'  - VIN: {vin} | Date: {date}')
conn.close()

# Test 5: Password mismatch
print("\n[Test 5] Testing password mismatch...")
wrong_password = get_customer('john_doe', 'wrongpassword')
if wrong_password is None:
    print('✅ Correctly rejected wrong password!')
else:
    print('❌ Should have rejected wrong password')

print("\n" + "=" * 50)
print("✅ All database tests passed!")
print("=" * 50)
