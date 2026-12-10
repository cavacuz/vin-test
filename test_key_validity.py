#!/usr/bin/env python3
"""Test API key validity with CORRECT URL format (from official docs)"""

import requests
import json

# Using a known VIN from AutoRef's public search history
vin = "WBA11AL010"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmVZ4lKTky05"

# Step 2: Vehicles/{vin} endpoint - CORRECT URL from official docs
url_vin = f"https://api.autoref.eu/vehicles/{vin}?lang=en"
print(f"Testing VIN: {vin}")
print(f"Step 2 - URL: {url_vin}\n")

headers = {"X-API-Key": api_key}
response = requests.get(url_vin, headers=headers, timeout=30)
print(f"Status Code: {response.status_code}")
data = response.json()
print(json.dumps(data, indent=2))
