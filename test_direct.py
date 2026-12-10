import requests

base_url = "https://api-gateway.autoref.eu/vehicles"
vin = "WP1ZZZ95ZKLB15431"
api_key = "MaLV7JNaeQ3S34n3Pi8iq3yyafVmWmVZ4lKTky05"

url = f"{base_url}/{vin}/model-line"

print(f"Testing direct API call to: {url}\n")

headers = {"X-API-Key": api_key}
response = requests.get(url, headers=headers, timeout=30)

print(f"Status Code: {response.status_code}")
if response.text:
    print(f"\nResponse Text:\n{response.text[:1000]}")
