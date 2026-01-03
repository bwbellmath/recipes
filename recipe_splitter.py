#!/usr/bin/env python3
"""
Improved recipe splitter that correctly identifies individual recipes
"""
import openpyxl
import json
import os
import re
from typing import List, Tuple, Dict, Any
from recipe_converter import RecipeTreeConverter


def find_all_recipes(xlsx_path: str) -> List[Tuple[int, str, float]]:
    """
    Find all recipe start rows in the workbook.

    Returns list of (row_number, recipe_name, portion)
    """
    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb['Recipes']

    recipes = []

    for row in range(2, ws.max_row + 1):  # Skip header row 1
        portion = ws.cell(row=row, column=2).value  # Column B
        name = ws.cell(row=row, column=7).value     # Column G

        # A recipe row has both portion and name
        if portion and name and name != "Ingredients":
            recipes.append((row, str(name).strip(), portion))

    return recipes


def get_recipe_end_row(start_row: int, next_start_row: int, ws) -> int:
    """
    Find where a recipe ends (last row before next recipe or empty rows)
    """
    # Default: end just before next recipe
    end_row = next_start_row - 1

    # But also stop at empty rows
    for row in range(start_row + 1, next_start_row):
        # Check if row is completely empty
        is_empty = all(
            ws.cell(row=row, column=col).value is None
            for col in range(1, 15)
        )
        if is_empty:
            end_row = row - 1
            break

    return end_row


def split_recipes_individually(xlsx_path: str = 'Recipes.xlsx',
                               json_dir: str = 'json',
                               xlsx_dir: str = 'xlsx'):
    """
    Split recipes into individual files, one per recipe
    """
    os.makedirs(json_dir, exist_ok=True)
    os.makedirs(xlsx_dir, exist_ok=True)

    wb = openpyxl.load_workbook(xlsx_path)
    ws = wb['Recipes']

    # Find all recipes
    recipes = find_all_recipes(xlsx_path)

    print(f"Found {len(recipes)} recipes:\n")

    converter = RecipeTreeConverter(xlsx_path)

    for idx, (start_row, recipe_name, portion) in enumerate(recipes):
        # Find end row (either next recipe start or empty row)
        if idx < len(recipes) - 1:
            next_start = recipes[idx + 1][0]
        else:
            next_start = ws.max_row + 1

        end_row = get_recipe_end_row(start_row, next_start, ws)

        print(f"{idx:02d}. {recipe_name}")
        print(f"    Rows: {start_row}-{end_row} ({end_row - start_row + 1} rows)")
        print(f"    Portion: {portion}")

        # Convert to tree
        tree = converter.xlsx_to_tree(start_row, end_row)

        # Create safe filename
        safe_name = re.sub(r'[^a-z0-9]+', '_', recipe_name.lower())
        safe_name = safe_name.strip('_')
        base_filename = f"{idx:03d}_{safe_name}"

        # Save JSON
        json_path = os.path.join(json_dir, f"{base_filename}.json")
        with open(json_path, 'w') as f:
            json.dump(tree, f, indent=2)
        print(f"    ✓ Saved: {json_path}")

        # Save XLSX
        xlsx_path = os.path.join(xlsx_dir, f"{base_filename}.xlsx")
        converter.tree_to_xlsx(tree, xlsx_path)
        print(f"    ✓ Saved: {xlsx_path}")
        print()

    print(f"{'='*70}")
    print(f"Split {len(recipes)} recipes successfully!")
    print(f"JSON files: {json_dir}/")
    print(f"XLSX files: {xlsx_dir}/")


if __name__ == "__main__":
    split_recipes_individually()
