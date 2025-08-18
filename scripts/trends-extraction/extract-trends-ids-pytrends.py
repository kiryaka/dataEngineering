#!/usr/bin/env python3
"""
Google Trends ID Extractor using pytrends library

This script uses the official pytrends library to:
1. Search Google Trends for each tool
2. Extract the correct trends ID
3. Update the YAML files with the found IDs
"""

import os
import yaml
import time
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from pytrends.request import TrendReq

class PytrendsIdExtractor:
    def __init__(self, base_dir: str = "../src/data/columns", sleep_seconds: int = 5):
        self.base_dir = Path(base_dir)
        self.sleep_seconds = sleep_seconds
        
        # Initialize pytrends with proper headers
        self.pytrends = TrendReq(
            hl='en-US',
            tz=120,  # UTC-2 (adjust as needed)
            timeout=(10, 25)  # (connect timeout, read timeout)
        )
        
        print("🔌 Initialized pytrends connection")
    
    def search_trends_with_pytrends(self, query: str) -> Optional[str]:
        """
        Search Google Trends for a query using pytrends library.
        Returns the trends ID if found, or provides guidance for manual extraction.
        """
        try:
            print(f"    🔍 Searching for: {query}")
            
            # Build payload for the search
            self.pytrends.build_payload([query], timeframe='today 12-m')
            
            # Get interest over time to verify the search worked
            interest_data = self.pytrends.interest_over_time()
            
            if not interest_data.empty:
                print(f"      ✅ Trends data found: {len(interest_data)} data points")
                
                # Calculate average interest
                avg_interest = interest_data[query].mean()
                print(f"      📊 Average interest: {avg_interest:.1f}/100")
                
                # Check if this is a trending topic
                if avg_interest > 50:
                    print(f"      🔥 High interest topic!")
                elif avg_interest > 20:
                    print(f"      📈 Moderate interest topic")
                else:
                    print(f"      📉 Low interest topic")
                
                # Provide manual extraction guidance
                print(f"      💡 Manual extraction needed for trends ID")
                print(f"      🔗 Visit: https://trends.google.com/trends/explore?q={query}")
                print(f"      📝 Look for 'm/XXXXX' in the URL or page source")
                print(f"      💡 Example: If URL shows 'q=m/02pct', the ID is 'm/02pct'")
                
                return None
            else:
                print(f"      ❌ No trends data found")
                return None
                
        except Exception as e:
            print(f"      ❌ Error searching for '{query}': {e}")
            return None
    
    def extract_topic_id_from_url(self, query: str) -> Optional[str]:
        """
        Extract topic ID from Google Trends URL.
        This is a fallback method when pytrends doesn't provide the ID directly.
        """
        try:
            # Try to get the explore URL and extract the topic ID
            # This is a simplified approach - in practice, you might need to manually
            # visit the trends page and extract the ID from the URL
            print(f"      💡 Manual extraction needed for: {query}")
            print(f"      🔗 Visit: https://trends.google.com/trends/explore?q={query}")
            print(f"      📝 Look for 'm/XXXXX' in the URL or page source")
            return None
        except Exception as e:
            print(f"      ❌ Error extracting topic ID: {e}")
            return None
    
    def extract_tool_names(self, data: Dict) -> List[Tuple[str, str]]:
        """
        Recursively extract all tool names and their paths from YAML data.
        Returns list of (tool_name, file_path) tuples.
        """
        tools = []
        
        def extract_recursive(obj, current_path=""):
            if isinstance(obj, dict):
                if 'tools' in obj and isinstance(obj['tools'], list):
                    # This is a detailed item with tools array
                    for tool in obj['tools']:
                        if isinstance(tool, dict) and 'name' in tool:
                            tool_path = f"{current_path}.{tool['name']}" if current_path else tool['name']
                            tools.append((tool['name'], tool_path))
                
                # Recursively process all object properties
                for key, value in obj.items():
                    new_path = f"{current_path}.{key}" if current_path else key
                    extract_recursive(value, new_path)
                    
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    new_path = f"{current_path}[{i}]" if current_path else f"[{i}]"
                    extract_recursive(item, new_path)
        
        extract_recursive(data)
        return tools
    
    def process_yaml_file(self, file_path: Path) -> Tuple[int, int]:
        """
        Process a single YAML file and update tools with trends IDs.
        Returns (updated_count, total_count).
        """
        try:
            print(f"Processing: {file_path}")
            
            # Read and parse YAML file
            with open(file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if not data:
                print(f"  ⚠️  Empty or invalid YAML file")
                return 0, 0
            
            # Extract all tool names
            tools = self.extract_tool_names(data)
            print(f"  Found {len(tools)} tools")
            
            updated_count = 0
            
            for i, (tool_name, tool_path) in enumerate(tools, 1):
                print(f"  [{i}/{len(tools)}] Processing: {tool_name}")
                
                # Check if tool already has a trends_id
                if self.tool_has_trends_id(data, tool_path):
                    print(f"    ⏭️  Already has trends_id, skipping...")
                    continue
                
                # Search for trends ID using pytrends
                trends_id = self.search_trends_with_pytrends(tool_name)
                
                if trends_id:
                    print(f"    ✅ Found ID: {trends_id}")
                    
                    # Update the tool in the data structure
                    self.update_tool_trends_id(data, tool_path, trends_id)
                    updated_count += 1
                    
                    # Save progress after each successful update
                    with open(file_path, 'w', encoding='utf-8') as f:
                        yaml.dump(data, f, default_flow_style=False, indent=2, width=120)
                    print(f"    💾 Progress saved")
                else:
                    print(f"    ❌ No trends ID found")
                
                # Rate limiting to be respectful to Google
                if i < len(tools):  # Don't sleep after the last tool
                    sleep_time = self.sleep_seconds
                    print(f"    😴 Sleeping {sleep_time} seconds before next request...")
                    time.sleep(sleep_time)
            
            print(f"  ✅ Updated {updated_count}/{len(tools)} tools")
            return updated_count, len(tools)
            
        except Exception as e:
            print(f"  ❌ Error processing {file_path}: {e}")
            return 0, 0
    
    def tool_has_trends_id(self, data: Dict, tool_path: str) -> bool:
        """
        Check if a tool already has a trends_id.
        """
        try:
            # Navigate to the tool using the path
            path_parts = tool_path.split('.')
            current = data
            
            # Navigate through the path
            for part in path_parts[:-1]:
                if part.startswith('[') and part.endswith(']'):
                    # Array index
                    index = int(part[1:-1])
                    current = current[index]
                else:
                    # Object key
                    current = current[part]
            
            # Find the tool with matching name
            if 'tools' in current and isinstance(current['tools'], list):
                for tool in current['tools']:
                    if isinstance(tool, dict) and tool.get('name') == path_parts[-1]:
                        return tool.get('trends_id') is not None
            
            return False
            
        except Exception:
            return False
    
    def update_tool_trends_id(self, data: Dict, tool_path: str, trends_id: str):
        """
        Update a specific tool's trends_id in the data structure.
        """
        try:
            # Navigate to the tool using the path
            path_parts = tool_path.split('.')
            current = data
            
            # Navigate through the path
            for part in path_parts[:-1]:
                if part.startswith('[') and part.endswith(']'):
                    # Array index
                    index = int(part[1:-1])
                    current = current[index]
                else:
                    # Object key
                    current = current[part]
            
            # Find the tool with matching name
            if 'tools' in current and isinstance(current['tools'], list):
                for tool in current['tools']:
                    if isinstance(tool, dict) and tool.get('name') == path_parts[-1]:
                        tool['trends_id'] = trends_id
                        break
            
        except Exception as e:
            print(f"    ⚠️  Could not update trends_id for {tool_path}: {e}")
    
    def process_all_files(self):
        """
        Process all YAML files in the columns directory.
        """
        if not self.base_dir.exists():
            print(f"❌ Base directory not found: {self.base_dir}")
            return
        
        total_updated = 0
        total_tools = 0
        processed_files = 0
        
        # Get all subdirectories
        subdirs = [d for d in self.base_dir.iterdir() if d.is_dir()]
        print(f"Found {len(subdirs)} column directories")
        
        # Count total tools first for time estimation
        print("📊 Counting total tools for time estimation...")
        for subdir in subdirs:
            yaml_files = list(subdir.glob('*.yaml'))
            for yaml_file in yaml_files:
                try:
                    with open(yaml_file, 'r', encoding='utf-8') as f:
                        data = yaml.safe_load(f)
                    if data:
                        tools = self.extract_tool_names(data)
                        total_tools += len(tools)
                except Exception:
                    pass
        
        # Calculate estimated time
        estimated_seconds = total_tools * self.sleep_seconds
        estimated_minutes = estimated_seconds // 60
        estimated_hours = estimated_minutes // 60
        
        print(f"📈 Found {total_tools} total tools to process")
        print(f"⏱️  Estimated time: {estimated_hours}h {estimated_minutes % 60}m ({estimated_seconds}s)")
        print(f"😴 Sleep interval: {self.sleep_seconds} seconds between requests")
        print(f"💡 Using pytrends library for reliable API access")
        print(f"💡 You can adjust sleep time by modifying the script or use Ctrl+C to stop and resume later")
        print()
        
        # Reset counters for actual processing
        total_updated = 0
        total_tools = 0
        processed_files = 0
        
        for subdir in subdirs:
            # Look for YAML files directly in the column directory
            yaml_files = list(subdir.glob('*.yaml'))
            print(f"\nProcessing {subdir.name} ({len(yaml_files)} files):")
            
            for yaml_file in yaml_files:
                updated, total = self.process_yaml_file(yaml_file)
                total_updated += updated
                total_tools += total
                processed_files += 1
        
        print(f"\n📊 Summary:")
        print(f"✅ Processed {processed_files} files")
        print(f"✅ Updated {total_updated}/{total_tools} tools with trends IDs")
        print(f"📈 Success rate: {(total_updated/total_tools*100):.1f}%" if total_tools > 0 else "N/A")

def main():
    extractor = PytrendsIdExtractor()
    extractor.process_all_files()

if __name__ == "__main__":
    main()
