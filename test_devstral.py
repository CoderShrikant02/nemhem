import requests
import os
from dotenv import load_dotenv

load_dotenv()

DEVSTRAL_API_KEY = os.getenv("DEVSTRAL_API_KEY", "")
print(f"API Key (first 20 chars): {DEVSTRAL_API_KEY[:20]}...")

headers = {
    "Authorization": f"Bearer {DEVSTRAL_API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "http://localhost:5000",
    "X-Title": "Test-Gateway"
}

# Try different models (without :free suffix since it doesn't work)
models_to_try = [
    "meta-llama/llama-3.2-3b-instruct",
    "google/gemma-2-9b-it",
    "qwen/qwen-2-7b-instruct",
    "microsoft/phi-3-mini-128k-instruct"
]

for model in models_to_try:
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": "Say hello"}],
        "max_tokens": 50
    }

    print(f"\n{'='*60}")
    print(f"Testing model: {model}")
    print(f"{'='*60}")

    try:
        response = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            json=payload,
            headers=headers,
            timeout=30
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            if "choices" in data:
                print(f"✅ SUCCESS! Response: {data['choices'][0]['message']['content']}")
                print(f"\n🎯 Use this model in .env: DEVSTRAL_MODEL={model}")
                break
        else:
            print(f"❌ Error: {response.json().get('error', {}).get('message', 'Unknown error')}")
            
    except Exception as e:
        print(f"❌ Exception: {e}")
