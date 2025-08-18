#!/usr/bin/env python3
"""
Investigate pytrends library structure and Google Trends functionality
"""

from pytrends.request import TrendReq
import pandas as pd

def investigate_pytrends():
    """Investigate the pytrends library structure"""
    
    print("🔍 Investigating pytrends library structure...")
    
    # Initialize pytrends
    pytrends = TrendReq(hl='en-US', tz=120)
    
    print(f"✅ pytrends object created")
    print(f"📋 Object type: {type(pytrends)}")
    print(f"📋 Object attributes: {dir(pytrends)}")
    
    # Check if there's a payload attribute
    if hasattr(pytrends, 'payload'):
        print(f"✅ Has 'payload' attribute")
    else:
        print(f"❌ No 'payload' attribute")
    
    # Check if there's a request attribute
    if hasattr(pytrends, 'request'):
        print(f"✅ Has 'request' attribute")
    else:
        print(f"❌ No 'request' attribute")
    
    print("\n" + "="*50)
    print("🔍 Testing Google Trends functionality...")
    
    # Test with a simple query
    test_query = "PostgreSQL"
    print(f"📝 Testing query: {test_query}")
    
    try:
        # Build payload
        pytrends.build_payload([test_query], timeframe='today 12-m')
        print("✅ Payload built successfully")
        
        # Check what attributes are available after building payload
        print(f"\n📋 After build_payload, available attributes:")
        for attr in dir(pytrends):
            if not attr.startswith('_'):
                try:
                    value = getattr(pytrends, attr)
                    if callable(value):
                        print(f"  {attr}: <method>")
                    else:
                        print(f"  {attr}: {type(value)}")
                except:
                    print(f"  {attr}: <error>")
        
        # Try to get interest over time
        print(f"\n📊 Getting interest over time...")
        interest_data = pytrends.interest_over_time()
        
        if not interest_data.empty:
            print(f"✅ Interest data retrieved: {len(interest_data)} data points")
            print(f"📈 Sample data:")
            print(interest_data.head())
            
            # Check the column names
            print(f"\n📋 Interest data columns: {list(interest_data.columns)}")
            
            # Check if the query is in the data
            if test_query in interest_data.columns:
                print(f"✅ Query '{test_query}' found in data")
                avg_interest = interest_data[test_query].mean()
                print(f"📊 Average interest: {avg_interest:.1f}/100")
            else:
                print(f"❌ Query '{test_query}' not found in data")
        else:
            print(f"❌ No interest data retrieved")
        
        # Try to get related topics
        print(f"\n🔍 Getting related topics...")
        try:
            related_topics = pytrends.related_topics()
            if related_topics and test_query in related_topics:
                print(f"✅ Related topics found for {test_query}")
                
                # Check both 'top' and 'rising' topics
                for topic_type in ['top', 'rising']:
                    topics = related_topics[test_query].get(topic_type)
                    if topics is not None and not topics.empty:
                        print(f"📊 {topic_type.title()} related topics:")
                        print(topics.head())
                        print(f"📋 {topic_type.title()} topics columns: {list(topics.columns)}")
                        
                        # Look for topic IDs (mid)
                        if 'mid' in topics.columns:
                            print(f"🎯 Found 'mid' column with topic IDs!")
                            for idx, row in topics.head().iterrows():
                                if 'mid' in row and pd.notna(row['mid']):
                                    print(f"  ✅ Topic ID: {row['mid']} for '{row.get('topic_title', 'Unknown')}'")
                        else:
                            print(f"❌ No 'mid' column found in {topic_type} topics")
                    else:
                        print(f"❌ No {topic_type} topics found")
            else:
                print("❌ No related topics found")
        except Exception as e:
            print(f"⚠️  Error getting related topics: {e}")
            import traceback
            traceback.print_exc()
        
        # Try to get related queries
        print(f"\n🔍 Getting related queries...")
        try:
            related_queries = pytrends.related_queries()
            if related_queries and test_query in related_queries:
                print(f"✅ Related queries found for {test_query}")
                top_queries = related_queries[test_query].get('top')
                if top_queries is not None and not top_queries.empty:
                    print(f"📊 Top related queries:")
                    print(top_queries.head())
                    print(f"📋 Top queries columns: {list(top_queries.columns)}")
                else:
                    print("❌ No top queries found")
            else:
                print("❌ No related queries found")
        except Exception as e:
            print(f"⚠️  Error getting related queries: {e}")
        
        # Check if we can access the internal request data
        print(f"\n🔍 Checking internal request data...")
        
        # Try to access the session
        if hasattr(pytrends, 'session'):
            print(f"✅ Has session attribute")
            session = pytrends.session
            print(f"📋 Session type: {type(session)}")
            
            # Check if we can see the last request
            if hasattr(session, 'history'):
                print(f"✅ Session has history")
                if session.history:
                    last_request = session.history[-1]
                    print(f"📋 Last request URL: {last_request.url}")
                    print(f"📋 Last request method: {last_request.method}")
                    print(f"📋 Last request headers: {dict(last_request.headers)}")
                else:
                    print("❌ No request history")
            else:
                print(f"❌ Session has no history")
        else:
            print(f"❌ No session attribute")
        
    except Exception as e:
        print(f"❌ Error during investigation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    print("🧪 Investigating pytrends and Google Trends")
    print("=" * 50)
    
    investigate_pytrends()
    
    print("\n" + "=" * 50)
    print("🔍 Investigation complete!")
