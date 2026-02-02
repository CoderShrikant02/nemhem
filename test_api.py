#!/usr/bin/env python
"""
Test script for API endpoints
Run: python test_api.py
"""

import requests
import json
import time
from datetime import datetime

BASE_URL = "http://localhost:5000"

def test_health():
    """Test health check endpoint"""
    print("\n" + "=" * 60)
    print("🏥 Testing Health Check")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/status", timeout=5)
        print(f"Status Code: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_config():
    """Test configuration endpoint"""
    print("\n" + "=" * 60)
    print("⚙️  Testing Configuration")
    print("=" * 60)
    
    try:
        response = requests.get(f"{BASE_URL}/config", timeout=5)
        print(f"Status Code: {response.status_code}")
        config = response.json()
        print(f"Configuration:")
        print(f"  Minimax Configured: {config['minimax']['configured']}")
        print(f"  DevStrall Configured: {config['devstrall']['configured']}")
        print(f"  Debug Mode: {config['debug_mode']}")
        return response.status_code == 200
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_chat_endpoint(mode, message):
    """Test chat endpoint"""
    print("\n" + "=" * 60)
    print(f"💬 Testing Chat - Mode: {mode}")
    print("=" * 60)
    print(f"Message: {message}")
    print("-" * 60)
    
    try:
        payload = {
            "message": message,
            "mode": mode
        }
        
        print(f"Request: POST {BASE_URL}/chat")
        print(f"Payload: {json.dumps(payload, indent=2)}")
        
        response = requests.post(
            f"{BASE_URL}/chat",
            json=payload,
            timeout=30
        )
        
        print(f"\nStatus Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n✓ Response received:")
            print(f"  Model: {data.get('model')}")
            print(f"  Timestamp: {data.get('timestamp')}")
            print(f"  Reply: {data.get('reply', 'N/A')[:100]}...")
            
            if data.get('intermediate'):
                print(f"  Intermediate: {data.get('intermediate', 'N/A')[:100]}...")
            
            return True
        else:
            error = response.json()
            print(f"❌ Error: {error.get('error')}")
            return False
            
    except requests.exceptions.Timeout:
        print(f"❌ Request timeout - API may not be responding")
        return False
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    print("\n")
    print("🧪 Minimax + DevStrall API Test Suite")
    print("=" * 60)
    print(f"Testing: {BASE_URL}")
    print(f"Time: {datetime.now().isoformat()}")
    
    # Check if server is running
    try:
        requests.get(f"{BASE_URL}/status", timeout=2)
    except:
        print("\n❌ Server not running!")
        print("Start the server with: python app.py")
        return
    
    results = []
    
    # Test 1: Health
    results.append(("Health Check", test_health()))
    
    # Test 2: Configuration
    results.append(("Configuration", test_config()))
    
    # Test 3: Minimax only
    results.append(("Minimax Mode", test_chat_endpoint(
        "minimax",
        "What is artificial intelligence?"
    )))
    
    # Small delay
    time.sleep(1)
    
    # Test 4: DevStrall only
    results.append(("DevStrall Mode", test_chat_endpoint(
        "devstrall",
        "Explain machine learning"
    )))
    
    # Small delay
    time.sleep(1)
    
    # Test 5: Chain mode
    results.append(("Chain Mode", test_chat_endpoint(
        "chain",
        "What is deep learning?"
    )))
    
    # Summary
    print("\n" + "=" * 60)
    print("📊 Test Summary")
    print("=" * 60)
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status}: {test_name}")
    
    print("-" * 60)
    print(f"Total: {passed}/{total} passed")
    print("=" * 60)

if __name__ == '__main__':
    main()
