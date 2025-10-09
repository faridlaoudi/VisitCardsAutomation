from dotenv import load_dotenv
import os
import google.generativeai as genai

# Load .env file
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))


# Check if variables loaded
print("Model:", os.getenv("GEMINI_MODEL"))
# print("API Key:", os.getenv("GEMINI_API_KEY"))  # Avoid logging secrets

# Configure API and model
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
model_name = os.getenv("GEMINI_MODEL")
if not model_name:
	raise ValueError("Environment variable GEMINI_MODEL is not set.")
model = genai.GenerativeModel(model_name)
