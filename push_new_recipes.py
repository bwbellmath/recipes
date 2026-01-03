#!/usr/bin/env python3
"""
Push only NEW recipes to Google Sheets (skip existing ones)
"""
import sys
import os
import re
import json
from google_sheets_pusher import GoogleSheetsPusher

def extract_recipe_id_from_filename(filename):
    """Extract 3-digit ID from filename like '013_protein_chia_pancakes.json'"""
    match = re.match(r'^(\d{3})_', filename)
    if match:
        return match.group(1)
    return None

def get_existing_recipe_ids(pusher, spreadsheet_id, sheet_name='Recipes'):
    """Get list of recipe IDs already in the sheet"""
    try:
        result = pusher.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=f'{sheet_name}!G:G'
        ).execute()

        values = result.get('values', [])

        existing_ids = set()
        for row in values:
            if row and row[0]:
                name = row[0]
                # Extract ID from name if it has format like "000_recipe_name"
                match = re.match(r'^(\d{3})', name)
                if match:
                    existing_ids.add(match.group(1))

        return existing_ids
    except:
        return set()

def main():
    if len(sys.argv) < 2:
        print("Usage: python3 push_new_recipes.py YOUR_SPREADSHEET_ID [SHEET_NAME]")
        print("       Default sheet name: Recipes")
        return

    spreadsheet_id = sys.argv[1]
    sheet_name = sys.argv[2] if len(sys.argv) > 2 else 'Recipes'

    print("🚀 Push New Recipes to Google Sheets")
    print("="*70)
    print(f"Sheet: {sheet_name}")
    print()

    try:
        # Connect to Google Sheets
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Connected to Google Sheets")
        print()

        # Get existing recipe IDs
        print("📋 Checking existing recipes in sheet...")
        existing_ids = get_existing_recipe_ids(pusher, spreadsheet_id, sheet_name)

        if existing_ids:
            print(f"Found {len(existing_ids)} existing recipes: {sorted(existing_ids)}")
        else:
            print("Sheet is empty - will push all recipes")
        print()

        # Get all local JSON recipes
        json_dir = 'json'
        json_files = sorted([f for f in os.listdir(json_dir)
                            if f.endswith('.json') and not f.startswith('.')])

        print(f"📁 Found {len(json_files)} local recipe files")
        print()

        # Determine which recipes are new
        new_recipes = []
        skipped_recipes = []

        for json_file in json_files:
            recipe_id = extract_recipe_id_from_filename(json_file)

            if recipe_id is None:
                print(f"⚠️  Skipping {json_file} (no ID found)")
                continue

            if recipe_id in existing_ids:
                skipped_recipes.append((recipe_id, json_file))
            else:
                new_recipes.append((recipe_id, json_file))

        # Show summary
        print("📊 Summary:")
        print(f"  New recipes to push: {len(new_recipes)}")
        print(f"  Existing (skip): {len(skipped_recipes)}")
        print()

        if skipped_recipes:
            print("⏭️  Skipping existing recipes:")
            for recipe_id, filename in skipped_recipes:
                print(f"    [{recipe_id}] {filename}")
            print()

        if not new_recipes:
            print("✅ All recipes already in Google Sheets!")
            print("   Nothing to push.")
            return

        print("📤 New recipes to push:")
        for recipe_id, filename in new_recipes:
            # Load to get name
            with open(os.path.join(json_dir, filename), 'r') as f:
                recipe = json.load(f)
            print(f"    [{recipe_id}] {recipe['name']}")
        print()

        # Confirm
        response = input(f"Push these {len(new_recipes)} new recipes? (y/n): ")

        if response.lower() != 'y':
            print("Cancelled.")
            return

        print()
        print("="*70)
        print("Pushing recipes...")
        print()

        # Push each new recipe
        success_count = 0
        for recipe_id, json_file in new_recipes:
            json_path = os.path.join(json_dir, json_file)

            print(f"📤 [{recipe_id}] Pushing {json_file}...")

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
        print(f"✅ Complete! Pushed {success_count}/{len(new_recipes)} recipes")
        print()
        print("🔗 Open your Google Sheet to see the new recipes!")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
