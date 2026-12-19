#!/usr/bin/env python3
"""Quick test script for the API endpoint."""
import requests
import json
import sys

def test_api(api_url):
    """Test the /recommendations endpoint."""
    endpoint = f"{api_url}/recommendations"
    
    print(f"Testing: {endpoint}")
    print("-" * 60)
    
    try:
        response = requests.get(endpoint, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        print(f"Response Time: {response.elapsed.total_seconds():.2f}s")
        print()
        
        if response.status_code == 200:
            data = response.json()
            print("✓ API is working!")
            print()
            print(f"Grounds returned: {data['metadata']['groundCount']}")
            print()
            
            for idx, ground in enumerate(data['grounds'][:3], 1):
                print(f"{idx}. {ground['name']}")
                print(f"   PM2.5: {ground['current']['pm25']} µg/m³")
                print(f"   Confidence: {ground['current']['confidence']}% ({ground['current']['confidenceLevel']})")
                print(f"   Staleness: {ground['current']['staleness']}")
                if ground['forecast']['bestWindow']:
                    print(f"   Best window: {ground['forecast']['bestWindow']['start']}")
                print()
        else:
            print(f"✗ Error: {response.status_code}")
            print(response.text)
    
    except requests.RequestException as e:
        print(f"✗ Request failed: {e}")
        sys.exit(1)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python test-api.py <api-url>")
        print("Example: python test-api.py https://abc123.execute-api.us-east-1.amazonaws.com/dev")
        sys.exit(1)
    
    api_url = sys.argv[1].rstrip('/')
    test_api(api_url)
