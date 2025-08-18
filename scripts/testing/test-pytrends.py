#!/usr/bin/env python3
"""
Test script for pytrends library integration
"""

from pytrends.request import TrendReq
import time

def test_pytrends():
    """Test the pytrends library functionality"""
    
    try:
        print("🔌 Initializing pytrends...")
        
        # Initialize pytrends
        pytrends = TrendReq(
            hl='en-US',
            tz=120,  # UTC-2
            timeout=(10, 25)
        )
        
        print("✅ pytrends initialized successfully")
        
        # Test with a simple query
        test_query = "PostgreSQL"
        print(f"\n🔍 Testing search for: {test_query}")
        
        # Build payload
        pytrends.build_payload([test_query], timeframe='today 12-m')
        print("✅ Payload built successfully")
        
        # Get interest over time
        interest_data = pytrends.interest_over_time()
        print(f"✅ Interest data retrieved: {len(interest_data)} data points")
        
        if not interest_data.empty:
            print(f"📊 Sample data:")
            print(interest_data.head())
            
            # Check if we can access the payload
            if hasattr(pytrends, 'payload') and pytrends.payload:
                print(f"\n📋 Payload structure:")
                print(f"Keys: {list(pytrends.payload.keys())}")
                
                if 'request' in pytrends.payload:
                    request = pytrends.payload['request']
                    print(f"Request keys: {list(request.keys())}")
                    
                    if 'restriction' in request:
                        restriction = request['restriction']
                        print(f"Restriction keys: {list(restriction.keys())}")
                        
                        if 'complexKeywordsRestriction' in restriction:
                            keywords = restriction['complexKeywordsRestriction']
                            print(f"Keywords: {keywords}")
                            
                            if 'keyword' in keywords:
                                for kw in keywords['keyword']:
                                    print(f"Keyword: {kw}")
                                    if 'topic' in kw and 'mid' in kw['topic']:
                                        print(f"✅ Found topic ID: {kw['topic']['mid']}")
                                        return kw['topic']['mid']
            
            # Try related topics
            print(f"\n🔍 Trying related topics...")
            try:
                related_topics = pytrends.related_topics()
                if related_topics and test_query in related_topics:
                    print(f"✅ Found related topics for {test_query}")
                    top_topics = related_topics[test_query].get('top')
                    if top_topics is not None and not top_topics.empty:
                        print(f"📊 Top related topics:")
                        print(top_topics.head())
                    else:
                        print("❌ No top topics found")
                else:
                    print("❌ No related topics found")
            except Exception as e:
                print(f"⚠️  Could not get related topics: {e}")
            
            print(f"\n💡 Trends data found but no direct ID - may need manual extraction")
            print(f"🔗 Visit: https://trends.google.com/trends/explore?q={test_query}")
            return None
        else:
            print("❌ No trends data found")
            return None
            
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == "__main__":
    print("🧪 Testing pytrends Library Integration")
    print("=" * 50)
    
    trends_id = test_pytrends()
    
    print("\n" + "=" * 50)
    if trends_id:
        print(f"✅ Success! Found trends ID: {trends_id}")
    else:
        print("⚠️  Test completed - trends ID may need manual extraction")
