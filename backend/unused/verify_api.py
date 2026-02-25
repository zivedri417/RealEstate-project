import os
import requests
from dotenv import load_dotenv

# Force reload of .env
load_dotenv(override=True)

API_KEY = os.getenv("RENTCAST_API_KEY")

print(f"Loaded Key: {API_KEY}")

if not API_KEY or "YOUR_API_KEY" in API_KEY:
    print("ERROR: Invalid API Key format in .env")
    exit(1)

url = "https://api.rentcast.io/v1/markets"
headers = {"X-Api-Key": API_KEY}
# Test with a known working zip code (Austin, TX)
params = {"zipCode": "78701", "historyRange": 1}

try:
    print(f"Sending request to {url}...")
    response = requests.get(url, headers=headers, params=params)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text[:500]}...") # Print first 500 chars
except Exception as e:
    print(f"Exception: {e}")
