#!/usr/bin/env python3
"""
Test script to process a single YAML file with the improved tool identifier generator
"""

import importlib.util
from pathlib import Path

def test_single_file():
    """Test with a single YAML file"""
    
    # Load the module dynamically
    spec = importlib.util.spec_from_file_location("generate_tool_identifiers", "generate-tool-identifiers.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    
    # Initialize the generator
    generator = module.ToolIdentifierGenerator(sleep_seconds=15)  # More conservative rate limiting
    
    # Ensure temp directory structure is created
    print("📁 Setting up temporary directory structure...")
    generator.copy_to_temp()
    
    # Test with just one file
    test_file = Path("../src/data/columns/enablers/security.yaml")
    
    if test_file.exists():
        print(f"🧪 Testing with single file: {test_file}")
        print("=" * 60)
        
        # Process just this one file
        updated, total = generator.process_yaml_file(test_file)
        
        print(f"\n📊 Test Results:")
        print(f"✅ Updated: {updated}/{total} tools")
        print(f"🔑 Generated {len(generator.used_tool_ids)} unique tool IDs")
        
        # Show what was created
        print(f"\n📁 Temporary files created:")
        for subdir in generator.temp_dir.iterdir():
            if subdir.is_dir():
                for yaml_file in subdir.glob('*.yaml'):
                    print(f"  📄 {yaml_file}")
        
    else:
        print(f"❌ Test file not found: {test_file}")

if __name__ == "__main__":
    test_single_file()
