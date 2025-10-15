#!/usr/bin/env python3
"""
Test script for the News Detection API
This script tests the basic functionality without requiring all dependencies
"""

import requests
import json

def test_basic_prediction():
    """Test basic text prediction endpoint"""
    print("Testing basic text prediction...")
    
    try:
        # Test data
        test_text = "This is a test news article about technology developments."
        
        response = requests.post(
            "http://127.0.0.1:8000/predict",
            json={"text": test_text},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Basic prediction successful: {result}")
            return True
        else:
            print(f"❌ Basic prediction failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running.")
        return False
    except Exception as e:
        print(f"❌ Error testing basic prediction: {e}")
        return False

def test_urdu_prediction():
    """Test Urdu text prediction endpoint"""
    print("Testing Urdu text prediction...")
    
    try:
        # Test Urdu text
        urdu_text = "یہ ایک ٹیسٹ خبر ہے جو ٹیکنالوجی کے بارے میں ہے۔"
        
        response = requests.post(
            "http://127.0.0.1:8000/predict-urdu",
            json={"text": urdu_text},
            timeout=10
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Urdu prediction successful: {result}")
            return True
        else:
            print(f"❌ Urdu prediction failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running.")
        return False
    except Exception as e:
        print(f"❌ Error testing Urdu prediction: {e}")
        return False

def test_url_prediction():
    """Test URL prediction endpoint (requires selenium)"""
    print("Testing URL prediction...")
    
    try:
        # Test with a simple news URL
        test_url = "https://example.com"
        
        response = requests.post(
            "http://127.0.0.1:8000/predict-url",
            json={"url": test_url},
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ URL prediction successful: {result}")
            return True
        else:
            print(f"❌ URL prediction failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running.")
        return False
    except Exception as e:
        print(f"❌ Error testing URL prediction: {e}")
        return False

def test_api_health():
    """Test if API is running"""
    print("Testing API health...")
    
    try:
        response = requests.get("http://127.0.0.1:8000/", timeout=5)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ API is healthy: {result}")
            return True
        else:
            print(f"❌ API health check failed: {response.status_code}")
            return False
            
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API. Make sure the server is running.")
        return False
    except Exception as e:
        print(f"❌ Error testing API health: {e}")
        return False

def main():
    """Run all tests"""
    print("🧪 Testing News Detection API")
    print("=" * 40)
    
    tests = [
        ("API Health", test_api_health),
        ("Basic Prediction", test_basic_prediction),
        ("Urdu Prediction", test_urdu_prediction),
        ("URL Prediction", test_url_prediction),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n🔍 {test_name}:")
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The API is working correctly.")
    else:
        print("⚠️  Some tests failed. Check the output above for details.")
    
    print("\nTo run the full application:")
    print("1. Install dependencies: python setup.py")
    print("2. Start API: python main.py")
    print("3. Build React app: cd 'React App' && npm run build")

if __name__ == "__main__":
    main()

