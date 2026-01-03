#!/usr/bin/env python3
"""
Update an EXISTING recipe in Google Sheets

⚠️  WARNING: This will REPLACE the existing recipe data!
Use with caution - requires multiple confirmations.
"""
import sys
import os
import re
import json
from google_sheets_pusher import GoogleSheetsPusher

def extract_recipe_id_from_filename(filename):
    """Extract 3-digit ID from filename"""
    match = re.match(r'^(\d{3})_', filename)
    if match:
        return match.group(1)
    return None

def find_recipe_in_sheet(pusher, spreadsheet_id, recipe_id, recipe_name):
    """
    Find the row range where a recipe exists in the sheet.
    Returns (start_row, end_row) or None if not found.
    """
    try:
        # Get all recipe names from column G
        result = pusher.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range='Recipes!G:G'
        ).execute()

        values = result.get('values', [])

        # Find rows matching this recipe
        matching_rows = []
        for idx, row in enumerate(values, 1):
            if row and row[0]:
                name = row[0]
                # Check if this row matches our recipe ID or name
                if re.match(rf'^{recipe_id}', name) or name == recipe_name:
                    matching_rows.append(idx)

        if not matching_rows:
            return None

        # Recipe spans from first match until next recipe or empty row
        start_row = matching_rows[0]

        # Find end row (next recipe or empty section)
        end_row = start_row
        for idx in range(start_row + 1, len(values) + 1):
            if idx > len(values):
                break

            row = values[idx - 1] if idx <= len(values) else []

            # Check if this is a new recipe (has portion in col B)
            if idx - 1 < len(values):
                portion_result = pusher.service.spreadsheets().values().get(
                    spreadsheetId=spreadsheet_id,
                    range=f'Recipes!B{idx}'
                ).execute()
                portion_values = portion_result.get('values', [])

                # If we hit another recipe, stop
                if portion_values and portion_values[0]:
                    # Check if not the first row of current recipe
                    if idx > start_row:
                        end_row = idx - 1
                        break

            # If row is completely empty, stop
            if not row or not any(row):
                end_row = idx - 1
                break

            end_row = idx

        return (start_row, end_row)

    except Exception as e:
        print(f"Error finding recipe: {e}")
        return None

def delete_recipe_rows(pusher, spreadsheet_id, start_row, end_row):
    """Delete rows from the sheet"""
    try:
        # Get sheet ID
        sheet_info = pusher.get_sheet_info('Recipes')
        if not sheet_info:
            return False

        sheet_id = sheet_info['properties']['sheetId']

        # Delete rows
        request = {
            'deleteDimension': {
                'range': {
                    'sheetId': sheet_id,
                    'dimension': 'ROWS',
                    'startIndex': start_row - 1,  # 0-indexed
                    'endIndex': end_row  # Exclusive
                }
            }
        }

        body = {'requests': [request]}
        pusher.service.spreadsheets().batchUpdate(
            spreadsheetId=spreadsheet_id,
            body=body
        ).execute()

        return True
    except Exception as e:
        print(f"Error deleting rows: {e}")
        return False

def main():
    if len(sys.argv) < 3:
        print("Usage: python3 update_recipe.py YOUR_SPREADSHEET_ID RECIPE_ID")
        print()
        print("Example: python3 update_recipe.py abc123xyz 013")
        print("         (updates recipe 013_protein_chia_pancakes)")
        print()
        print("Available recipes:")
        json_files = sorted([f for f in os.listdir('json')
                            if f.endswith('.json') and not f.startswith('.')])
        for f in json_files:
            recipe_id = extract_recipe_id_from_filename(f)
            if recipe_id:
                print(f"  [{recipe_id}] {f}")
        return

    spreadsheet_id = sys.argv[1]
    target_recipe_id = sys.argv[2]

    print("⚠️  UPDATE EXISTING RECIPE")
    print("="*70)
    print()
    print("WARNING: This will REPLACE the existing recipe in Google Sheets!")
    print()

    try:
        # Find the JSON file
        json_file = None
        for f in os.listdir('json'):
            if f.startswith(f"{target_recipe_id}_") and f.endswith('.json'):
                json_file = f
                break

        if not json_file:
            print(f"❌ Recipe {target_recipe_id} not found in json/ directory")
            return

        json_path = os.path.join('json', json_file)

        # Load recipe
        with open(json_path, 'r') as f:
            recipe = json.load(f)

        print(f"📄 Local recipe: [{target_recipe_id}] {recipe['name']}")
        print(f"   File: {json_file}")
        print(f"   Ingredients: {len(recipe['ingredients'])}")
        print(f"   Steps: {len(recipe['steps'])}")
        print()

        # Connect to Google Sheets
        print("🔗 Connecting to Google Sheets...")
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Connected")
        print()

        # Find recipe in sheet
        print("🔍 Searching for recipe in sheet...")
        location = find_recipe_in_sheet(pusher, spreadsheet_id, target_recipe_id, recipe['name'])

        if not location:
            print(f"❌ Recipe {target_recipe_id} not found in Google Sheets!")
            print()
            print("Maybe you want to push it as a new recipe instead?")
            print("Use: python3 push_new_recipes.py")
            return

        start_row, end_row = location
        row_count = end_row - start_row + 1

        print(f"✅ Found recipe in sheet:")
        print(f"   Rows: {start_row}-{end_row} ({row_count} rows)")
        print()

        # Show what will happen
        print("="*70)
        print("WHAT WILL HAPPEN:")
        print(f"  1. DELETE rows {start_row}-{end_row} from Google Sheet")
        print(f"  2. INSERT updated recipe at row {start_row}")
        print("="*70)
        print()

        # First confirmation
        response1 = input("⚠️  Continue with update? (yes/no): ")
        if response1.lower() != 'yes':
            print("Cancelled.")
            return

        print()
        # Second confirmation
        print(f"⚠️  FINAL CONFIRMATION")
        print(f"This will REPLACE {row_count} rows in your Google Sheet!")
        response2 = input("Type the recipe ID to confirm: ")

        if response2 != target_recipe_id:
            print("❌ Confirmation failed. Cancelled.")
            return

        print()
        print("="*70)
        print("Updating recipe...")
        print()

        # Delete old version
        print(f"🗑️  Deleting old version (rows {start_row}-{end_row})...")
        if delete_recipe_rows(pusher, spreadsheet_id, start_row, end_row):
            print("   ✅ Deleted")
        else:
            print("   ❌ Failed to delete")
            return

        print()

        # Push new version
        print(f"📤 Pushing updated recipe...")
        # Note: After deletion, the row numbers shift, but pusher.push_recipe_from_json
        # finds the next empty row automatically
        result = pusher.push_recipe_from_json(json_path, 'Recipes')

        if result:
            print(f"   ✅ Updated! Now at row {result}")
            print()
            print("="*70)
            print("✅ SUCCESS! Recipe updated in Google Sheets")
        else:
            print("   ❌ Failed to push updated recipe")
            print()
            print("⚠️  WARNING: Old version was deleted but new version failed to push!")
            print("   You may need to manually push the recipe")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
