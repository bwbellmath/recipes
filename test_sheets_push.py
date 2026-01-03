#!/usr/bin/env python3
"""
Test Google Sheets API integration
"""
import sys
from google_sheets_pusher import GoogleSheetsPusher

def main():
    # Check for credentials.json
    import os
    if not os.path.exists('credentials.json'):
        print("❌ ERROR: credentials.json not found!")
        print()
        print("Please follow these steps:")
        print("1. Go to https://console.cloud.google.com/")
        print("2. Create a project and enable Google Sheets API")
        print("3. Create OAuth 2.0 credentials (Desktop app)")
        print("4. Download as credentials.json")
        print("5. Place it in this directory")
        return

    # Get spreadsheet ID
    if len(sys.argv) < 2:
        print("Usage: python3 test_sheets_push.py YOUR_SPREADSHEET_ID")
        print()
        print("Find your spreadsheet ID in the URL:")
        print("https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit")
        return

    spreadsheet_id = sys.argv[1]

    print("🚀 Testing Google Sheets API Integration")
    print("="*70)
    print()
    print(f"Spreadsheet ID: {spreadsheet_id}")
    print()
    print("Initializing authentication...")
    print("(A browser window will open for authorization on first run)")
    print()

    try:
        # Initialize pusher (will trigger OAuth flow)
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Authentication successful!")
        print()

        # Get sheet info
        info = pusher.get_sheet_info('Recipes')
        if info:
            print(f"✅ Connected to sheet: Recipes")
            print(f"   Sheet ID: {info['properties']['sheetId']}")
            print()
        else:
            print("⚠️  'Recipes' sheet not found. Available sheets:")
            spreadsheet = pusher.service.spreadsheets().get(
                spreadsheetId=spreadsheet_id
            ).execute()
            for sheet in spreadsheet.get('sheets', []):
                print(f"   - {sheet['properties']['title']}")
            print()

        # Ask if they want to push a test recipe
        print("Ready to push a test recipe!")
        print()
        response = input("Push 'Protein Chia Pancakes' to Google Sheets? (y/n): ")

        if response.lower() == 'y':
            print()
            print("Pushing recipe...")
            result = pusher.push_recipe_from_json(
                'json/013_protein_chia_pancakes.json',
                'Recipes'
            )

            if result:
                print()
                print("✅ SUCCESS! Recipe pushed to Google Sheets")
                print(f"   Started at row: {result}")
                print()
                print("Open your Google Sheet to see the recipe!")
            else:
                print()
                print("❌ Failed to push recipe")
        else:
            print("Test complete - authentication is working!")

    except FileNotFoundError as e:
        print(f"❌ Error: {e}")
        print()
        print("Make sure credentials.json is in the current directory")
    except Exception as e:
        print(f"❌ Error: {e}")
        print()
        print("Check that:")
        print("  1. credentials.json is valid")
        print("  2. Spreadsheet ID is correct")
        print("  3. You have access to the spreadsheet")

if __name__ == "__main__":
    main()
