#!/usr/bin/env python3
"""
Convenience wrapper that uses config.py for spreadsheet ID

Usage:
  python3 sync_recipes.py                    # Push all recipes
  python3 sync_recipes.py check              # Check status
  python3 sync_recipes.py new                # Push only new recipes
  python3 sync_recipes.py update 013         # Update recipe 013
"""
import sys
import os

# Import config
try:
    from config import SPREADSHEET_ID, DEFAULT_SHEET_NAME
except ImportError:
    print("❌ Error: config.py not found!")
    print()
    print("Please create config.py from the template:")
    print("  cp config.py.template config.py")
    print("  # Then edit config.py with your spreadsheet ID")
    sys.exit(1)

def main():
    if len(sys.argv) < 2:
        # Default: push all recipes
        print(f"Using Spreadsheet ID: {SPREADSHEET_ID}")
        print(f"Using Sheet: {DEFAULT_SHEET_NAME}")
        print()
        os.system(f'python3 push_all_to_new_sheet.py {SPREADSHEET_ID}')
        return

    command = sys.argv[1]

    if command == 'check':
        print(f"Checking status of {DEFAULT_SHEET_NAME}...")
        print()
        os.system(f'python3 check_sheet_status.py {SPREADSHEET_ID} {DEFAULT_SHEET_NAME}')

    elif command == 'new':
        print(f"Pushing new recipes to {DEFAULT_SHEET_NAME}...")
        print()
        os.system(f'python3 push_new_recipes.py {SPREADSHEET_ID} {DEFAULT_SHEET_NAME}')

    elif command == 'update':
        if len(sys.argv) < 3:
            print("Usage: python3 sync_recipes.py update RECIPE_ID")
            print("Example: python3 sync_recipes.py update 013")
            return

        recipe_id = sys.argv[2]
        print(f"Updating recipe {recipe_id} in {DEFAULT_SHEET_NAME}...")
        print()
        os.system(f'python3 update_recipe.py {SPREADSHEET_ID} {recipe_id} {DEFAULT_SHEET_NAME}')

    elif command == 'all':
        print(f"Pushing all recipes to {DEFAULT_SHEET_NAME}...")
        print()
        os.system(f'python3 push_all_to_new_sheet.py {SPREADSHEET_ID}')

    else:
        print("Unknown command!")
        print()
        print("Usage:")
        print("  python3 sync_recipes.py           # Push all recipes")
        print("  python3 sync_recipes.py check     # Check status")
        print("  python3 sync_recipes.py new       # Push only new")
        print("  python3 sync_recipes.py update 013 # Update recipe")
        print("  python3 sync_recipes.py all       # Push all (same as default)")

if __name__ == "__main__":
    main()
