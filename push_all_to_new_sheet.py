#!/usr/bin/env python3
"""
Push ALL local recipes to the new "Recipes_New" sheet
"""
import sys
import os
import json
from google_sheets_pusher import GoogleSheetsPusher

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 push_all_to_new_sheet.py YOUR_SPREADSHEET_ID")
        return

    spreadsheet_id = sys.argv[1]
    sheet_name = "Recipes_New"

    print("🚀 Push All Recipes to Recipes_New Sheet")
    print("="*70)
    print()

    try:
        # Connect to Google Sheets
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Connected to Google Sheets")
        print()

        # Check if Recipes_New sheet exists
        print(f"📋 Checking for '{sheet_name}' sheet...")
        info = pusher.get_sheet_info(sheet_name)

        if not info:
            print(f"❌ Sheet '{sheet_name}' not found!")
            print()
            print("Available sheets:")
            spreadsheet = pusher.service.spreadsheets().get(
                spreadsheetId=spreadsheet_id
            ).execute()
            for sheet in spreadsheet.get('sheets', []):
                print(f"   - {sheet['properties']['title']}")
            print()
            print(f"Please create a sheet named '{sheet_name}' in your Google Sheet first.")
            return

        print(f"✅ Found '{sheet_name}' sheet")
        print()

        # Get all local JSON recipes
        json_dir = 'json'
        json_files = sorted([f for f in os.listdir(json_dir)
                            if f.endswith('.json') and not f.startswith('.')])

        print(f"📁 Found {len(json_files)} local recipe files:")
        print()

        # Load and show all recipes
        recipes = []
        for json_file in json_files:
            json_path = os.path.join(json_dir, json_file)
            with open(json_path, 'r') as f:
                recipe = json.load(f)
            recipes.append((json_file, recipe))

            # Extract ID from filename
            recipe_id = json_file.split('_')[0] if '_' in json_file else '???'
            print(f"  [{recipe_id}] {recipe['name']}")

        print()
        print("="*70)
        print(f"Ready to push {len(recipes)} recipes to '{sheet_name}'")
        print()

        # Confirm
        response = input(f"Push all {len(recipes)} recipes? (y/n): ")

        if response.lower() != 'y':
            print("Cancelled.")
            return

        print()
        print("="*70)
        print("Pushing recipes...")
        print()

        # Push each recipe
        success_count = 0
        for json_file, recipe in recipes:
            json_path = os.path.join(json_dir, json_file)
            recipe_id = json_file.split('_')[0] if '_' in json_file else '???'

            print(f"📤 [{recipe_id}] {recipe['name']}")
            print(f"   File: {json_file}")

            try:
                result = pusher.push_recipe_from_json(json_path, sheet_name)

                if result:
                    success_count += 1
                    print(f"   ✅ Pushed to row {result}")
                else:
                    print(f"   ❌ Failed")
            except Exception as e:
                print(f"   ❌ Error: {e}")

            print()

        print("="*70)
        print(f"✅ Complete! Pushed {success_count}/{len(recipes)} recipes")
        print()
        print(f"🔗 Open your Google Sheet and check the '{sheet_name}' tab!")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
