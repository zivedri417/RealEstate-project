import pandas as pd
import os
import sys

# Paths (hardcoded as per previous steps)
PRICES_FILE = '/Users/ziv/Downloads/RDC_Inventory_Core_Metrics_Zip.csv'
RENTS_FILE = '/Users/ziv/Downloads/Zip_zori_uc_sfrcondomfr_sm_month.csv'

# Mapping
US_STATES_MAPPING = {
    "TX": "Texas", "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
    "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri",
    "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
    "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "UT": "Utah", "VT": "Vermont",
    "VA": "Virginia", "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
    "DC": "District of Columbia"
}

def debug_search(query):
    print(f"--- Debugging Query: '{query}' ---")
    
    if not os.path.exists(PRICES_FILE):
        print(f"Prices file not found: {PRICES_FILE}")
        return
    if not os.path.exists(RENTS_FILE):
        print(f"Rents file not found: {RENTS_FILE}")
        return

    # 1. Rents
    print("Loading Rents...")
    df_rents = pd.read_csv(RENTS_FILE, dtype={'RegionName': str})
    print(f"Rents Raw Shape: {df_rents.shape}")
    
    # Identify Rent Columns
    non_date_cols = [c for c in df_rents.columns if '20' not in c]
    date_cols = [c for c in df_rents.columns if c not in non_date_cols]
    latest_date_col = date_cols[-1]
    print(f"Latest Rent Date: {latest_date_col}")
    
    df_rents = df_rents[['RegionName', 'StateName', 'City', latest_date_col]].rename(columns={
        'RegionName': 'ZipCode',
        'StateName': 'StateAbbr',
        latest_date_col: 'AverageRent'
    })
    
    # Map State
    df_rents['StateFull'] = df_rents['StateAbbr'].map(US_STATES_MAPPING).fillna(df_rents['StateAbbr'])
    print("Rents Example:")
    print(df_rents[['ZipCode', 'StateAbbr', 'StateFull']].head())

    # 2. Prices
    print("\nLoading Prices...")
    # Read only first few rows to check if needed, but read all for logic check
    df_prices = pd.read_csv(PRICES_FILE, dtype={'postal_code': str})
    print(f"Prices Raw Shape: {df_prices.shape}")
    
    latest_month = df_prices['month_date_yyyymm'].max()
    print(f"Latest Price Month: {latest_month}")
    df_prices = df_prices[df_prices['month_date_yyyymm'] == latest_month]
    
    # Rename
    price_cols = {
        'postal_code': 'ZipCode',
        'median_listing_price': 'AveragePrice',
        'price_reduced_share': 'PriceReducedShare'
    }
    df_prices = df_prices.rename(columns=price_cols)
    print("Prices Example:")
    print(df_prices['ZipCode'].head())

    # 3. Merge
    print("\nMerging...")
    merged = pd.merge(df_prices, df_rents, on='ZipCode', how='inner')
    print(f"Merged Shape: {merged.shape}")
    
    if merged.empty:
        print("CRITICAL: Merged dataframe is empty! ZipCodes not matching?")
        print(f"Sample Rent Zips: {df_rents['ZipCode'].head().tolist()}")
        print(f"Sample Price Zips: {df_prices['ZipCode'].head().tolist()}")
        return

    # 4. Filter
    query = query.strip().lower()
    print(f"\nFiltering for '{query}'...")
    
    # Explicitly check for Texas
    tx_rows = merged[merged['StateFull'].str.lower() == 'texas']
    print(f"Rows matching 'texas' exactly: {len(tx_rows)}")
    
    mask = (
        merged['City'].str.lower().str.contains(query, na=False) | 
        merged['StateFull'].str.lower().str.contains(query, na=False) |
        merged['StateAbbr'].str.lower().str.contains(query, na=False)
    )
    match = merged[mask]
    print(f"Matched Rows: {len(match)}")
    
    if not match.empty:
        print("Success! Found matches.")
        # print(match[['City', 'StateFull', 'ZipCode']].head())
    else:
        print("No matches found.")

if __name__ == "__main__":
    debug_search("Texas")
