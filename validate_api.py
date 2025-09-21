#!/usr/bin/env python3
"""
Quick validation script to test the SHIFT Code Tracker API functionality.
"""
import requests
import json
import time
from datetime import datetime

API_BASE = "http://localhost:8000"

def test_health_endpoint():
    """Test the health check endpoint."""
    print("🏥 Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Health check passed: {data['status']}")
            return True
        else:
            print(f"❌ Health check failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_root_endpoint():
    """Test the root endpoint."""
    print("🏠 Testing root endpoint...")
    try:
        response = requests.get(f"{API_BASE}/", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Root endpoint passed: {data['message']}")
            return True
        else:
            print(f"❌ Root endpoint failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Root endpoint failed: {e}")
        return False

def test_codes_endpoint():
    """Test the codes retrieval endpoint."""
    print("📝 Testing codes endpoint...")
    try:
        response = requests.get(f"{API_BASE}/codes", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Codes endpoint passed:")
            print(f"   Total codes: {data['total_codes']}")
            print(f"   Active codes: {data['active_codes']}")
            print(f"   Expired codes: {data['expired_codes']}")
            print(f"   Permanent codes: {data['permanent_codes']}")
            return True
        else:
            print(f"❌ Codes endpoint failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Codes endpoint failed: {e}")
        return False

def test_refresh_endpoint():
    """Test the refresh endpoint."""
    print("🔄 Testing refresh endpoint...")
    try:
        response = requests.post(f"{API_BASE}/codes/refresh", timeout=30)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Refresh endpoint passed:")
            print(f"   Message: {data['message']}")
            print(f"   New codes added: {data['new_codes_added']}")
            print(f"   Total codes: {data['total_codes']}")
            return True
        else:
            print(f"❌ Refresh endpoint failed with status: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Refresh endpoint failed: {e}")
        return False

def test_codes_with_filter():
    """Test the codes endpoint with active filter."""
    print("🎯 Testing codes endpoint with active filter...")
    try:
        response = requests.get(f"{API_BASE}/codes?active_only=true", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Codes filter passed:")
            print(f"   Filtered codes returned: {len(data['codes'])}")
            print(f"   All should be active: {all(code.get('is_active', True) for code in data['codes'])}")
            return True
        else:
            print(f"❌ Codes filter failed with status: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Codes filter failed: {e}")
        return False

def main():
    """Run all validation tests."""
    print("🧪 Starting SHIFT Code Tracker API Validation")
    print("=" * 50)
    
    # Wait a moment for server to be ready
    print("⏳ Waiting for server to be ready...")
    time.sleep(2)
    
    tests = [
        test_health_endpoint,
        test_root_endpoint,
        test_codes_endpoint,
        test_refresh_endpoint,
        test_codes_endpoint,  # Check again after refresh
        test_codes_with_filter,
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
        print("-" * 30)
    
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All API validation tests passed!")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the API.")
        return 1

if __name__ == "__main__":
    exit(main())
