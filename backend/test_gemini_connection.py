import google.generativeai as genai
from credentials import GEMINI_API_KEY
import sys

def test_gemini_connection():
    if not GEMINI_API_KEY or "YOUR_GEMINI_API_KEY" in GEMINI_API_KEY:
        print("Error: Invalid API Key in credentials.py")
        return

    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-flash-latest')
        
        print("Sending test request to Gemini...")
        response = model.generate_content("Hello! Are you working? Reply with 'Yes, I am connected!'")
        
        print("\n--- Response from Gemini ---")
        print(response.text)
        print("-----------------------------")
        print("SUCCESS: Connection verified.")
        
    except Exception as e:
        print(f"\nERROR: Failed to connect to Gemini API.\nDetails: {e}")
        sys.exit(1)

if __name__ == "__main__":
    test_gemini_connection()
