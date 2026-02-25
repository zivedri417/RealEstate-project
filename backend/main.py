from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

# Configure CORS
# הגדרת אבטחת גישה: אילו דומיינים מורשים לפנות לשרת הזה
origins = [
    "http://localhost:5173",  # הכתובת של אתר ה-Frontend שלנו (Vite)
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from services.data_analysis import get_top_yield_states, search_market_data, analyze_deal_with_gemini
from pydantic import BaseModel
from typing import Optional

class DealRequest(BaseModel):
    location: str
    price: float
    estimated_rent: Optional[float] = None
    beds: Optional[int] = None
    baths: Optional[int] = None
    sqft: Optional[int] = None

@app.get("/")
def read_root():
    """
    בדיקת שפיות (Health Check).
    כתובת בסיסית שמאפשרת לבדוק אם השרת בכלל חי ומגיב.
    מחזירה הודעת ברכה פשוטה בפורמט JSON.
    """
    return {"message": "Hello from Real Estate Backend!"}

@app.get("/api/top-states")
def get_top_states():
    """
    מחזיר את רשימת המדינות המובילות להשקעה (Top 5).
    הפונקציה קוראת ללוגיקה העסקית (שנמצאת ב-services)
    ומחזירה מערך של אובייקטים עם נתוני תשואה, מחיר ושכירות.
    """
    data = get_top_yield_states()
    return data

@app.get("/api/market-data")
def get_market_data(query: str):
    """
    חיפוש נתוני שוק לפי עיר או מיקוד.
    מקבל פרמטר 'query' מה-URL (למשל: ?query=New York).
    אם נמצא מידע - מחזיר את הנתונים המעובדים.
    אם לא נמצא - מחזיר הודעת שגיאה.
    """
    result = search_market_data(query)
    if not result:
        return {"error": "Location not found"}
    return result

@app.post("/api/analyze-deal")
def analyze_deal(deal: DealRequest):
    """
    מנתח עסקה ספציפית באמצעות Gemini והשוואה לשוק המקומי.
    """
    # המרת אובייקט Pydantic למילון
    deal_dict = deal.dict()
    result = analyze_deal_with_gemini(deal_dict)
    
    if result.get("error"):
        from fastapi import HTTPException
        raise HTTPException(status_code=500, detail=result["error"])
        
    return result
