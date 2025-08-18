#!/usr/bin/env python3
"""
Tool String Key Populator

This script populates tool_string_key values from Google Trends data.
It processes tools one by one, respecting rate limits and handling errors gracefully.

Features:
- Rate limiting and sleep between requests
- Error handling and retry logic
- Progress tracking and logging
- Database transaction management
- Respects Google Trends rate limits
"""

import os
import sys
import time
import logging
import psycopg2
from psycopg2.extras import RealDictCursor
from datetime import datetime, timedelta
import random
import argparse
from typing import Optional, List, Dict, Any
import json
import pandas as pd # Added for pandas

# Configuration
CONFIG = {
    'db_host': 'localhost',
    'db_port': 5433,
    'db_name': 'superset',
    'db_user': 'superset',
    'db_password': 'superset',
            'batch_size': 1,  # Process one tool at a time
        'sleep_between_requests': 15,  # Sleep 15 seconds between requests
        'sleep_jitter': 5,  # Add random jitter up to 5 seconds
        'max_retries': 3,  # Maximum retries for failed attempts
        'retry_delay': 300,  # 5 minutes between retries
        'max_daily_attempts': 100,  # Maximum attempts per day (Google Trends limit)
}

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('tool_string_key_populator.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class ToolStringKeyPopulator:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.db_conn = None
        self.daily_attempts = 0
        self.last_reset_date = datetime.now().date()
        
    def connect_db(self) -> bool:
        """Establish database connection"""
        try:
            self.db_conn = psycopg2.connect(
                host=self.config['db_host'],
                port=self.config['db_port'],
                dbname=self.config['db_name'],
                user=self.config['db_user'],
                password=self.config['db_password']
            )
            logger.info("Database connection established")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to database: {e}")
            return False
    
    def setup_utility_table(self, force_reset: bool = False) -> bool:
        """Create and populate tool_string_keys table if it doesn't exist"""
        try:
            with self.db_conn.cursor() as cursor:
                # Check if table exists
                cursor.execute("""
                    SELECT EXISTS(
                        SELECT 1 FROM information_schema.tables 
                        WHERE table_name = 'tool_string_keys'
                    )
                """)
                table_exists = cursor.fetchone()[0]
                
                if not table_exists:
                    logger.info("Creating tool_string_keys utility table...")
                    
                    # Create the table
                    cursor.execute("""
                        CREATE TABLE tool_string_keys (
                            id SERIAL PRIMARY KEY,
                            tool_id INTEGER NOT NULL,
                            tool_name VARCHAR(200) NOT NULL,
                            string_key VARCHAR(200) UNIQUE,
                            options TEXT[],
                            tried BOOLEAN DEFAULT FALSE,
                            attempts INTEGER DEFAULT 0,
                            last_attempt TIMESTAMP,
                            success BOOLEAN DEFAULT FALSE,
                            error_message TEXT,
                            created_at TIMESTAMP DEFAULT NOW(),
                            updated_at TIMESTAMP DEFAULT NOW()
                        )
                    """)
                    
                    # Create indexes
                    cursor.execute("CREATE INDEX idx_tool_string_keys_tool_id ON tool_string_keys(tool_id)")
                    cursor.execute("CREATE INDEX idx_tool_string_keys_tried ON tool_string_keys(tried)")
                    cursor.execute("CREATE INDEX idx_tool_string_keys_success ON tool_string_keys(success)")
                    cursor.execute("CREATE INDEX idx_tool_string_keys_last_attempt ON tool_string_keys(last_attempt)")
                    
                    # Populate with data from stg_tools
                    logger.info("📥 Populating tool_string_keys table from stg_tools...")
                    
                    # First, check how many tools to process
                    cursor.execute("""
                        SELECT COUNT(*) FROM stg_tools
                    """)
                    total_needed = cursor.fetchone()[0]
                    logger.info(f"   📊 Total tools to process: {total_needed}")
                    
                    cursor.execute("""
                        INSERT INTO tool_string_keys (tool_id, tool_name)
                        SELECT tool_id, tool_name 
                        FROM stg_tools
                    """)
                    
                    inserted_count = cursor.rowcount
                    logger.info(f"   ✅ Inserted {inserted_count} tools into tool_string_keys table")
                    
                    if inserted_count != total_needed:
                        logger.warning(f"   ⚠️  Expected {total_needed} tools, but inserted {inserted_count}")
                    
                    self.db_conn.commit()
                    logger.info("✅ tool_string_keys table created and populated successfully")
                else:
                    if force_reset:
                        logger.info("🔄 Force reset requested - truncating and repopulating tool_string_keys table...")
                        cursor.execute("TRUNCATE tool_string_keys RESTART IDENTITY")
                        
                        # Repopulate with fresh data from stg_tools
                        cursor.execute("""
                            INSERT INTO tool_string_keys (tool_id, tool_name)
                            SELECT tool_id, tool_name 
                            FROM stg_tools
                        """)
                        
                        inserted_count = cursor.rowcount
                        logger.info(f"   ✅ Repopulated {inserted_count} tools in tool_string_keys table")
                        self.db_conn.commit()
                    else:
                        logger.info("✅ tool_string_keys table already exists, continuing with existing data")
                    
                    # Check how many tools are left to process
                    cursor.execute("""
                        SELECT COUNT(*) FROM tool_string_keys WHERE tried = FALSE
                    """)
                    remaining_count = cursor.fetchone()[0]
                    logger.info(f"📊 {remaining_count} tools remaining to process")
                
                return True
                
        except Exception as e:
            logger.error(f"Error setting up utility table: {e}")
            self.db_conn.rollback()
            return False
    
    def disconnect_db(self):
        """Close database connection"""
        if self.db_conn:
            self.db_conn.close()
            logger.info("Database connection closed")
    
    def reset_daily_counter_if_needed(self):
        """Reset daily attempts counter if it's a new day"""
        current_date = datetime.now().date()
        if current_date != self.last_reset_date:
            self.daily_attempts = 0
            self.last_reset_date = current_date
            logger.info("Daily attempts counter reset")
    
    def get_next_tool_to_process(self) -> Optional[Dict[str, Any]]:
        """Get the next tool that hasn't been tried yet"""
        try:
            with self.db_conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT tsk.id, tsk.tool_id, tsk.tool_name, tsk.attempts
                    FROM tool_string_keys tsk
                    JOIN stg_tools st ON tsk.tool_id = st.tool_id
                    WHERE tsk.tried = FALSE 
                    ORDER BY tsk.attempts ASC, tsk.id ASC 
                    LIMIT 1
                """)
                result = cursor.fetchone()
                
                if result:
                    logger.info(f"🔍 Next tool to process: ID={result['tool_id']}, Name='{result['tool_name']}', Attempts={result['attempts']}")
                else:
                    logger.info("🔍 No more tools to process")
                
                return result
        except Exception as e:
            logger.error(f"❌ Error getting next tool: {e}")
            return None
    
    def mark_tool_as_tried(self, tool_id: int, success: bool, string_key: Optional[str] = None, 
                          options: Optional[List[str]] = None, error_message: Optional[str] = None):
        """Mark a tool as tried and update results"""
        try:
            with self.db_conn.cursor() as cursor:
                if success and string_key:
                    logger.info(f"✅ Updating tool {tool_id} with SUCCESS:")
                    logger.info(f"   📝 String key: '{string_key}'")
                    logger.info(f"   📋 Options tried: {options}")
                    
                    cursor.execute("""
                        UPDATE tool_string_keys 
                        SET tried = TRUE, 
                            success = TRUE, 
                            string_key = %s, 
                            options = %s, 
                            attempts = attempts + 1,
                            last_attempt = NOW(),
                            updated_at = NOW()
                        WHERE tool_id = %s
                    """, (string_key, options, tool_id))
                    
                    # Note: We only update the utility table, not the dbt models
                    # The final data will come from joining stg_tools with tool_string_keys
                    
                    logger.info(f"💾 Database updated successfully for tool {tool_id}")
                else:
                    logger.info(f"❌ Updating tool {tool_id} with FAILURE:")
                    logger.info(f"   🚫 Error message: '{error_message or 'No string key found'}'")
                    
                    cursor.execute("""
                        UPDATE tool_string_keys 
                        SET tried = TRUE, 
                            success = FALSE, 
                            attempts = attempts + 1,
                            last_attempt = NOW(),
                            error_message = %s,
                            updated_at = NOW()
                        WHERE tool_id = %s
                    """, (error_message or "No string key found", tool_id))
                    
                    logger.info(f"💾 Database updated successfully for tool {tool_id}")
                
                self.db_conn.commit()
                logger.info(f"🔄 Tool {tool_id} marked as tried (attempts incremented)")
                
        except Exception as e:
            logger.error(f"❌ Error updating tool {tool_id}: {e}")
            self.db_conn.rollback()
    
    def get_google_trends_options(self, tool_name: str) -> Optional[List[str]]:
        """
        Get Google Trends options for a tool name using pytrends related_queries.
        Tries multiple variations of the tool name to get the best results.
        Returns options in "name(score)" format for easy review.
        """
        logger.info(f"🌐 Calling Google Trends API for tool: '{tool_name}'")
        
        try:
            from pytrends.request import TrendReq
            
            # Initialize pytrends
            pytrends = TrendReq(hl='en-US', tz=120)
            
            # Generate variations of the tool name to try
            name_variations = self._generate_name_variations(tool_name)
            logger.info(f"🔍 Trying {len(name_variations)} name variations: {name_variations}")
            
            for variation in name_variations:
                logger.info(f"📡 Trying variation: '{variation}'")
                
                try:
                    # Build payload for this variation
                    pytrends.build_payload([variation], timeframe='today 12-m')
                    
                    # Get related queries
                    related_queries = pytrends.related_queries()
                    
                    if related_queries and variation in related_queries:
                        top_queries = related_queries[variation].get('top')
                        if top_queries is not None and not top_queries.empty:
                            logger.info(f"✅ Found {len(top_queries)} top queries for '{variation}'")
                            
                            # Store options in "name(score)" format
                            options = []
                            for idx, row in top_queries.head(20).iterrows():
                                if 'query' in row and 'value' in row and pd.notna(row['query']):
                                    query = row['query']
                                    score = row['value']
                                    if query and score is not None:
                                        option_with_score = f"{query}({score})"
                                        options.append(option_with_score)
                            
                            logger.info(f"🎯 Generated {len(options)} options with scores from '{variation}'")
                            return options
                        else:
                            logger.info(f"⚠️  No top queries for '{variation}'")
                    else:
                        logger.info(f"⚠️  No related queries for '{variation}'")
                        
                except Exception as e:
                    logger.warning(f"⚠️  Error trying variation '{variation}': {e}")
                    continue
            
            # If no variations worked, check if original tool has interest data
            logger.info(f"📊 No variations worked, checking interest_over_time for original name...")
            try:
                pytrends.build_payload([tool_name], timeframe='today 12-m')
                interest = pytrends.interest_over_time()
                if interest is not None and not interest.empty and tool_name in interest.columns:
                    # Tool exists in Google Trends but no related queries
                    logger.warning(f"⚠️  Tool '{tool_name}' exists in Google Trends but no related queries, using tool name as fallback")
                    return [tool_name]  # Use tool name as fallback
                else:
                    # Tool doesn't exist in Google Trends at all
                    logger.warning(f"⚠️  Tool '{tool_name}' not found in Google Trends, setting string_key to NULL")
                    return None
            except Exception as e:
                logger.error(f"❌ Error checking interest_over_time: {e}")
                return None
            
        except Exception as e:
            logger.error(f"❌ Google Trends API error for '{tool_name}': {e}")
            return None
    
    def _generate_name_variations(self, tool_name: str) -> List[str]:
        """
        Generate variations of a tool name to try with Google Trends API.
        Strips parentheses if they exist, otherwise uses original name.
        """
        # Strip parentheses if they exist
        if '(' in tool_name:
            clean_name = tool_name.split('(')[0].strip()
            return [clean_name]
        else:
            # No parentheses, use as-is
            return [tool_name]
    
    def find_best_string_key(self, tool_name: str, options: List[str]) -> Optional[str]:
        """
        Find the best string key from the options.
        Selects the option with the highest score (first option after sorting by score).
        """
        logger.info(f"🔍 Selecting best string key for '{tool_name}' from {len(options)} options")
        
        if not options:
            logger.warning(f"⚠️  No options available for '{tool_name}'")
            return None
        
        # Sort options by score (highest first) and pick the first one
        # Options are in "name(score)" format, so we can extract scores
        def extract_score(option):
            try:
                if '(' in option and option.endswith(')'):
                    score_str = option.split('(')[-1].rstrip(')')
                    return int(score_str)
                return 0
            except:
                return 0
        
        # Sort by score (highest first)
        sorted_options = sorted(options, key=extract_score, reverse=True)
        
        # Log all options with their scores
        for i, option in enumerate(sorted_options):
            score = extract_score(option)
            logger.info(f"   📋 Option {i+1}: '{option}' (score: {score})")
        
        # Pick the highest scoring option
        selected = sorted_options[0] if sorted_options else None
        if selected:
            score = extract_score(selected)
            logger.info(f"   ✅ Selected: '{selected}' (highest score: {score})")
        
        return selected
    
    def process_single_tool(self, tool_data: Dict[str, Any]) -> bool:
        """Process a single tool to find its string key"""
        tool_id = tool_data['tool_id']
        tool_name = tool_data['tool_name']
        
        logger.info(f"🚀 Processing tool {tool_id}: '{tool_name}'")
        logger.info(f"   📊 Tool ID: {tool_id}")
        logger.info(f"   📝 Tool Name: '{tool_name}'")
        logger.info(f"   🔢 Previous attempts: {tool_data['attempts']}")
        
        try:
            # Get Google Trends options
            logger.info(f"   🌐 Step 1: Getting Google Trends options...")
            options = self.get_google_trends_options(tool_name)
            
            if not options:
                logger.warning(f"   ❌ No options found for tool '{tool_name}'")
                self.mark_tool_as_tried(tool_id, False, error_message="No Google Trends options found")
                return False
            
            # Find the best string key
            logger.info(f"   🔍 Step 2: Selecting best string key...")
            string_key = self.find_best_string_key(tool_name, options)
            
            if string_key:
                logger.info(f"   ✅ SUCCESS: Found string key '{string_key}' for tool '{tool_name}'")
                self.mark_tool_as_tried(tool_id, True, string_key, options)
                return True
            else:
                logger.warning(f"   ❌ FAILURE: Could not determine best string key for tool '{tool_name}'")
                self.mark_tool_as_tried(tool_id, False, error_message="Could not determine best string key")
                return False
                
        except Exception as e:
            logger.error(f"   💥 ERROR: Exception while processing tool '{tool_name}': {e}")
            self.mark_tool_as_tried(tool_id, False, error_message=str(e))
            return False
    
    def run(self):
        """Main execution loop"""
        if not self.connect_db():
            return
        
        # Setup utility table if needed
        if not self.setup_utility_table(force_reset=False):
            logger.error("Failed to setup utility table")
            return
        
        logger.info("Starting tool string key population process")
        
        try:
            while True:
                # Reset daily counter if needed
                self.reset_daily_counter_if_needed()
                
                # Check if we've hit daily limit
                if self.daily_attempts >= self.config['max_daily_attempts']:
                    logger.warning(f"🚫 Daily attempts limit reached ({self.daily_attempts}/{self.config['max_daily_attempts']})")
                    logger.info("😴 Sleeping for 1 hour before continuing...")
                    time.sleep(3600)  # Sleep for 1 hour
                    continue
                
                # Get next tool to process
                tool_data = self.get_next_tool_to_process()
                
                if not tool_data:
                    logger.info("No more tools to process. All done!")
                    break
                
                # Process the tool
                logger.info(f"🔄 Processing tool {self.daily_attempts + 1}/{self.config['max_daily_attempts']} for today")
                success = self.process_single_tool(tool_data)
                
                # Update daily counter
                self.daily_attempts += 1
                logger.info(f"📊 Daily progress: {self.daily_attempts}/{self.config['max_daily_attempts']} attempts used")
                
                # Sleep between requests (with jitter)
                base_sleep = self.config['sleep_between_requests']
                jitter = random.uniform(0, self.config['sleep_jitter'])
                sleep_time = base_sleep + jitter
                
                logger.info(f"😴 Rate limiting: Sleeping before next request...")
                logger.info(f"   ⏱️  Base sleep: {base_sleep}s")
                logger.info(f"   🎲 Random jitter: +{jitter:.1f}s")
                logger.info(f"   💤 Total sleep: {sleep_time:.1f}s")
                
                time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            logger.info("Process interrupted by user")
        except Exception as e:
            logger.error(f"Unexpected error: {e}")
        finally:
            self.disconnect_db()
            logger.info("Process finished")


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description='Tool String Key Populator')
    parser.add_argument('--force-reset', action='store_true', 
                       help='Force reset and repopulate the utility table')
    args = parser.parse_args()
    
    populator = ToolStringKeyPopulator(CONFIG)
    
    if args.force_reset:
        logger.info("🔄 Force reset mode enabled")
        if not populator.connect_db():
            return
        if not populator.setup_utility_table(force_reset=True):
            logger.error("Failed to setup utility table with force reset")
            return
        populator.disconnect_db()
        logger.info("✅ Utility table reset complete. Run without --force-reset to start processing.")
        return
    
    populator.run()


if __name__ == "__main__":
    main()
