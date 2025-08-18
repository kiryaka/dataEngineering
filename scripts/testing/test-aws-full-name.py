#!/usr/bin/env python3
"""
Test script to debug Google Trends API for 'AWS (Amazon Web Services)' (exact name from database)
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    from pytrends.request import TrendReq
    import pandas as pd
    print("✅ Successfully imported pytrends and pandas")
except ImportError as e:
    print(f"❌ Import error: {e}")
    sys.exit(1)

def test_aws_full_name():
    """Test Google Trends API for 'AWS (Amazon Web Services)' (exact name)"""
    print("\n🔍 Testing Google Trends API for 'AWS (Amazon Web Services)' (exact name from database)")
    
    try:
        # Initialize pytrends
        print("📡 Initializing pytrends...")
        pytrends = TrendReq(hl='en-US', tz=120)
        
        # Build payload with exact name from database
        print("🔧 Building payload...")
        pytrends.build_payload(['AWS (Amazon Web Services)'], timeframe='today 12-m')
        
        # Test related_queries
        print("📊 Testing related_queries...")
        related_queries = pytrends.related_queries()
        print(f"   Type: {type(related_queries)}")
        print(f"   Content: {related_queries}")
        
        if related_queries:
            print(f"   Keys: {list(related_queries.keys())}")
            
            if 'AWS (Amazon Web Services)' in related_queries:
                print("   ✅ Found 'AWS (Amazon Web Services)' in related_queries")
                
                # Check top queries
                top_queries = related_queries['AWS (Amazon Web Services)'].get('top')
                print(f"   Top queries type: {type(top_queries)}")
                print(f"   Top queries: {top_queries}")
                
                if top_queries is not None and not top_queries.empty:
                    print(f"   ✅ Found {len(top_queries)} top queries")
                    print("   First few rows:")
                    print(top_queries.head())
                else:
                    print("   ❌ No top queries found")
            else:
                print("   ❌ 'AWS (Amazon Web Services)' not found in related_queries")
        else:
            print("   ❌ related_queries is empty/None")
        
        # Test interest_over_time
        print("\n⏰ Testing interest_over_time...")
        try:
            interest = pytrends.interest_over_time()
            print(f"   Type: {type(interest)}")
            if interest is not None and not interest.empty:
                print(f"   Shape: {interest.shape}")
                print("   Columns: {list(interest.columns)}")
                if 'AWS (Amazon Web Services)' in interest.columns:
                    print("   ✅ 'AWS (Amazon Web Services)' found in interest data")
                    print("   First few rows:")
                    print(interest.head())
                else:
                    print("   ❌ 'AWS (Amazon Web Services)' not found in interest data")
            else:
                print("   ❌ No interest data")
        except Exception as e:
            print(f"   ❌ interest_over_time failed: {e}")
            
    except Exception as e:
        print(f"❌ Error testing AWS (Amazon Web Services): {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_aws_full_name()
