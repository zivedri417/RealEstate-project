import pandas as pd
import os
import google.generativeai as genai
import sys

# Add parent directory to path to import credentials
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
try:
    from credentials import GEMINI_API_KEY, GEMINI_MODEL
except ImportError:
    # Fallback if running from a different context
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    GEMINI_MODEL = "gemini-1.5-flash"

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Define paths to CSV files
# הגדרת נתיבים לקבצי ה-CSV שמהם אנחנו קוראים את הנתונים
# BASE_DIR לוקח אותנו לתיקייה הראשית של הפרויקט כדי שלא נסתמך על נתיבים קשיחים
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
# כרגע הקבצים נמצאים בתיקיית Downloads של המשתמש, מומלץ בעתיד להעביר אותם ל-DATA_DIR
PRICES_FILE = '/Users/ziv/Downloads/RDC_Inventory_Core_Metrics_Zip.csv'
RENTS_FILE = '/Users/ziv/Downloads/Zip_zori_uc_sfrcondomfr_sm_month.csv'


# מיפוי קיצורי מדינות (כמו CA) לשמות מלאים (California)
# זה עוזר לנו להציג למשתמש שם קריא יותר
US_STATES_MAPPING = {
    "AL": "Alabama", "AK": "Alaska", "AZ": "Arizona", "AR": "Arkansas", "CA": "California",
    "CO": "Colorado", "CT": "Connecticut", "DE": "Delaware", "FL": "Florida", "GA": "Georgia",
    "HI": "Hawaii", "ID": "Idaho", "IL": "Illinois", "IN": "Indiana", "IA": "Iowa",
    "KS": "Kansas", "KY": "Kentucky", "LA": "Louisiana", "ME": "Maine", "MD": "Maryland",
    "MA": "Massachusetts", "MI": "Michigan", "MN": "Minnesota", "MS": "Mississippi", "MO": "Missouri",
    "MT": "Montana", "NE": "Nebraska", "NV": "Nevada", "NH": "New Hampshire", "NJ": "New Jersey",
    "NM": "New Mexico", "NY": "New York", "NC": "North Carolina", "ND": "North Dakota", "OH": "Ohio",
    "OK": "Oklahoma", "OR": "Oregon", "PA": "Pennsylvania", "RI": "Rhode Island", "SC": "South Carolina",
    "SD": "South Dakota", "TN": "Tennessee", "TX": "Texas", "UT": "Utah", "VT": "Vermont",
    "VA": "Virginia", "WA": "Washington", "WV": "West Virginia", "WI": "Wisconsin", "WY": "Wyoming",
    "DC": "District of Columbia"
}

