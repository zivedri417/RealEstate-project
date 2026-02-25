import google.generativeai as genai
from credentials import GEMINI_API_KEY
import sys

def list_models():
    if not GEMINI_API_KEY:
        print("Error: No API Key found.")
        return

    genai.configure(api_key=GEMINI_API_KEY)

    print("Listing available models...")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"- {m.name}")
    except Exception as e:
        print(f"Error listing models: {e}")

if __name__ == "__main__":
    list_models()
