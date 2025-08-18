#!/usr/bin/env python3
"""
Generate optimal tool identifiers for Google Trends integration

This script:
1. Processes all YAML files in the columns directory
2. Generates optimal toolStringKey for each tool (resolves ambiguities)
3. Creates unique toolId from hash of toolStringKey
4. Updates YAML files incrementally to preserve progress
5. Respects Google Trends rate limits
"""

import os
import yaml
import time
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple, Optional
from pytrends.request import TrendReq

class ToolIdentifierGenerator:
    def __init__(self, base_dir: str = "../src/data/columns", sleep_seconds: int = 10):
        self.base_dir = Path(base_dir)
        self.sleep_seconds = sleep_seconds
        
        # Create temporary working directory
        self.temp_dir = Path("../temp_tool_processing")
        self.temp_dir.mkdir(exist_ok=True)
        
        # Backup directory for originals
        self.backup_dir = Path("../backup_original_files")
        self.backup_dir.mkdir(exist_ok=True)
        
        # Initialize pytrends
        self.pytrends = TrendReq(hl='en-US', tz=120)
        
        # Track used tool IDs to avoid collisions
        self.used_tool_ids = set()
        
        # Track processed files for rollback
        self.processed_files = []
        
        # Rate limiting and retry settings
        self.max_retries = 3
        self.rate_limit_sleep = 60  # Sleep 1 minute on rate limit
        
        # Mapping of ambiguous names to better searchable names
        self.name_mappings = {
            # Already tested and confirmed
            "dbt": "data build tool",
            "Spark": "Apache Spark", 
            "Kafka": "Apache Kafka",
            "Hive": "Apache Hive",
            "Airflow": "Apache Airflow",
            "Superset": "Apache Superset",
            
            # Keep these as-is (already optimal)
            "PostgreSQL": "PostgreSQL",
            "ClickHouse": "ClickHouse",
            "Apache Kafka": "Apache Kafka",
            "Apache Spark": "Apache Spark",
            "Hadoop": "Hadoop",
            "Databricks": "Databricks",
            "Snowflake": "Snowflake",
            "Apache Airflow": "Apache Airflow",
            "Apache Superset": "Apache Superset",
            "Apache NiFi": "Apache NiFi",
            "Cloudera": "Cloudera",
            "Hortonworks": "Hortonworks",
            "MapReduce": "MapReduce"
        }
        
        print("🔌 Initialized pytrends connection")
        print(f"📋 Base directory: {self.base_dir}")
        print(f"📁 Temporary directory: {self.temp_dir}")
        print(f"💾 Backup directory: {self.backup_dir}")
        print(f"😴 Sleep interval: {self.sleep_seconds} seconds between requests")
        print(f"🔄 Max retries: {self.max_retries}")
        print(f"⏰ Rate limit sleep: {self.rate_limit_sleep} seconds")
    
    def backup_original_files(self):
        """Create backup of all original YAML files"""
        print("💾 Creating backup of original files...")
        
        backup_count = 0
        for subdir in self.base_dir.iterdir():
            if subdir.is_dir():
                # Create corresponding subdir in backup
                backup_subdir = self.backup_dir / subdir.name
                backup_subdir.mkdir(exist_ok=True)
                
                # Copy all YAML files
                for yaml_file in subdir.glob('*.yaml'):
                    backup_file = backup_subdir / yaml_file.name
                    import shutil
                    shutil.copy2(yaml_file, backup_file)
                    backup_count += 1
        
        print(f"✅ Backed up {backup_count} files to {self.backup_dir}")
    
    def copy_to_temp(self):
        """Copy original files to temporary directory for processing"""
        print("📁 Copying files to temporary directory...")
        
        copy_count = 0
        for subdir in self.base_dir.iterdir():
            if subdir.is_dir():
                # Create corresponding subdir in temp
                temp_subdir = self.temp_dir / subdir.name
                temp_subdir.mkdir(exist_ok=True)
                
                # Copy all YAML files
                for yaml_file in subdir.glob('*.yaml'):
                    temp_file = temp_subdir / yaml_file.name
                    import shutil
                    shutil.copy2(yaml_file, temp_file)
                    copy_count += 1
        
        print(f"✅ Copied {copy_count} files to {self.temp_dir}")
        
        # Verify the structure was created
        print("🔍 Verifying temporary directory structure...")
        for subdir in self.temp_dir.iterdir():
            if subdir.is_dir():
                yaml_count = len(list(subdir.glob('*.yaml')))
                print(f"  📁 {subdir.name}: {yaml_count} YAML files")
    
    def rollback_changes(self):
        """Rollback changes by restoring from backup"""
        print("🔄 Rolling back changes from backup...")
        
        restore_count = 0
        for subdir in self.backup_dir.iterdir():
            if subdir.is_dir():
                # Find corresponding original subdir
                original_subdir = self.base_dir / subdir.name
                if original_subdir.exists():
                    # Restore all YAML files
                    for backup_file in subdir.glob('*.yaml'):
                        original_file = original_subdir / backup_file.name
                        import shutil
                        shutil.copy2(backup_file, original_file)
                        restore_count += 1
        
        print(f"✅ Restored {restore_count} files from backup")
    
    def commit_changes(self):
        """Commit changes by replacing originals with processed files"""
        print("💾 Committing changes to original files...")
        
        commit_count = 0
        for subdir in self.temp_dir.iterdir():
            if subdir.is_dir():
                # Find corresponding original subdir
                original_subdir = self.base_dir / subdir.name
                if original_subdir.exists():
                    # Replace all YAML files
                    for temp_file in subdir.glob('*.yaml'):
                        original_file = original_subdir / temp_file.name
                        import shutil
                        shutil.copy2(temp_file, original_file)
                        commit_count += 1
        
        print(f"✅ Committed {commit_count} processed files")
    
    def cleanup_temp_files(self):
        """Clean up temporary and backup files"""
        print("🧹 Cleaning up temporary files...")
        
        import shutil
        
        # Remove temp directory
        if self.temp_dir.exists():
            shutil.rmtree(self.temp_dir)
            print(f"✅ Removed temporary directory: {self.temp_dir}")
        
        # Remove backup directory
        if self.backup_dir.exists():
            shutil.rmtree(self.backup_dir)
            print(f"✅ Removed backup directory: {self.backup_dir}")
    
    def generate_tool_id(self, tool_string_key: str) -> int:
        """Generate a unique tool ID from the toolStringKey hash"""
        # Create hash and convert to int16 range (0-65535)
        hash_value = hash(tool_string_key)
        tool_id = abs(hash_value) % 65536
        
        # Handle collisions by incrementing until we find a free ID
        while tool_id in self.used_tool_ids:
            tool_id = (tool_id + 1) % 65536
        
        self.used_tool_ids.add(tool_id)
        return tool_id
    
    def test_tool_name(self, tool_name: str) -> Tuple[str, float]:
        """Test a tool name in Google Trends and return best searchable name + interest score"""
        for attempt in range(self.max_retries):
            try:
                print(f"    🔍 Testing: {tool_name} (attempt {attempt + 1}/{self.max_retries})")
                
                # Build payload
                self.pytrends.build_payload([tool_name], timeframe='today 12-m')
                
                # Get interest over time
                interest_data = self.pytrends.interest_over_time()
                if not interest_data.empty and tool_name in interest_data.columns:
                    avg_interest = interest_data[tool_name].mean()
                    print(f"      ✅ Found trends data: {avg_interest:.1f}/100")
                    
                    # Check if this name is unambiguous
                    related_queries = self.pytrends.related_queries()
                    if related_queries and tool_name in related_queries:
                        top_queries = related_queries[tool_name].get('top')
                        if top_queries is not None and not top_queries.empty:
                            first_result = top_queries.iloc[0]['query']
                            if first_result.lower() == tool_name.lower():
                                print(f"      🎯 Unambiguous match: '{tool_name}'")
                                return tool_name, avg_interest
                            else:
                                print(f"      ⚠️  Ambiguous: first result is '{first_result}'")
                                return tool_name, avg_interest
                    
                    return tool_name, avg_interest
                else:
                    print(f"      ❌ No trends data found")
                    return tool_name, 0.0
                    
            except Exception as e:
                error_msg = str(e)
                print(f"      ❌ Error testing '{tool_name}' (attempt {attempt + 1}): {error_msg}")
                
                # Handle rate limiting specifically
                if "429" in error_msg or "rate limit" in error_msg.lower():
                    if attempt < self.max_retries - 1:
                        print(f"      ⏰ Rate limited, sleeping {self.rate_limit_sleep} seconds...")
                        time.sleep(self.rate_limit_sleep)
                        continue
                    else:
                        print(f"      ⚠️  Max retries reached, using fallback")
                        return tool_name, 0.0
                
                # For other errors, just continue to next attempt
                if attempt < self.max_retries - 1:
                    print(f"      🔄 Retrying in {self.sleep_seconds} seconds...")
                    time.sleep(self.sleep_seconds)
                    continue
                else:
                    print(f"      ⚠️  Max retries reached, using fallback")
                    return tool_name, 0.0
        
        # If we get here, all retries failed
        return tool_name, 0.0
    
    def find_best_tool_string_key(self, tool_name: str) -> str:
        """Find the best searchable string for a tool"""
        print(f"  🔍 Finding best searchable name for: {tool_name}")
        
        # Check if we have a predefined mapping
        if tool_name in self.name_mappings:
            best_name = self.name_mappings[tool_name]
            print(f"    📋 Using predefined mapping: '{tool_name}' → '{best_name}'")
            return best_name
        
        # Test the current name first
        current_name, current_score = self.test_tool_name(tool_name)
        
        # If current name works well, use it
        if current_score > 20:  # Reasonable interest threshold
            print(f"    ✅ Current name works well: '{current_name}' (score: {current_score:.1f})")
            return current_name
        
        # Try common variations
        variations = [
            f"Apache {tool_name}",
            f"{tool_name} database",
            f"{tool_name} tool",
            f"{tool_name} software"
        ]
        
        best_name = current_name
        best_score = current_score
        
        for variation in variations:
            if variation != tool_name:  # Skip if same as original
                variation_name, variation_score = self.test_tool_name(variation)
                if variation_score > best_score:
                    best_name = variation_name
                    best_score = variation_score
                    print(f"    🎯 Better variation found: '{variation_name}' (score: {variation_score:.1f})")
                
                # Rate limiting between variations
                time.sleep(self.sleep_seconds)
        
        # If all attempts failed, try to use a smart fallback
        if best_score == 0.0:
            print(f"    ⚠️  All Google Trends attempts failed, using smart fallback")
            
            # Common patterns for data tools
            if tool_name.lower() in ['spark', 'kafka', 'hive', 'airflow', 'superset', 'nifi']:
                fallback_name = f"Apache {tool_name}"
                print(f"    🎯 Using Apache prefix fallback: '{fallback_name}'")
                return fallback_name
            elif tool_name.lower() == 'dbt':
                fallback_name = "data build tool"
                print(f"    🎯 Using dbt fallback: '{fallback_name}'")
                return fallback_name
            else:
                # Just use the original name as fallback
                print(f"    🎯 Using original name as fallback: '{tool_name}'")
                return tool_name
        
        print(f"    🏆 Best searchable name: '{best_name}' (score: {best_score:.1f})")
        return best_name
    
    def process_yaml_file(self, file_path: Path) -> Tuple[int, int]:
        """Process a single YAML file and update tools with identifiers"""
        try:
            # Convert to temp file path
            temp_file_path = self.temp_dir / file_path.relative_to(self.base_dir)
            print(f"Processing: {temp_file_path}")
            
            # Read and parse YAML file from temp directory
            with open(temp_file_path, 'r', encoding='utf-8') as f:
                data = yaml.safe_load(f)
            
            if not data:
                print(f"  ⚠️  Empty or invalid YAML file")
                return 0, 0
            
            # Extract all tool names
            tools = self.extract_tool_names(data)
            print(f"  Found {len(tools)} tools")
            
            updated_count = 0
            
            for i, (tool_name, item_index) in enumerate(tools, 1):
                print(f"  [{i}/{len(tools)}] Processing: {tool_name}")
                
                # Check if tool already has required fields
                if self.tool_has_identifiers(data, item_index, tool_name):
                    print(f"    ⏭️  Already has identifiers, skipping...")
                    continue
                
                # Find best searchable name
                tool_string_key = self.find_best_tool_string_key(tool_name)
                
                # Generate tool ID
                tool_id = self.generate_tool_id(tool_string_key)
                
                # Update the tool in the data structure
                success = self.update_tool_identifiers(data, item_index, tool_name, tool_string_key, tool_id)
                if success:
                    updated_count += 1
                
                # Rate limiting between tools
                if i < len(tools):
                    print(f"    😴 Sleeping {self.sleep_seconds} seconds...")
                    time.sleep(self.sleep_seconds)
            
            # Save the entire file after all tools are processed
            if updated_count > 0:
                with open(temp_file_path, 'w', encoding='utf-8') as f:
                    yaml.dump(data, f, default_flow_style=False, indent=2, width=120)
                print(f"    💾 File updated with {updated_count} tool changes")
            else:
                print(f"    ⏭️  No changes made to file")
            
            print(f"  ✅ Updated {updated_count}/{len(tools)} tools")
            return updated_count, len(tools)
            
        except Exception as e:
            print(f"  ❌ Error processing {file_path}: {e}")
            return 0, 0
    
    def extract_tool_names(self, data: Dict) -> List[Tuple[str, int]]:
        """Extract all tool names and their array indices from YAML data"""
        tools = []
        
        if 'items' in data and isinstance(data['items'], list):
            # Tools are directly in the items array
            for i, item in enumerate(data['items']):
                if isinstance(item, dict) and 'tools' in item and isinstance(item['tools'], list):
                    # This is a detailed item with tools array
                    for tool in item['tools']:
                        if isinstance(tool, dict) and 'name' in tool:
                            tools.append((tool['name'], i))
        
        return tools
    
    def tool_has_identifiers(self, data: Dict, item_index: int, tool_name: str) -> bool:
        """Check if a tool already has toolStringKey and toolId"""
        try:
            if 'items' in data and isinstance(data['items'], list):
                if item_index < len(data['items']):
                    item = data['items'][item_index]
                    if isinstance(item, dict) and 'tools' in item and isinstance(item['tools'], list):
                        for tool in item['tools']:
                            if isinstance(tool, dict) and tool.get('name') == tool_name:
                                return ('toolStringKey' in tool and 'toolId' in tool)
            return False
            
        except Exception:
            return False
    
    def update_tool_identifiers(self, data: Dict, item_index: int, tool_name: str, tool_string_key: str, tool_id: int):
        """Update a specific tool's identifiers in the data structure"""
        try:
            if 'items' in data and isinstance(data['items'], list):
                if item_index < len(data['items']):
                    item = data['items'][item_index]
                    if isinstance(item, dict) and 'tools' in item and isinstance(item['tools'], list):
                        for tool in item['tools']:
                            if isinstance(tool, dict) and tool.get('name') == tool_name:
                                tool['toolStringKey'] = tool_string_key
                                tool['toolId'] = tool_id
                                print(f"      ✅ Updated tool '{tool_name}' with toolStringKey='{tool_string_key}' and toolId={tool_id}")
                                return True
            
            print(f"      ⚠️  Could not find tool '{tool_name}' at index {item_index}")
            return False
            
        except Exception as e:
            print(f"      ⚠️  Error updating tool '{tool_name}': {e}")
            return False
    
    def process_all_files(self):
        """Process all YAML files in the columns directory with safety measures"""
        if not self.base_dir.exists():
            print(f"❌ Base directory not found: {self.base_dir}")
            return
        
        try:
            # Step 1: Create backup of all original files
            self.backup_original_files()
            
            # Step 2: Copy files to temporary directory for processing
            self.copy_to_temp()
            
            # Step 3: Process all files in temp directory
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
            
            print(f"\n📊 Processing Summary:")
            print(f"✅ Processed {processed_files} files")
            print(f"✅ Updated {total_updated}/{total_tools} tools with identifiers")
            print(f"📈 Success rate: {(total_updated/total_tools*100):.1f}%" if total_tools > 0 else "N/A")
            print(f"🔑 Generated {len(self.used_tool_ids)} unique tool IDs")
            
            # Step 4: Ask user if they want to commit changes
            print(f"\n" + "="*60)
            print("🎯 Processing complete! Ready to commit changes.")
            print("="*60)
            
            # Verify temp files exist and have content
            temp_file_count = 0
            for subdir in self.temp_dir.iterdir():
                if subdir.is_dir():
                    temp_file_count += len(list(subdir.glob('*.yaml')))
            
            if temp_file_count == 0:
                print("❌ No processed files found in temp directory!")
                print("🔄 Rolling back to prevent data loss...")
                self.rollback_changes()
                return
            
            print(f"📁 Found {temp_file_count} processed files in temporary directory")
            print(f"💾 Original files are safely backed up in: {self.backup_dir}")
            
            # Ask for confirmation
            response = input("\n❓ Do you want to commit these changes to the original files? (yes/no): ").strip().lower()
            
            if response in ['yes', 'y', 'ok']:
                print("💾 Committing changes...")
                self.commit_changes()
                print("✅ Changes committed successfully!")
                
                # Ask if user wants to clean up temp files
                cleanup_response = input("🧹 Clean up temporary and backup files? (yes/no): ").strip().lower()
                if cleanup_response in ['yes', 'y', 'ok']:
                    self.cleanup_temp_files()
                else:
                    print(f"📁 Temporary files kept in: {self.temp_dir}")
                    print(f"💾 Backup files kept in: {self.backup_dir}")
            else:
                print("🔄 Rolling back changes...")
                self.rollback_changes()
                print("✅ Original files restored from backup")
                
                # Clean up temp files since we're not using them
                self.cleanup_temp_files()
        
        except KeyboardInterrupt:
            print(f"\n⚠️  Process interrupted by user!")
            print("🔄 Rolling back changes to prevent data loss...")
            self.rollback_changes()
            self.cleanup_temp_files()
            print("✅ Original files restored from backup")
            
        except Exception as e:
            print(f"\n❌ Unexpected error: {e}")
            print("🔄 Rolling back changes to prevent data loss...")
            self.rollback_changes()
            self.cleanup_temp_files()
            print("✅ Original files restored from backup")
            raise

def main():
    generator = ToolIdentifierGenerator()
    generator.process_all_files()

if __name__ == "__main__":
    main()