def get_top_yield_states(limit=5):
    """
    פונקציה זו טוענת נתוני מחירים ושכירות, ממזגת ביניהם,
    מחשבת תשואה (Gross Yield), ומחזירה את האזורים המשתלמים ביותר להשקעה.
    """
    try:
        # בדיקה שהקבצים קיימים כדי למנוע קריסה
        if not os.path.exists(PRICES_FILE) or not os.path.exists(RENTS_FILE):
            print(f"Error: data files not found at {PRICES_FILE} or {RENTS_FILE}")
            return []

        # --- 1. עיבוד נתוני שכירות (Zillow) ---
        # מבנה הקובץ כולל מיקוד, מדינה, עיר ועמודות תאריך רבות.
        # אנחנו צריכים למצוא את העמודה העדכנית ביותר.
        df_rents = pd.read_csv(RENTS_FILE, dtype={'RegionName': str})
        
        # חיפוש עמודת התאריך האחרונה (למשל '2025-11-30')
        non_date_cols = ['RegionID', 'SizeRank', 'RegionName', 'RegionType', 'StateName', 'State', 'City', 'Metro', 'CountyName']
        date_cols = [c for c in df_rents.columns if c not in non_date_cols]
        latest_date_col = date_cols[-1] 
        
        # ניקוי הטבלה: השארת רק מיקוד, מדינה, עיר, והמחיר העדכני
        df_rents_clean = df_rents[['RegionName', 'StateName', 'City', latest_date_col]].rename(columns={
            'RegionName': 'ZipCode',
            latest_date_col: 'AverageRent'
        })
        
        # הוספת שם מלא למדינה (למשל IL -> Illinois)
        df_rents_clean['FullStateName'] = df_rents_clean['StateName'].map(US_STATES_MAPPING).fillna(df_rents_clean['StateName'])

        # --- 2. עיבוד נתוני מחירי בתים (Realtor.com) ---
        # מבנה הקובץ כולל חודש, מיקוד, ומחיר חציוני.
        df_prices = pd.read_csv(PRICES_FILE, dtype={'postal_code': str})
        
        # סינון לחודש האחרון בלבד כדי לקבל נתונים עדכניים
        latest_month = df_prices['month_date_yyyymm'].max()
        df_prices_latest = df_prices[df_prices['month_date_yyyymm'] == latest_month]
        
        # בחירת העמודות הרלוונטיות ושינוי שמות לנוחות
        df_prices_clean = df_prices_latest[['postal_code', 'median_listing_price']].rename(columns={
            'postal_code': 'ZipCode',
            'median_listing_price': 'AveragePrice'
        })
        
        # --- 3. מיזוג (Merge) ---
        # חיבור שתי הטבלאות על בסיס עמודת 'ZipCode' המשותפת.
        # 'inner' אומר שנשמור רק שורות שקיימות בשני הקבצים (גם מחיר וגם שכירות).
        merged_df = pd.merge(df_rents_clean, df_prices_clean, on='ZipCode', how='inner')

        # --- 4. חישוב תשואה (Calculate Yield) ---
        # הנוסחה: (שכירות חודשית * 12) חלקי מחיר הבית
        merged_df['GrossYield'] = (merged_df['AverageRent'] * 12) / merged_df['AveragePrice']
        merged_df['YieldPercent'] = merged_df['GrossYield'] * 100

        # מיון לפי תשואה מהגבוה לנמוך
        merged_df = merged_df.sort_values(by='GrossYield', ascending=False)

        # לקיחת התוצאות המובילות (Top N)
        top_df = merged_df.head(limit)

        # המרת התוצאות לרשימה של מילונים (JSON) כדי לשלוח ל-API
        results = []
        for _, row in top_df.iterrows():
            results.append({
                "state": f"{row['FullStateName']} ({row['City']})", # שם מלא + עיר
                "yield": f"{row['YieldPercent']:.2f}%",              # תשואה באחוזים
                "cost": f"${row['AveragePrice']:,.0f}",              # מחיר הבית
                "rent": f"${row['AverageRent']:,.0f}"                # שכירות חודשית
            })
            
        return results

    except Exception as e:
        print(f"Error in data analysis: {e}")
        return []

