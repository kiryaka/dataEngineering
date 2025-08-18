#!/usr/bin/env python3
"""
Test script for Google Trends API v2 - using current endpoints
"""

import requests
import json
import time

def test_trends_search_v2():
    """Test the current Google Trends search functionality"""
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    # Test with a simple query
    test_query = "PostgreSQL"
    
    try:
        print(f"🔍 Testing Google Trends search for: {test_query}")
        
        # Try the current Google Trends endpoint
        url = "https://trends.google.com/trends/api/explore"
        params = {
            'hl': 'en-US',
            'tz': '-120',
            'req': json.dumps({
                'restriction': {
                    'geo': {},
                    'time': 'today 12-m',
                    'originalTimeRangeForExploreUrl': 'today 12-m'
                },
                'keywordType': 'QUERY',
                'metric': ['TOP', 'RISING'],
                'trendinessSettings': {
                    'compareTime': 'today 12-m'
                },
                'requestOptions': {
                    'property': '',
                    'backend': 'IZG',
                    'category': 0
                },
                'language': 'en'
            }),
            'hl': 'en-US',
            'tz': '-120'
        }
        
        print("📡 Sending request to Google Trends explore endpoint...")
        response = session.get(url, params=params)
        
        print(f"✅ Response status: {response.status_code}")
        print(f"📄 Response headers: {dict(response.headers)}")
        
        if response.status_code == 200:
            # Remove the ")]}'" prefix from the response
            content = response.text
            if content.startswith(")]}'"):
                content = content[4:]
                print("✅ Removed response prefix")
            
            # Parse JSON
            try:
                data = json.loads(content)
                print("✅ Successfully parsed JSON response")
                print(f"📊 Response keys: {list(data.keys())}")
                
                # Look for trends data
                if 'default' in data:
                    print(f"✅ Found 'default' section")
                    default_data = data['default']
                    print(f"   Default keys: {list(default_data.keys())}")
                    
                    if 'timelineData' in default_data:
                        print(f"✅ Found timeline data with {len(default_data['timelineData'])} points")
                    
                    if 'averages' in default_data:
                        print(f"✅ Found averages: {default_data['averages']}")
                        
                return True
                
            except json.JSONDecodeError as e:
                print(f"❌ JSON parsing error: {e}")
                print(f"📄 First 500 chars of response: {content[:500]}")
                return False
        else:
            print(f"❌ Request failed with status {response.status_code}")
            print(f"📄 Response content: {response.text[:500]}")
            return False
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def test_simple_trends():
    """Test a simpler approach - just get the trends page"""
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    try:
        print("\n🔍 Testing simple Google Trends page access...")
        
        # Try to access the main trends page
        url = "https://trends.google.com/trends/explore"
        params = {
            'q': 'PostgreSQL',
            'hl': 'en-US'
        }
        
        response = session.get(url, params=params)
        print(f"✅ Response status: {response.status_code}")
        
        if response.status_code == 200:
            print("✅ Successfully accessed Google Trends page")
            # Look for any trends data in the HTML
            content = response.text
            if 'trends' in content.lower():
                print("✅ Found 'trends' in response")
            if 'postgresql' in content.lower():
                print("✅ Found 'PostgreSQL' in response")
            return True
        else:
            print(f"❌ Failed to access trends page: {response.status_code}")
            return False
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Google Trends API v2 Integration")
    print("=" * 50)
    
    success1 = test_trends_search_v2()
    success2 = test_simple_trends()
    
    print("\n" + "=" * 50)
    if success1 or success2:
        print("✅ At least one test completed successfully!")
    else:
        print("❌ All tests failed!")
