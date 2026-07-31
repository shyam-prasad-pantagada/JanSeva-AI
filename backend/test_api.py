import requests
import time
import json

url = "http://localhost:8000/api/query"
headers = {"Content-Type": "application/json"}

queries = [
    "I need to apply for a new passport.",
    "The streetlights in my neighborhood have been out for a week.",
    "How can I register a startup company?"
]

print("Testing Gemini 3.5 Flash responses...")
for query in queries:
    payload = {"message": query, "mode": "chat"}
    start_time = time.time()
    try:
        response = requests.post(url, headers=headers, json=payload, timeout=30)
        end_time = time.time()
        duration = end_time - start_time
        
        if response.status_code == 200:
            data = response.json()
            print(f"Query: '{query}'")
            print(f"Time taken: {duration:.2f} seconds")
            print(f"Intent Extracted: {data.get('intent', {}).get('intent_slug')}")
            print("-" * 40)
        else:
            print(f"Query: '{query}' failed with status code {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"Error testing query '{query}': {e}")