def search_market_data(query):
    """
    חיפוש נתונים לפי אזור (מיקוד, עיר או מדינה).
    מחזיר מילון עם נתונים אגרגטיביים (ממוצעים) של האזור שנמצא.
    """
    try:
        if not os.path.exists(PRICES_FILE) or not os.path.exists(RENTS_FILE):
             return None

        # --- טעינה והכנת הנתונים (דומה לפונקציה הקודמת אך עם יותר שדות) ---
        
        # 1. נתוני מחירים (Realtor.com)
        # אנחנו שולפים שדות נוספים כמו: זמן בשוק, מחיר למ"ר, אחוז הורדת מחיר וכו'
        df_prices = pd.read_csv(PRICES_FILE, dtype={'postal_code': str})
        latest_month = df_prices['month_date_yyyymm'].max()
        df_prices = df_prices[df_prices['month_date_yyyymm'] == latest_month]
        
        # שינוי שמות עמודות שיהיו ברורים יותר
        price_cols = {
            'postal_code': 'ZipCode',
            'median_listing_price': 'AveragePrice',
            'pending_ratio': 'PendingRatio',
            'median_days_on_market': 'DaysOnMarket',
            'median_listing_price_per_square_foot': 'PricePerSqFt',
            'price_reduced_share': 'PriceReducedShare',
            'zip_name': 'CityName' 
        }
        # בדיקה שהעמודות קיימות לפני שליפתן (למניעת שגיאות אם ה-CSV משתנה)
        available_cols = [c for c in price_cols.keys() if c in df_prices.columns]
        df_prices = df_prices[available_cols].rename(columns=price_cols)
        
        # 2. נתוני שכירות (Zillow)
        df_rents = pd.read_csv(RENTS_FILE, dtype={'RegionName': str})
        non_date_cols = [c for c in df_rents.columns if '20' not in c] 
        date_cols = [c for c in df_rents.columns if c not in non_date_cols]
        latest_date_col = date_cols[-1]
        
        df_rents = df_rents[['RegionName', 'StateName', 'City', latest_date_col]].rename(columns={
            'RegionName': 'ZipCode',
            'StateName': 'StateAbbr',
            latest_date_col: 'AverageRent'
        })
        
        # מיפוי שם המדינה
        df_rents['StateFull'] = df_rents['StateAbbr'].map(US_STATES_MAPPING).fillna(df_rents['StateAbbr'])

        # 3. מיזוג
        # שינוי ל-left join כדי שנציג תוצאות גם אם אין נתוני שכירות
        merged = pd.merge(df_prices, df_rents, on='ZipCode', how='left')

        # --- לוגיקת החיפוש ---
        query = query.strip().lower()
        
        # א. ניסיון התאמה מדויקת למיקוד (Zip Code)
        match = merged[merged['ZipCode'] == query]
        
        # ב. אם לא נמצא מיקוד, מנסים לחפש עיר או מדינה
        if match.empty:
            # חיפוש טקסט חופשי (מכיל את המחרוזת) בעיר או בשם המדינה
            mask = (
                merged['City'].str.lower().str.contains(query, na=False) | 
                merged['StateFull'].str.lower().str.contains(query, na=False) |
                merged['StateAbbr'].str.lower().str.contains(query, na=False)
            )
            match = merged[mask]

        if match.empty:
            return None
            
        # מילוי ערכים חסרים לנתוני שכירות עם ממוצע אזורי (CityName)
        # עבור כל שורה ב-match (במקרה הנדיר שיש כפילות, או פשוט העבודה על ה-One row שנבחר)
        # למרות שאנחנו עושים אגרגציה אח"כ, עדיף למלא חוסרים לפני האגרגציה או אחריה?
        # במקרה של חיפוש מיקוד בודד -> נמלא אותו.
        
        # זיהוי השורה הרלוונטית (בחיפוש מיקוד יש רק אחת)
        row = match.iloc[0]
        
        city_name = row['CityName']
        
        # פונקציית עזר למילוי חוסרים
        def fill_missing(metric):
            # 1. אם הערך קיים בשורה עצמה (לא 0 ולא NaN), נחזיר אותו
            val = row.get(metric)
            if pd.notna(val) and val > 0:
                return val
            
            # 2. ניסיון לממוצע עירוני (CityName זהה)
            area_matches = merged[merged['CityName'] == city_name]
            valid_area_vals = area_matches[area_matches[metric] > 0][metric]
            
            if not valid_area_vals.empty:
                 return valid_area_vals.mean()

            # 3. ניסיון לממוצע מדינתי (State Fallback)
            # אם אין נתונים בעיר, ננסה לחלץ את המדינה משם העיר (למשל "layton, nj" -> "NJ")
            if isinstance(city_name, str) and ',' in city_name:
                try:
                    state_suffix = city_name.split(',')[-1].strip().upper() # "nj" -> "NJ"
                    
                    # נחפש ב-Merged שורות שיש להן StateAbbr תואם (אלו שורות שיש להן נתוני שכירות בוודאות)
                    # או נחפש לפי CityName שמסתיים ב ", nj" (פחות אמין)
                    # עדיף להשתמש ב-StateAbbr כי הוא מגיע מקובץ השכירות, אז אם למישהו יש StateAbbr יש לו כנראה גם נתוני שכירות (או לפחות רשומה שם)
                    
                    # סינון לפי StateAbbr (אם קיים)
                    if 'StateAbbr' in merged.columns:
                        state_matches = merged[merged['StateAbbr'] == state_suffix]
                        valid_state_vals = state_matches[state_matches[metric] > 0][metric]
                        if not valid_state_vals.empty:
                            return valid_state_vals.mean()
                            
                except Exception:
                    pass # אם נכשל הניתוח, נחזיר 0

            return 0 # אם אין שום דאטה באזור ובמדינה

        # שדות למילוי
        match = match.copy() # למנוע SettingWithCopyWarning
        # אנו עוברים על כל שורה ב-match (למקרה שזה חיפוש 'טקסס' ויש הרבה שורות -> אז לא נרצה למלא כל עיר בממוצע של עצמה, אלא נרצה להשאיר אותן ואז הממוצע הכללי יחשב.
        # אבל הבקשה הייתה על חיפוש מיקוד ספציפי שחסר בו דאטה.
        # אז המילוי רלוונטי בעיקר כש-match הוא שורה בודדת (Specific Zip) או מעט שורות.
        
        if len(match) == 1:
            match['AverageRent'] = match.apply(lambda r: fill_missing('AverageRent'), axis=1)
            match['PendingRatio'] = match.apply(lambda r: fill_missing('PendingRatio'), axis=1)
            match['PriceReducedShare'] = match.apply(lambda r: fill_missing('PriceReducedShare'), axis=1)
            # אפשר להוסיף עוד מטריקות אם רוצים
        else:
             # בחיפוש כללי (למשל מדינה), הממוצע יחושב מכלל הערים, וזה בסדר להתעלם מה-N/A בחישוב הממוצע של Pandas
             match['AverageRent'] = match['AverageRent'].fillna(0) # רק למנוע NaN

        # --- אגרגציה וסיכום התוצאות ---
        # אם מצאנו מספר אזורים (למשל חיפשנו "Texas"), אנחנו עושים ממוצע של כל הערים
        agg = match.agg({
            'AveragePrice': 'mean',
            'AverageRent': 'mean',
            'PendingRatio': 'mean',
            'DaysOnMarket': 'mean',
            'PricePerSqFt': 'mean',
            'PriceReducedShare': 'mean'
        })
        
        # קביעת שם המיקום לתצוגה
        if len(match) == 1:
            # שימוש בנתונים מה-match ישירות, עם fallback למקרה ששדות העיר/מדינה חסרים בגלל ה-join
            city = match.iloc[0]['CityName'] if pd.notna(match.iloc[0]['CityName']) else match.iloc[0]['City']
            state = match.iloc[0]['StateAbbr'] if pd.notna(match.iloc[0]['StateAbbr']) else ""
            location_name = f"{city}, {state} ({match.iloc[0]['ZipCode']})"
        else:
            location_name = query.title()

        # חישוב תשואה מהממוצעים
        avg_rent = agg['AverageRent']
        avg_price = agg['AveragePrice']
        avg_yield = 0
        if avg_price > 0 and avg_rent > 0:
            avg_yield = (avg_rent * 12) / avg_price

        return {
            "location": location_name,
            "approx_zip_count": len(match),
            "average_price": agg['AveragePrice'],
            "average_rent": agg['AverageRent'],
            "pending_ratio": agg['PendingRatio'],
            "days_on_market": agg['DaysOnMarket'],
            "average_yield": avg_yield, # Yield מחושב
            "price_reduced_share": agg['PriceReducedShare']
        }


    except Exception as e:
        print(f"Error in search: {e}")
        return None


