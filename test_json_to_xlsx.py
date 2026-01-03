#!/usr/bin/env python3
"""
Test JSON to XLSX conversion by generating XLSX files from all JSON files
"""
import json
import os
from recipe_converter import RecipeTreeConverter

def test_all_conversions():
    """Convert all JSON files to individual XLSX files"""
    json_dir = 'json'
    xlsx_dir = 'xlsx'

    os.makedirs(xlsx_dir, exist_ok=True)

    converter = RecipeTreeConverter()

    json_files = sorted([f for f in os.listdir(json_dir) if f.endswith('.json') and not f.startswith('.')])

    print(f"Converting {len(json_files)} JSON files to XLSX...\n")

    for json_file in json_files:
        json_path = os.path.join(json_dir, json_file)
        xlsx_file = json_file.replace('.json', '.xlsx')
        xlsx_path = os.path.join(xlsx_dir, xlsx_file)

        print(f"Converting: {json_file} -> {xlsx_file}")

        # Load JSON
        with open(json_path, 'r') as f:
            tree = json.load(f)

        # Convert to XLSX
        converter.tree_to_xlsx(tree, xlsx_path)

        print(f"  ✓ Created {xlsx_path}")
        print(f"  Recipe: {tree['name']}")
        print(f"  Portions: {tree.get('portion', 'N/A')}")
        print(f"  Ingredients: {len(tree['ingredients'])}")
        print(f"  Steps: {len(tree.get('steps', []))}")
        print()

    print(f"\n{'='*60}")
    print(f"Conversion complete! Check the xlsx/ directory")
    print(f"Files created: {len(json_files)}")

if __name__ == "__main__":
    test_all_conversions()
