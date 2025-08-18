#!/usr/bin/env python3
"""
Test script for single tool trends ID extraction
"""

import requests
import re

def test_single_trend():
    """Test trends ID extraction for a single tool"""
    
    session = requests.Session()
    session.headers.update({
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    
    # Test with PostgreSQL
    query = "PostgreSQL"
    
    try:
        print(f"🔍 Testing trends ID extraction for: {query}")
        
        # Search Google Trends
        search_url = "https://trends.google.com/trends/explore"
        params = {
            'q': query,
            'hl': 'en-US',
            'tz': '-120'
        }
        
        print("📡 Sending request...")
        response = session.get(search_url, params=params)
        
        print(f"✅ Response status: {response.status_code}")
        
        if response.status_code == 200:
            content = response.text
            
            # Look for trends ID patterns
            trends_id_pattern = r'm/\w+'
            matches = re.findall(trends_id_pattern, content)
            
            print(f"📊 Found {len(matches)} potential trends IDs:")
            for i, match in enumerate(matches[:10]):  # Show first 10
                print(f"  {i+1}: {match}")
            
            # Filter for valid trends IDs
            valid_ids = [match for match in matches if len(match) >= 3 and match.startswith('m/')]
            
            if valid_ids:
                print(f"\n✅ Valid trends IDs found:")
                for valid_id in valid_ids[:5]:  # Show first 5
                    print(f"  - {valid_id}")
                
                # Take the first one
                selected_id = valid_ids[0]
                print(f"\n🎯 Selected trends ID: {selected_id}")
                
                # Test the trends URL
                trends_url = f"https://trends.google.com/trends/explore?q={selected_id}"
                print(f"🔗 Trends URL: {trends_url}")
                
                return selected_id
            else:
                print("❌ No valid trends IDs found")
                return None
                
        else:
            print(f"❌ Request failed: {response.status_code}")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("🧪 Testing Single Tool Trends ID Extraction")
    print("=" * 50)
    
    trends_id = test_single_trend()
    
    print("\n" + "=" * 50)
    if trends_id:
        print(f"✅ Success! Found trends ID: {trends_id}")
    else:
        print("❌ Failed to extract trends ID")
