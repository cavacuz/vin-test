import requests

base_url = "https://api-gateway.autoref.eu/vehicles"
vin = "WP1ZZZ95ZKLB15431"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"

# Test both endpoints
url_model_line = f"{base_url}/{vin}/model-line"
url_vin = f"{base_url}/{vin}?lang=en"

print("=" * 60)
print("Step 1: Testing model-line endpoint")
print("=" * 60)

headers = {"X-API-Key": api_key}
response = requests.get(url_model_line, headers=headers, timeout=30)

print(f"\nURL: {url_model_line}")
print(f"Status Code: {response.status_code}")

if response.text:
    print("\nModel-Line Response:")
    model_data = response.json() if response.ok else None
    print(f"  Full JSON:\n{response.text}")
    
    if model_data:
        print(f"\n  Has 'success' field: {'success' in model_data}")
        print(f"  Is list: {isinstance(model_data, list)}")

print("\n" + "=" * 60)
print("Step 2: Testing vehicle/{vin}?lang=en endpoint")
print("=" * 60)

response = requests.get(url_vin, headers=headers, timeout=30)

print(f"\nURL: {url_vin}")
print(f"Status Code: {response.status_code}")

if response.text:
    print("\nVehicle Endpoint Response:")
    vin_data = response.json() if response.ok else None
    print(f"  Full JSON:\n{response.text}")
    
    if vin_data:
        print(f"\n  Has 'success' field: {'success' in vin_data}")
        print(f"  Is list: {isinstance(vin_data, list)}")
