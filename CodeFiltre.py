import os
import re
import pytesseract
from PIL import Image
import pandas as pd
import cv2
import numpy as np

# required for French characters
def preprocess(img_path):
    img = cv2.imread(img_path, cv2.IMREAD_COLOR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    _, thresh = cv2.threshold(gray, 150, 255, cv2.THRESH_BINARY)
    return Image.fromarray(thresh)

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Input folder with your business card images
INPUT_FOLDER = "cards/"
OUTPUT_FILE = "business_cards.csv"

# Regex patterns
EMAIL_REGEX = r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"
PHONE_REGEX = r"(\+?\d[\d\s\-\(\)]{7,})"
WEBSITE_REGEX = r"(www\.[a-zA-Z0-9\-\.]+\.[a-zA-Z]{2,})"

# Store results
data = []

for file in os.listdir(INPUT_FOLDER):
    if file.lower().endswith((".png", ".jpg", ".jpeg")):
        img_path = os.path.join(INPUT_FOLDER, file)
        text = pytesseract.image_to_string(preprocess(img_path), lang="eng+fra")


        # Extract fields
        emails = re.findall(EMAIL_REGEX, text)
        phones = re.findall(PHONE_REGEX, text)
        website = re.search(WEBSITE_REGEX, text)

        # Heuristics: Name is often first line
        lines = [l.strip() for l in text.split("\n") if l.strip()]
        name = lines[0] if lines else ""
        company = ""
        title = ""

        # Simple guess: look for keywords like Manager, Director, Engineer
        for l in lines:
            if any(word in l.lower() for word in ["manager", "director", "engineer", "ceo", "cto", "founder"]):
                title = l
            if any(word in l.lower() for word in ["inc", "corp", "company", "co.", "ltd", "sarl"]):
                company = l

        data.append({
            "File": file,
            "Name": name,
            "Title": title,
            "Company": company,
            "Phone": phones[0] if phones else "",
            "Email": emails[0] if emails else "",
            "Website": website.group(0) if website else "",
            "RawText": text.replace("\n", " ")
        })

# Save to CSV
df = pd.DataFrame(data)
df.to_csv(OUTPUT_FILE, index=False, encoding="utf-8-sig")

print(f"Done. Extracted data saved to {OUTPUT_FILE}")
