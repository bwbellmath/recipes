#!/usr/bin/env python3
"""
Download recipes from Google Sheets and compare with local XLSX files
"""
import sys
import openpyxl
from openpyxl import Workbook
from google_sheets_pusher import GoogleSheetsPusher

try:
    from config import SPREADSHEET_ID, DEFAULT_SHEET_NAME
    USE_CONFIG = True
except ImportError:
    USE_CONFIG = False

def download_sheet_to_xlsx(pusher, spreadsheet_id, sheet_name, output_file):
    """Download entire sheet as XLSX"""
    try:
        # Get all data from sheet
        result = pusher.service.spreadsheets().values().get(
            spreadsheetId=spreadsheet_id,
            range=f'{sheet_name}!A1:Z1000'
        ).execute()

        values = result.get('values', [])

        if not values:
            print(f"❌ No data in sheet '{sheet_name}'")
            return False

        # Create new workbook
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name

        # Write all values
        for row_idx, row in enumerate(values, 1):
            for col_idx, value in enumerate(row, 1):
                ws.cell(row=row_idx, column=col_idx, value=value)

        # Save
        wb.save(output_file)
        print(f"✅ Downloaded to: {output_file}")
        print(f"   Rows: {len(values)}")
        return True

    except Exception as e:
        print(f"❌ Error downloading: {e}")
        return False

def compare_sheets(downloaded_file, original_file):
    """Compare downloaded sheet with original XLSX"""
    try:
        dl_wb = openpyxl.load_workbook(downloaded_file)
        dl_ws = dl_wb.active

        orig_wb = openpyxl.load_workbook(original_file)
        orig_ws = orig_wb.active

        print(f"\n📊 Comparison:")
        print(f"Downloaded: {dl_ws.max_row} rows, {dl_ws.max_column} cols")
        print(f"Original:   {orig_ws.max_row} rows, {orig_ws.max_column} cols")
        print()

        # Compare first few rows
        print("First 5 rows comparison:")
        for row in range(1, min(6, dl_ws.max_row + 1)):
            print(f"\nRow {row}:")
            for col in range(1, min(10, dl_ws.max_column + 1)):
                dl_val = dl_ws.cell(row=row, column=col).value
                orig_val = orig_ws.cell(row=row, column=col).value if row <= orig_ws.max_row and col <= orig_ws.max_column else None

                if dl_val != orig_val:
                    col_letter = openpyxl.utils.get_column_letter(col)
                    print(f"  {col_letter}: DL='{dl_val}' vs ORIG='{orig_val}'")

    except Exception as e:
        print(f"Error comparing: {e}")

def main():
    if not USE_CONFIG:
        if len(sys.argv) < 2:
            print("Usage: python3 verify_sheets_upload.py [SPREADSHEET_ID] [SHEET_NAME]")
            print("   Or: Create config.py with SPREADSHEET_ID and DEFAULT_SHEET_NAME")
            return
        spreadsheet_id = sys.argv[1]
        sheet_name = sys.argv[2] if len(sys.argv) > 2 else 'Recipes_New'
    else:
        spreadsheet_id = SPREADSHEET_ID
        sheet_name = DEFAULT_SHEET_NAME

    print("🔍 Verify Google Sheets Upload")
    print("="*70)
    print(f"Spreadsheet ID: {spreadsheet_id}")
    print(f"Sheet: {sheet_name}")
    print()

    try:
        # Connect
        print("Connecting to Google Sheets...")
        pusher = GoogleSheetsPusher(spreadsheet_id)
        print("✅ Connected")
        print()

        # Download current sheet
        output_file = f'downloaded_{sheet_name}.xlsx'
        print(f"Downloading sheet '{sheet_name}'...")
        success = download_sheet_to_xlsx(pusher, spreadsheet_id, sheet_name, output_file)

        if not success:
            return

        print()
        print("="*70)
        print(f"✅ Sheet downloaded to: {output_file}")
        print()
        print("You can now:")
        print(f"  1. Open it: open {output_file}")
        print(f"  2. Compare with original: open Recipes.xlsx")
        print(f"  3. Compare with individual recipes in xlsx/ folder")
        print()

        # Ask if they want to compare
        response = input("Compare with a local XLSX file? (y/n): ")
        if response.lower() == 'y':
            print()
            print("Available local XLSX files:")
            import os
            xlsx_files = sorted([f for f in os.listdir('xlsx') if f.endswith('.xlsx')])
            for i, f in enumerate(xlsx_files[:5], 1):
                print(f"  {i}. {f}")
            print()

            choice = input("Enter filename to compare (or Enter to skip): ")
            if choice:
                if choice in xlsx_files:
                    local_file = f'xlsx/{choice}'
                else:
                    local_file = f'xlsx/{choice}' if not choice.startswith('xlsx/') else choice

                if os.path.exists(local_file):
                    compare_sheets(output_file, local_file)
                else:
                    print(f"File not found: {local_file}")

    except Exception as e:
        print(f"❌ Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
