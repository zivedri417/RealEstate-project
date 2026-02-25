import requests
from bs4 import BeautifulSoup

def fetch_top_states_data():
    """
    Fetches real estate data from external sources.
    For now, it returns mock data to simulate the structure.
    """
    
    # Placeholder for real scraping logic
    # response = requests.get('TARGET_URL')
    # soup = BeautifulSoup(response.content, 'html.parser')
    
    # Mock data moved from Frontend to Backend
    return [
        {"state": "Texas", "yield": "8.5%", "cost": "$250k", "rent": "$1,800", "reno": "$25k"},
        {"state": "Florida", "yield": "7.2%", "cost": "$320k", "rent": "$2,100", "reno": "$15k"},
        {"state": "Ohio", "yield": "9.1%", "cost": "$180k", "rent": "$1,400", "reno": "$30k"},
        {"state": "Georgia", "yield": "7.8%", "cost": "$275k", "rent": "$1,950", "reno": "$20k"},
        {"state": "Tennessee", "yield": "7.5%", "cost": "$290k", "rent": "$2,000", "reno": "$18k"},
    ]