def analyze_deal_with_gemini(deal_data):
    """
    Analyzes a specific property deal using Gemini AI and local market data.
    
    Args:
        deal_data (dict): {
            "location": str,
            "price": float,
            "estimated_rent": float (optional),
            "beds": int (optional),
            "baths": int (optional),
            "sqft": int (optional)
        }
    
    Returns:
        dict: Analysis result with score, verdict, and explanation.
    """
    try:
        location = deal_data.get('location')
        price = float(deal_data.get('price', 0))
        
        # 1. Get Market Context
        market_stats = search_market_data(location)
        
        if not market_stats:
            return {
                "error": "Could not find market data for this location. The analysis might be less accurate.",
                "market_data": None
            }

        # Validate inputs
        if price <= 0:
             return {"error": "Invalid price provided."}

        # Fill missing rent if not provided
        est_rent = deal_data.get('estimated_rent')
        if not est_rent or float(est_rent) <= 0:
            est_rent = market_stats.get('average_rent', 0)
        else:
            est_rent = float(est_rent)

        # Calculate Deal Metrics
        deal_yield = (est_rent * 12) / price
        market_yield = market_stats.get('average_yield', 0)
        
        avg_price = market_stats.get('average_price', 0)
        price_diff_percent = ((price - avg_price) / avg_price) * 100 if avg_price > 0 else 0
        
        # 2. Construct Prompt for Gemini
        prompt = f"""
        Act as a professional Real Estate Investment Analyst. 
        Analyze the following property deal based on the provided local market data.

        **Property Details:**
        - Location: {location}
        - Listing Price: ${price:,.0f}
        - Estimated Monthly Rent: ${est_rent:,.0f}
        - Gross Yield: {deal_yield*100:.2f}%
        
        **Market Context (Local Averages for {location}):**
        - Average Home Price: ${avg_price:,.0f}
        - Average Monthly Rent: ${market_stats.get('average_rent', 0):,.0f}
        - Market Average Yield: {market_yield*100:.2f}%
        - Average Days on Market: {market_stats.get('days_on_market', 'N/A')}
        
        **Task:**
        1. Compare the deal to the market (Is it underpriced? Better yield?).
        2. Provide a 'Deal Score' from 1 to 10 (10 being an amazing deal).
        3. Give a short 'Verdict' title (e.g., "Potential Cash Flow Cow", "Overpriced", "Solid Investment").
        4. Write a concise 2-3 sentence analysis explaining your rating.

        **Output Format (JSON only):**
        {{
            "score": <number 1-10>,
            "verdict": "<string>",
            "analysis": "<string>"
        }}
        """

        # 3. Call Gemini with Safety Settings to prevent blocking on financial data
        if not GEMINI_API_KEY:
             return {"error": "Gemini API Key missing."}

        model = genai.GenerativeModel(GEMINI_MODEL)
        
        # Configure safety settings to avoid false positives on financial "advice"
        safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"},
        ]

        try:
            response = model.generate_content(prompt, safety_settings=safety_settings)
            
            # Access text safely
            if response.candidates and response.candidates[0].content.parts:
                text = response.text
                # Clean potential markdown formatting
                import re
                import json
                text = re.sub(r'```json\n?|```', '', text).strip()
                analysis_json = json.loads(text)
            else:
                # Fallback if AI returns empty candidate (Safety Block or other issue)
                raise ValueError("AI returned no content")

        except Exception as ai_error:
            print(f"Gemini Error/Fallback: {ai_error}")
            # Fallback Logic: Generate a programmatic verdict based on the math
            score = 5
            verdict = "Analysis Unavailable"
            analysis = "AI analysis could not be generated. Please review the metrics manually."
            
            if price_diff_percent < -10:
                score += 2
                verdict = "Potentially Undervalued"
                analysis = f"This property is listing {abs(price_diff_percent):.1f}% below the market average, suggesting good value."
            elif price_diff_percent > 20:
                score -= 2
                verdict = "Above Market Price"
                analysis = f"This property is listed {price_diff_percent:.1f}% above the area average. Ensure features justify the premium."
                
            if deal_yield > market_yield:
                score += 1
                analysis += f" The gross yield ({deal_yield*100:.2f}%) is better than the market average."

            analysis_json = {
                "score": min(max(score, 1), 10),
                "verdict": verdict,
                "analysis": analysis
            }
        
        # Merge with stat data for frontend display
        result = {
            "ai_analysis": analysis_json,
            "metrics": {
                "deal_price": price,
                "deal_rent": est_rent,
                "deal_yield": deal_yield * 100,
                "market_price": avg_price,
                "market_rent": market_stats.get('average_rent', 0),
                "market_yield": market_yield * 100,
                "price_difference_percent": price_diff_percent
            }
        }
        
        return result

    except Exception as e:
        print(f"Error in AI analysis: {e}")
        return {"error": str(e)}
