import os
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("RENTCAST_API_KEY")
BASE_URL = "https://api.rentcast.io/v1/markets"

# Mapping states to representative Zip Codes for MVP
# In a full app, we would scan multiple zips or use a more aggregate endpoint if available.
TARGET_MARKETS = [
    {"state": "Texas", "zip": "78701", "city": "Austin"},
    {"state": "Florida", "zip": "33101", "city": "Miami"},
    {"state": "Ohio", "zip": "43215", "city": "Columbus"},
    {"state": "Georgia", "zip": "30303", "city": "Atlanta"},
    {"state": "Tennessee", "zip": "37201", "city": "Nashville"},
    {"state": "Alabama", "zip": "35203", "city": "Birmingham"},
    {"state": "Indiana", "zip": "46204", "city": "Indianapolis"},
    {"state": "North Carolina", "zip": "28202", "city": "Charlotte"}
]

def get_market_data(zip_code):
    """
    Fetches market data for a specific zip code.
    """
    headers = {"X-Api-Key": API_KEY}
    params = {
        "zipCode": zip_code,
        "historyRange": 1
    }
    
    try:
        response = requests.get(BASE_URL, headers=headers, params=params)
        response.raise_for_status()
        data = response.json()
        
        # Structure is usually a direct object now based on my test: {"id": "...", "rentalData": {...}, "saleData": {...}}
        # But let's check keys carefully.
        
        avg_rent = 0
        avg_price = 0
        
        # Safely access rental data
        if "rentalData" in data and data["rentalData"]:
            avg_rent = data["rentalData"].get("averageRent", 0)
            
        # Safely access sale data
        if "saleData" in data and data["saleData"]:
            avg_price = data["saleData"].get("averagePrice", 0)
            
        return {
            "rent": avg_rent,
            "price": avg_price
        }
        
    except Exception as e:
        print(f"Error fetching data for zip {zip_code}: {e}")
        return None

# ... imports ...

# TOGGLE THIS TO 'False' to use real API data
USE_MOCK_DATA = True

# ... existing constants ...

def get_top_yield_states(limit=5):
    """
    Iterates through target markets, fetches data, calculates yield, and returns top sorted results.
    """
    if USE_MOCK_DATA:
        print("DEBUG: Using Mock Data (USE_MOCK_DATA = True)")
        return [
            {"state": "Texas (Austin)", "yield": "8.52%", "cost": "$450,000", "rent": "$3,200", "reno": "N/A"},
            {"state": "Florida (Miami)", "yield": "7.8%", "cost": "$550,000", "rent": "$3,600", "reno": "N/A"},
            {"state": "Ohio (Columbus)", "yield": "9.1%", "cost": "$280,000", "rent": "$2,100", "reno": "N/A"},
            {"state": "Georgia (Atlanta)", "yield": "7.5%", "cost": "$380,000", "rent": "$2,400", "reno": "N/A"},
            {"state": "Tennessee (Nashville)", "yield": "6.9%", "cost": "$420,000", "rent": "$2,450", "reno": "N/A"},
        ]

    results = []
    
    # Mock fallback if no API key is set properly (safety check)
    if not API_KEY or "YOUR_API_KEY" in API_KEY:
        # ... logic ...

    for market in TARGET_MARKETS:
        data = get_market_data(market["zip"])
        
        if data and data["rent"] and data["price"] and data["price"] > 0:
            monthly_rent = data["rent"]
            property_price = data["price"]
            
            gross_yield = (monthly_rent * 12) / property_price
            yield_percent = round(gross_yield * 100, 2)
            
            results.append({
                "state": f"{market['state']} ({market['city']})",
                "yield": f"{yield_percent}%",
                "cost": f"${property_price:,.0f}",
                "rent": f"${monthly_rent:,.0f}",
                "reno": "N/A"
            })
    
    # Sort by yield (descending)
    results.sort(key=lambda x: float(x["yield"].strip('%')), reverse=True)
    
    return results[:limit]
