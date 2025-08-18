#!/usr/bin/env python3
"""
Test script for related_topics_widget_list to find topic IDs
"""

from pytrends.request import TrendReq
import pandas as pd
import json

def test_widget_list():
    """Test the related_topics_widget_list attribute"""
    
    print("🔍 Testing related_topics_widget_list for topic IDs...")
    
    try:
        # Initialize pytrends
        pytrends = TrendReq(hl='en-US', tz=120)
        print("✅ pytrends initialized")
        
        # Build payload for Apache Spark
        pytrends.build_payload(["Apache Spark"], geo='US')
        print("✅ Payload built for Apache Spark")
        
        # Check the related_topics_widget_list attribute
        print(f"\n📋 Checking related_topics_widget_list...")
        if hasattr(pytrends, 'related_topics_widget_list'):
            widget_list = pytrends.related_topics_widget_list
            print(f"✅ Found related_topics_widget_list: {type(widget_list)}")
            print(f"📋 Length: {len(widget_list) if widget_list else 'None'}")
            
            if widget_list:
                print(f"📋 Content:")
                for i, widget in enumerate(widget_list):
                    print(f"  Widget {i}: {type(widget)}")
                    if isinstance(widget, dict):
                        print(f"    Keys: {list(widget.keys())}")
                        # Look for topic information
                        if 'request' in widget:
                            request = widget['request']
                            print(f"    Request keys: {list(request.keys())}")
                            
                            if 'restriction' in request:
                                restriction = request['restriction']
                                print(f"    Restriction keys: {list(restriction.keys())}")
                                
                                if 'complexKeywordsRestriction' in restriction:
                                    keywords = restriction['complexKeywordsRestriction']
                                    print(f"    Keywords: {keywords}")
                                    
                                    if 'keyword' in keywords:
                                        for kw in keywords['keyword']:
                                            print(f"      Keyword: {kw}")
                                            if 'topic' in kw and 'mid' in kw['topic']:
                                                print(f"        🎯 Found topic ID: {kw['topic']['mid']}")
                                                print(f"        Title: {kw['topic'].get('title', 'Unknown')}")
                                                print(f"        Type: {kw['topic'].get('type', 'Unknown')}")
                        else:
                            print(f"    No 'request' key found")
                    else:
                        print(f"    Not a dict: {widget}")
            else:
                print("❌ related_topics_widget_list is empty or None")
        else:
            print("❌ No related_topics_widget_list attribute found")
        
        # Also check if we can access the internal request data differently
        print(f"\n🔍 Checking other potential sources...")
        
        # Try to access the internal request data
        if hasattr(pytrends, '_get_data'):
            print("✅ Has _get_data method")
        
        if hasattr(pytrends, 'requests_args'):
            print(f"✅ Has requests_args: {pytrends.requests_args}")
        
        # Try to manually construct the related topics request
        print(f"\n🔍 Trying manual related topics request...")
        try:
            # Get the base URL and try to construct the request manually
            base_url = pytrends.RELATED_TOPICS_URL
            print(f"📋 Related topics URL: {base_url}")
            
            # Check if we can see the last request in the session
            if hasattr(pytrends, 'session') and pytrends.session:
                print("✅ Has session")
                # Try to see what cookies and headers we have
                print(f"📋 Cookies: {pytrends.cookies}")
                print(f"📋 Headers: {pytrends.headers}")
            else:
                print("❌ No session attribute")
                
        except Exception as e:
            print(f"⚠️  Error checking manual request: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Testing related_topics_widget_list for Topic IDs")
    print("=" * 50)
    
    test_widget_list()
    
    print("\n" + "=" * 50)
    print("🔍 Test complete!")
