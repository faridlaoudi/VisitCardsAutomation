import os
import re
import json
import pytesseract
from dotenv import load_dotenv
from PIL import Image
import pandas as pd
import google.generativeai as genai

load_dotenv()
# Path to tesseract executable (Windows)
pytesseract.pytesseract.tesseract_cmd = os.getenv("TESSERACT_CMD")

# Gemini API Key
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# Model
GEMINI_MODEL = os.getenv("GEMINI_MODEL")
if not GEMINI_MODEL:
    raise ValueError("Environment variable 'GEMINI_MODEL' is missing or empty. Please set it to a valid Gemini model name.")
model = genai.GenerativeModel(GEMINI_MODEL)

# Input and Output
INPUT_FOLDER = "cards/"
OUTPUT_FILE = "business_cards.csv"

# ----------------------------------------

data = []

for file in os.listdir(INPUT_FOLDER):
    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        img_path = os.path.join(INPUT_FOLDER, file)
        print(f"[INFO] Processing {file}...")

        # OCR with Tesseract
        try:
            text = pytesseract.image_to_string(Image.open(img_path))
            print(f"[DONE] Text extracted from {file}")
        except Exception as e:
            print(f"[ERROR] OCR failed on {file}: {e}")
            continue

       # Send to Gemini for cleanup
        prompt = f"""
        Extract structured info from this business card text.
        Return **only** valid JSON. Do not include explanations or text outside JSON.
        Keys: Name, Title, Company, Phone, Fax, Email, Address, Country, Category, Website.

        Example:
        {{
        "Name": "John Doe",
        "Title": "CEO",
        "Company": "TechCorp",
        "Phone": "+1 555 123 4567",
        "Fax": "+9 555 123 4567",
        "Email": "john@techcorp.com",
        "Address": "123 Silicon Valley, CA",
        "Country": "USA",
        "Category": "Plastic industry",
        "Website": "www.techcorp.com"
        }}

        Now extract from:

        {text}
        """

        try:
            response = model.generate_content(prompt)
            cleaned = response.text.strip()

            # Sometimes Gemini wraps JSON in ```json ... ```
            cleaned = cleaned.strip("`").replace("json", "").strip()

            info = json.loads(cleaned)
        except Exception as e:
            print(f"[ERROR] Gemini parsing failed on {file}: {e}")
            info = {
                "Name": "",
                "Title": "",
                "Company": "",
                "Phone": "",
                "Fax": "",
                "Email": "",
                "Address": "",
                "Country": "",
                "Category": "",
                "Website": "",
            }


        # Store results
        info["File"] = file
        info["RawText"] = text.replace("\n", " ")
        data.append(info)

# Save to CSV
if data:
    df = pd.DataFrame(data)
    df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8")
    print(f"[DONE] Extracted data saved to {OUTPUT_FILE}")
else:
    print("[INFO] No business cards processed.")
