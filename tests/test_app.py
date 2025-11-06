#!/usr/bin/env python3
"""
Test script to verify the Morocco Education Opportunities Platform
"""

import requests
import json
import time
import sys

API_BASE_URL = "http://localhost:8000"
STREAMLIT_URL = "http://localhost:8501"

def test_api_health():
    """Test API health endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ API Health Check: PASS")
            print(f"   Status: {data.get('status')}")
            print(f"   Data Loaded: {data.get('data_loaded')}")
            print(f"   Models Initialized: {data.get('models_initialized')}")
            return True
        else:
            print(f"❌ API Health Check: FAIL (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ API Health Check: FAIL (Error: {e})")
        return False

def test_api_stats():
    """Test API stats endpoint"""
    try:
        response = requests.get(f"{API_BASE_URL}/stats", timeout=10)
        if response.status_code == 200:
            data = response.json()
            print("✅ API Stats: PASS")
            print(f"   Total Scholarships: {data.get('total_scholarships')}")
            print(f"   Total Opportunities: {data.get('total_opportunities')}")
            print(f"   Total Items: {data.get('total_items')}")
            return True
        else:
            print(f"❌ API Stats: FAIL (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ API Stats: FAIL (Error: {e})")
        return False

def test_recommendations():
    """Test recommendations endpoint"""
    try:
        # Test profile
        test_profile = {
            "profile": {
                "academic_level": "Master",
                "fields_of_interest": ["Informatique", "Ingénierie"],
                "preferred_location": "Maroc",
                "languages": ["Français", "Anglais"],
                "nationality": "Marocaine",
                "financial_constraints": "Budget modéré"
            },
            "result_type": "both",
            "max_results": 5
        }
        
        response = requests.post(
            f"{API_BASE_URL}/recommendations", 
            json=test_profile, 
            timeout=30
        )
        
        if response.status_code == 200:
            data = response.json()
            recommendations = data.get('recommendations', [])
            print("✅ Recommendations API: PASS")
            print(f"   Found {len(recommendations)} recommendations")
            print(f"   Total matches: {data.get('total_count')}")
            
            # Show first recommendation if available
            if recommendations:
                first_rec = recommendations[0]
                print(f"   Sample: {first_rec.get('nom')[:50]}...")
                print(f"   Score: {first_rec.get('score', 0):.2f}")
                print(f"   Type: {first_rec.get('type')}")
            
            return True
        else:
            print(f"❌ Recommendations API: FAIL (Status: {response.status_code})")
            print(f"   Response: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Recommendations API: FAIL (Error: {e})")
        return False

def test_streamlit():
    """Test Streamlit frontend"""
    try:
        response = requests.get(STREAMLIT_URL, timeout=10)
        if response.status_code == 200:
            print("✅ Streamlit Frontend: PASS")
            print(f"   Status: {response.status_code}")
            return True
        else:
            print(f"❌ Streamlit Frontend: FAIL (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Streamlit Frontend: FAIL (Error: {e})")
        return False

def test_profile_submission():
    """Test profile submission endpoint"""
    try:
        test_profile = {
            "academic_level": "Licence",
            "fields_of_interest": ["Sciences", "Médecine"],
            "preferred_location": "Étranger",
            "languages": ["Français", "Anglais"],
            "nationality": "Marocaine",
            "financial_constraints": "Budget très limité"
        }
        
        response = requests.post(
            f"{API_BASE_URL}/submit-profile",
            json=test_profile,
            timeout=10
        )
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Profile Submission: PASS")
            print(f"   Status: {data.get('status')}")
            return True
        else:
            print(f"❌ Profile Submission: FAIL (Status: {response.status_code})")
            return False
            
    except Exception as e:
        print(f"❌ Profile Submission: FAIL (Error: {e})")
        return False

def main():
    """Main test function"""
    print("🧪 Morocco Education Opportunities Platform - Test Suite")
    print("=" * 60)
    print()
    
    # Wait for services to be ready
    print("⏳ Waiting for services to start...")
    time.sleep(5)
    
    tests = [
        ("API Health Check", test_api_health),
        ("API Statistics", test_api_stats),
        ("Recommendations Engine", test_recommendations),
        ("Profile Submission", test_profile_submission),
        ("Streamlit Frontend", test_streamlit),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        print(f"\n🔍 Running: {test_name}")
        print("-" * 40)
        result = test_func()
        results.append((test_name, result))
        print()
    
    # Summary
    print("📊 Test Results Summary")
    print("=" * 60)
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name:<30} {status}")
        if result:
            passed += 1
        else:
            failed += 1
    
    print()
    print(f"Total Tests: {len(results)}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    
    if failed == 0:
        print("\n🎉 All tests passed! Your application is working correctly.")
        print("\n📱 Access your application:")
        print(f"   Frontend: {STREAMLIT_URL}")
        print(f"   API Docs: {API_BASE_URL}/docs")
        return 0
    else:
        print(f"\n⚠️ {failed} test(s) failed. Please check the logs and fix the issues.")
        print("\n🔧 Troubleshooting:")
        print("   1. Check if all services are running: docker-compose ps")
        print("   2. View logs: docker-compose logs")
        print("   3. Restart services: docker-compose restart")
        return 1

if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)