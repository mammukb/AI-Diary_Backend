import os
import json
import urllib.request
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv('GEMINI_API_KEY')
print("KEY:", api_key)
url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={api_key}"
prompt = "The user is feeling Happy today. Provide a highly personalized and creative recommendation. Return ONLY a valid JSON object with EXACTLY these four keys: 'movie', 'activity', 'thought', 'workout'."

data = {
    "contents": [{"parts":[{"text": prompt}]}]
}
req = urllib.request.Request(url, data=json.dumps(data).encode("utf-8"), headers={"Content-Type": "application/json"})
try:
    with urllib.request.urlopen(req) as response:
        result = json.loads(response.read().decode("utf-8"))
        print(result)
except Exception as e:
    import traceback
    traceback.print_exc()
