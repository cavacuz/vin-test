#!/usr/bin/env python3
"""Debug Step 2 and Step 3 API responses"""

import requests
import json

vin = "WP1ZZZ95ZKLB15431"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"
base_url = "https://api-gateway.autoref.eu/"

print("=" * 70)
print("DEBUGGING API RESPONSE STRUCTURES")
print("=" * 70)

# Step 1: Model line
url_model_line = f"{base_url.strip('/')}/{vin}/model-line"
print(f"\nStep 1 URL: {url_model_line}")
response = requests.get(url_model_line, headers={"X-API-Key": api_key}, timeout=30)
data = response.json()
if isinstance(data, list):
    data = data[0]
print("Step 1 Response:", json.dumps(data, indent=2))

# Step 2: Search by VIN
url_vin = f"{base_url.strip('/')}/{vin}?lang=en"
print(f"\nStep 2 URL: {url_vin}")
response = requests.get(url_vin, headers={"X-API-Key": api_key}, timeout=30)
data = response.json()
if isinstance(data, list):
    print(f"\nFound {len(data)} vehicle records")
    if len(data) > 0:
        record = data[0]
        print("Step 2 First Record Keys:", list(record.keys()))
        print("\nStep 2 First Record:")
        print(json.dumps(record, indent=2))
