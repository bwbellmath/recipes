#!/usr/bin/env python3
"""
Google Sheets integration for pushing recipes.

This module handles:
- Authentication with Google Sheets API
- Pushing individual recipes to Google Sheets
- Preserving formatting (merged cells, borders)
"""
import os
import json
from typing import Dict, List, Any, Optional
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import pickle


# If modifying these scopes, delete the file token.pickle
SCOPES = ['https://www.googleapis.com/auth/spreadsheets']


class GoogleSheetsPusher:
    """Push recipes to Google Sheets with formatting"""

    def __init__(self, spreadsheet_id: str):
        """
        Initialize with Google Sheets ID.

        Args:
            spreadsheet_id: The ID of your Google Sheets document
                           (from the URL: https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit)
        """
        self.spreadsheet_id = spreadsheet_id
        self.creds = None
        self.service = None
        self._authenticate()

    def _authenticate(self):
        """Handle Google Sheets API authentication"""
        # The file token.pickle stores the user's access and refresh tokens
        if os.path.exists('token.pickle'):
            with open('token.pickle', 'rb') as token:
                self.creds = pickle.load(token)

        # If there are no (valid) credentials available, let the user log in
        if not self.creds or not self.creds.valid:
            if self.creds and self.creds.expired and self.creds.refresh_token:
                self.creds.refresh(Request())
            else:
                # Check for service account first
                if os.path.exists('credentials.json'):
                    flow = InstalledAppFlow.from_client_secrets_file(
                        'credentials.json', SCOPES)
                    self.creds = flow.run_local_server(port=0)
                else:
                    raise FileNotFoundError(
                        "credentials.json not found. Please download from Google Cloud Console:\n"
                        "1. Go to https://console.cloud.google.com/\n"
                        "2. Create a project or select existing one\n"
                        "3. Enable Google Sheets API\n"
                        "4. Create OAuth 2.0 credentials\n"
                        "5. Download as credentials.json"
                    )

            # Save the credentials for the next run
            with open('token.pickle', 'wb') as token:
                pickle.dump(self.creds, token)

        self.service = build('sheets', 'v4', credentials=self.creds)

    def get_sheet_info(self, sheet_name: str = 'Recipes') -> Optional[Dict]:
        """Get information about a specific sheet"""
        try:
            spreadsheet = self.service.spreadsheets().get(
                spreadsheetId=self.spreadsheet_id
            ).execute()

            for sheet in spreadsheet.get('sheets', []):
                if sheet['properties']['title'] == sheet_name:
                    return sheet
            return None
        except HttpError as e:
            print(f"Error getting sheet info: {e}")
            return None

    def find_next_empty_row(self, sheet_name: str = 'Recipes') -> int:
        """Find the next empty row in the sheet"""
        try:
            # Check column G (recipe names) to find last row with data
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=f"{sheet_name}!G:G"
            ).execute()

            values = result.get('values', [])
            # Add 2 to leave one empty row between recipes
            next_row = len(values) + 2 if values else 2
            print(f"  Next empty row: {next_row}")
            return next_row
        except HttpError as e:
            print(f"Error finding empty row: {e}")
            return 2  # Start at row 2 (after header)

    def push_recipe_from_json(self, json_path: str, sheet_name: str = 'Recipes'):
        """
        Push a recipe from JSON file to Google Sheets.

        Args:
            json_path: Path to JSON file containing recipe tree
            sheet_name: Name of the sheet to append to
        """
        with open(json_path, 'r') as f:
            tree = json.load(f)

        return self.push_recipe_tree(tree, sheet_name)

    def push_recipe_tree(self, tree: Dict[str, Any], sheet_name: str = 'Recipes'):
        """
        Push a recipe tree to Google Sheets with formatting.

        Args:
            tree: Recipe tree structure
            sheet_name: Name of the sheet to append to
        """
        # Find next empty row
        start_row = self.find_next_empty_row(sheet_name)

        # Build the data rows
        rows = self._build_recipe_rows(tree)

        # Write data to sheets
        range_name = f"{sheet_name}!A{start_row}"

        try:
            # Update values
            body = {'values': rows}
            result = self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()

            print(f"Updated {result.get('updatedCells')} cells")

            # Apply formatting (merged cells, borders)
            self._apply_formatting(tree, start_row, sheet_name)

            print(f"Successfully pushed '{tree['name']}' to {sheet_name} starting at row {start_row}")
            return start_row

        except HttpError as e:
            print(f"Error pushing recipe: {e}")
            return None

    def _build_recipe_rows(self, tree: Dict[str, Any]) -> List[List[Any]]:
        """Build the row data for a recipe"""
        rows = []

        # First row: recipe name with portion
        first_row = ['', tree.get('portion', ''), '', '', '', '', tree['name']]

        # Add empty step columns (need enough for all steps)
        max_step_col = 0
        for step in tree.get('steps', []):
            col = step.get('column', 8)
            max_step_col = max(max_step_col, col)

        num_step_cols = max(7, max_step_col - 7 + 1)  # At least 7 columns
        for _ in range(num_step_cols):
            first_row.append('')

        rows.append(first_row)

        # Create ingredient rows (start at row index 1)
        # Build a mapping of ingredient IDs to row indices
        ing_row_map = {}
        for i, ing in enumerate(tree['ingredients']):
            row_idx = i + 1  # +1 because row 0 is recipe name
            row = ['', '', ing.get('amount', ''), ing.get('unit', ''),
                   ing.get('grams', ''), '', ing['name']]

            # Add empty step columns
            for _ in range(num_step_cols):
                row.append('')

            rows.append(row)
            ing_row_map[ing['id']] = row_idx

        # Fill in steps based on their inputs
        for step in tree.get('steps', []):
            col_idx = step.get('column', 8)
            step_col = col_idx - 8 + 7  # Map column 8 (H) to index 7

            if step_col >= len(rows[0]):
                continue

            # Find which rows this step applies to (based on inputs)
            input_rows = []
            for inp_id in step.get('inputs', []):
                if inp_id in ing_row_map:
                    input_rows.append(ing_row_map[inp_id])

            # Put step text in the first row it applies to
            if input_rows:
                min_row = min(input_rows)
                if min_row < len(rows):
                    rows[min_row][step_col] = step.get('operation', '')
            else:
                # No specific inputs, put in recipe row
                rows[0][step_col] = step.get('operation', '')

        return rows

    def _apply_formatting(self, tree: Dict[str, Any], start_row: int, sheet_name: str):
        """Apply merged cells and borders"""
        # Get sheet ID
        sheet_info = self.get_sheet_info(sheet_name)
        if not sheet_info:
            print(f"Warning: Could not find sheet '{sheet_name}'")
            return

        sheet_id = sheet_info['properties']['sheetId']

        requests = []

        # Build ingredient row map
        ing_row_map = {}
        for i, ing in enumerate(tree['ingredients']):
            absolute_row = start_row + i + 1  # +1 because first row is recipe name
            ing_row_map[ing['id']] = absolute_row

        # Create merge requests for steps
        for step in tree.get('steps', []):
            col_idx = step.get('column', 8)
            step_col_idx = col_idx - 1  # 0-indexed (column H = index 7)

            # Find which rows this step spans
            input_rows = []
            for inp_id in step.get('inputs', []):
                if inp_id in ing_row_map:
                    input_rows.append(ing_row_map[inp_id])

            if len(input_rows) > 1:
                # Merge cells for this step
                min_row = min(input_rows) - 1  # 0-indexed
                max_row = max(input_rows)      # Exclusive end

                merge_request = {
                    'mergeCells': {
                        'range': {
                            'sheetId': sheet_id,
                            'startRowIndex': min_row,
                            'endRowIndex': max_row,
                            'startColumnIndex': step_col_idx,
                            'endColumnIndex': step_col_idx + 1
                        },
                        'mergeType': 'MERGE_ALL'
                    }
                }
                requests.append(merge_request)

        # Add borders to all cells
        max_step_col = 7
        for step in tree.get('steps', []):
            col = step.get('column', 8)
            max_step_col = max(max_step_col, col)

        end_row = start_row + len(tree['ingredients']) + 1  # +1 for recipe name row
        end_col = max_step_col

        border_request = {
            'updateBorders': {
                'range': {
                    'sheetId': sheet_id,
                    'startRowIndex': start_row - 1,  # 0-indexed
                    'endRowIndex': end_row,
                    'startColumnIndex': 0,
                    'endColumnIndex': end_col
                },
                'top': {'style': 'SOLID', 'width': 1},
                'bottom': {'style': 'SOLID', 'width': 1},
                'left': {'style': 'SOLID', 'width': 1},
                'right': {'style': 'SOLID', 'width': 1},
                'innerHorizontal': {'style': 'SOLID', 'width': 1},
                'innerVertical': {'style': 'SOLID', 'width': 1}
            }
        }
        requests.append(border_request)

        # Execute formatting requests
        if requests:
            try:
                body = {'requests': requests}
                self.service.spreadsheets().batchUpdate(
                    spreadsheetId=self.spreadsheet_id,
                    body=body
                ).execute()
                print(f"  Applied {len(requests)} formatting operations")
            except HttpError as e:
                print(f"  Error applying formatting: {e}")

    def push_multiple_recipes(self, json_dir: str = 'json', sheet_name: str = 'Recipes'):
        """
        Push all recipes from a directory to Google Sheets.

        Args:
            json_dir: Directory containing JSON recipe files
            sheet_name: Name of the sheet to append to
        """
        import glob

        json_files = sorted(glob.glob(os.path.join(json_dir, '*.json')))
        pushed_count = 0

        for json_file in json_files:
            print(f"\nPushing {os.path.basename(json_file)}...")
            result = self.push_recipe_from_json(json_file, sheet_name)
            if result:
                pushed_count += 1

        print(f"\n{'='*60}")
        print(f"Successfully pushed {pushed_count}/{len(json_files)} recipes")


def main():
    """
    Main function - demonstrates usage.

    Before running:
    1. Set up Google Cloud project and enable Sheets API
    2. Download credentials.json
    3. Update SPREADSHEET_ID below
    """
    # IMPORTANT: Update this with your Google Sheets ID
    SPREADSHEET_ID = 'YOUR_SPREADSHEET_ID_HERE'

    if SPREADSHEET_ID == 'YOUR_SPREADSHEET_ID_HERE':
        print("Please update SPREADSHEET_ID in the script with your Google Sheets ID")
        print("You can find it in the URL:")
        print("https://docs.google.com/spreadsheets/d/{SPREADSHEET_ID}/edit")
        return

    pusher = GoogleSheetsPusher(SPREADSHEET_ID)

    # Push a single recipe
    if os.path.exists('json/000_korean_pie_crust.json'):
        print("Pushing Korean Pie Crust recipe...")
        pusher.push_recipe_from_json('json/000_korean_pie_crust.json')

    # Or push all recipes
    # pusher.push_multiple_recipes('json')


if __name__ == "__main__":
    main()
