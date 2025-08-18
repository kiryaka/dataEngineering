#!/usr/bin/env python3
"""
Test script for Google Trends API integration
"""

import requests
import json
import time

def test_trends_search():
    """Test the Google Trends search functionality"""
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    })
    
    # Test with a simple query
    test_query = "PostgreSQL"
    
    try:
        print(f"🔍 Testing Google Trends search for: {test_query}")
        
        # Google Trends search API endpoint
        url = "https://trends.google.com/trends/api/autocomplete"
        params = {
            'hl': 'en-US',
            'tz': '-120',
            'req': json.dumps({
                'restriction': {
                    'geo': {},
                    'time': 'today 12-m',
                    'complexKeywordsRestriction': {
                        'keyword': [{'type': 'BROAD', 'value': test_query}]
                    }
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
            })
        }
        
        print("📡 Sending request to Google Trends...")
        response = session.get(url, params=params)
        response.raise_for_status()
        
        print(f"✅ Response status: {response.status_code}")
        
        # Remove the ")]}'" prefix from the response
        content = response.text
        if content.startswith(")]}'"):
            content = content[4:]
            print("✅ Removed response prefix")
        
        # Parse JSON
        data = json.loads(content)
        print("✅ Successfully parsed JSON response")
        
        # Extract the best matching suggestion
        if 'default' in data and 'rankedList' in data['default']:
            print(f"📊 Found {len(data['default']['rankedList'])} ranked lists")
            
            for i, ranked_list in enumerate(data['default']['rankedList']):
                if 'rankedKeyword' in ranked_list:
                    print(f"  List {i+1}: {len(ranked_list['rankedKeyword'])} keywords")
                    
                    for j, keyword in enumerate(ranked_list['rankedKeyword'][:3]):  # Show first 3
                        if 'topic' in keyword and 'mid' in keyword['topic']:
                            print(f"    Keyword {j+1}: {keyword.get('topic', {}).get('title', 'Unknown')} -> ID: {keyword['topic']['mid']}")
                        else:
                            print(f"    Keyword {j+1}: {keyword.get('topic', {}).get('title', 'Unknown')} -> No ID")
        else:
            print("❌ No 'default' or 'rankedList' found in response")
            print(f"Response keys: {list(data.keys())}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

if __name__ == "__main__":
    print("🧪 Testing Google Trends API Integration")
    print("=" * 50)
    
    success = test_trends_search()
    
    print("\n" + "=" * 50)
    if success:
        print("✅ Test completed successfully!")
    else:
        print("❌ Test failed!")
