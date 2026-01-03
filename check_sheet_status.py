#!/usr/bin/env python3
"""
Check what recipes are already in Google Sheets
"""
import sys
import re
from google_sheets_pusher import GoogleSheetsPusher

def extract_recipe_id(recipe_name):
    """
    Extract 3-digit ID from recipe name.
    Handles formats like "000_korean_pie_crust" or just the name
    """
    # Try to find 3-digit number at start
    match = re.match(r'^(\d{3})', recipe_name)
    if match:
        return match.group(1)
    return None

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 check_sheet_status.py YOUR_SPREADSHEET_ID [SHEET_NAME]")
        print("       Default sheet name: Recipes")
        return

    spreadsheet_id = sys.argv[1]
    sheet_name = sys.argv[2] if len(sys.argv) > 2 else 'Recipes'

    print("📊 Checking Google Sheets Status")
    print("="*70)
    print(f"Sheet: {sheet_name}")
    print()

    try:
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Connected to Google Sheets")
        print()

        # Get all values from column G (recipe names)
        result = pusher.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=f'{sheet_name}!G:G'
        ).execute()

        values = result.get('values', [])

        if not values:
            print("📭 Sheet is EMPTY - no recipes found")
            print()
            print("You can push all your local recipes!")
            return

        print(f"Found {len(values)} rows in the sheet")
        print()

        # Find recipe names (skip header and empty rows)
        recipes_in_sheet = []
        for idx, row in enumerate(values, 1):
            if row and row[0]:
                name = row[0]
                # Skip header row
                if name == "Ingredients" or name == "Name":
                    continue
                recipes_in_sheet.append({
                    'row': idx,
                    'name': name,
                    'id': extract_recipe_id(name)
                })

        print("🍳 Recipes in Google Sheet:")
        print("-"*70)
        for recipe in recipes_in_sheet:
            id_str = f"[{recipe['id']}]" if recipe['id'] else "[???]"
            print(f"  Row {recipe['row']:4d}: {id_str} {recipe['name']}")

        print()
        print(f"Total recipes in sheet: {len(recipes_in_sheet)}")

        # Get IDs that are present
        sheet_ids = set(r['id'] for r in recipes_in_sheet if r['id'])
        print()
        print(f"Recipe IDs present: {sorted(sheet_ids)}")

    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("Make sure:")
        print("  1. credentials.json exists")
        print("  2. Spreadsheet ID is correct")
        print("  3. You have access to the spreadsheet")

if __name__ == "__main__":
    main()
