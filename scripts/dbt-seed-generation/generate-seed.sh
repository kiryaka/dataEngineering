#!/bin/bash

# Vibe Lab Tools - dbt Seed Generator Script
# This script generates a CSV seed file from YAML architecture files

echo "🚀 Vibe Lab Tools - dbt Seed Generator"
echo "========================================"

# Check if Python is available
if ! command -v python &> /dev/null; then
    echo "❌ Python is required but not installed"
    exit 1
fi

# Check if PyYAML is installed
if ! python -c "import yaml" &> /dev/null; then
    echo "❌ PyYAML is required but not installed"
    echo "💡 Install with: conda install pyyaml"
    exit 1
fi

# Get the script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "📁 Script directory: $SCRIPT_DIR"
echo "🔍 Looking for YAML files in: ../src/data/columns"
echo "💾 Output will be: ../infra/dbt/project/seeds/raw_tools.csv"
echo ""

# Run the Python script
python generate-tools-seed.py

# Check if the script succeeded
if [ $? -eq 0 ]; then
    echo ""
    echo "✅ Seed generation completed successfully!"
    echo ""
    echo "📋 Next steps:"
    echo "  1. Review the generated CSV file"
    echo "  2. Navigate to dbt project: cd ../infra/dbt/project"
    echo "  3. Run 'dbt seed' to load the data"
    echo "  4. Run 'dbt run' to build the models"
    echo "  5. Run 'dbt test' to validate the data"
else
    echo ""
    echo "❌ Seed generation failed!"
    echo "💡 Check the error messages above"
    exit 1
fi
