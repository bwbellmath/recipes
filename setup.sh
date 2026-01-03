#!/bin/bash
# Setup script for Recipe Management System

echo "Recipe Management System - Setup"
echo "================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: python3 not found. Please install Python 3.10+"
    exit 1
fi

echo "✓ Python3 found: $(python3 --version)"
echo ""

# Install dependencies
echo "Installing Python dependencies..."
pip3 install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "Error: Failed to install dependencies"
    exit 1
fi

echo "✓ Dependencies installed"
echo ""

# Create directories
echo "Creating directory structure..."
mkdir -p json
mkdir -p xlsx

echo "✓ Directories created"
echo ""

# Check for Recipes.xlsx
if [ -f "Recipes.xlsx" ]; then
    echo "✓ Found Recipes.xlsx"
    echo ""
    echo "Converting recipes to JSON..."
    python3 recipe_converter.py

    if [ $? -eq 0 ]; then
        echo "✓ Recipes converted successfully"
    else
        echo "⚠ Warning: Recipe conversion had issues"
    fi
else
    echo "⚠ Warning: Recipes.xlsx not found"
    echo "  Please add your Recipes.xlsx file to this directory"
fi

echo ""
echo "Setup complete!"
echo ""
echo "Next steps:"
echo "1. If you haven't already, add your Recipes.xlsx to this directory"
echo "2. For Google Sheets integration:"
echo "   - Download credentials.json from Google Cloud Console"
echo "   - Update SPREADSHEET_ID in google_sheets_pusher.py"
echo "   - Run: python3 google_sheets_pusher.py"
echo ""
echo "For more information, see README.md"
