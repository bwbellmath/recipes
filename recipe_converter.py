#!/usr/bin/env python3
"""
Recipe converter between XLSX and JSON tree formats.

The JSON tree format represents:
- Ingredients as leaves
- Processing steps as nodes with dependencies
- Final dish as the root
"""
import openpyxl
from openpyxl.utils import get_column_letter
from openpyxl.styles import Border, Side
from typing import Dict, List, Tuple, Any, Optional
import json
import re
import os


class RecipeTreeConverter:
    """Convert between XLSX table format and JSON tree format"""

    # Column mapping
    COL_INDEX = 1     # A (recipe index/ID)
    COL_ADJ_AMT = 2   # B
    COL_PORTION = 3   # C
    COL_AMT = 4       # D
    COL_UNIT = 5      # E
    COL_NAME = 6      # F
    COL_STEP_START = 7  # G

    def __init__(self, xlsx_path: str = None):
        self.xlsx_path = xlsx_path
        if xlsx_path and os.path.exists(xlsx_path):
            self.wb = openpyxl.load_workbook(xlsx_path)
            self.ws = self.wb['Recipes'] if 'Recipes' in self.wb.sheetnames else self.wb.active

    def get_merged_range(self, cell) -> Tuple[int, int, int, int]:
        """Get the range of a merged cell (min_row, max_row, min_col, max_col)"""
        for merged_range in self.ws.merged_cells.ranges:
            if cell.coordinate in merged_range:
                return (
                    merged_range.min_row,
                    merged_range.max_row,
                    merged_range.min_col,
                    merged_range.max_col
                )
        return (cell.row, cell.row, cell.column, cell.column)

    def find_recipe_boundaries(self) -> List[Tuple[int, int]]:
        """Find start and end rows of each recipe"""
        boundaries = []
        start_row = None
        prev_empty = True

        for row_idx in range(2, self.ws.max_row + 1):
            name_cell = self.ws.cell(row=row_idx, column=self.COL_NAME)
            portion_cell = self.ws.cell(row=row_idx, column=self.COL_PORTION)

            # Check if this row is empty
            is_empty = all(
                self.ws.cell(row=row_idx, column=col).value is None
                for col in range(1, 15)
            )

            # New recipe starts when we have name + portion after an empty row
            if name_cell.value and portion_cell.value and prev_empty:
                if start_row is not None:
                    boundaries.append((start_row, row_idx - 1))
                start_row = row_idx

            # Recipe ends at empty row
            if is_empty and start_row is not None and not prev_empty:
                boundaries.append((start_row, row_idx - 1))
                start_row = None

            prev_empty = is_empty

        # Add the last recipe
        if start_row is not None:
            boundaries.append((start_row, self.ws.max_row))

        return boundaries

    def xlsx_to_tree(self, start_row: int, end_row: int) -> Dict[str, Any]:
        """
        Convert a recipe from XLSX format to tree JSON format.

        The tree structure:
        - Each node has: type, name, inputs (list of node IDs or ingredient refs)
        - Ingredients are leaf nodes
        - Steps are internal nodes
        - Final dish is the root
        """
        # Get recipe metadata
        name_cell = self.ws.cell(row=start_row, column=self.COL_NAME)
        recipe_name = str(name_cell.value).strip() if name_cell.value else f"Recipe_{start_row}"
        portion = self.ws.cell(row=start_row, column=self.COL_PORTION).value

        # Parse ingredients
        ingredients = []
        ingredient_map = {}  # row -> ingredient_id mapping

        for row in range(start_row, end_row + 1):
            name = self.ws.cell(row=row, column=self.COL_NAME).value
            amt = self.ws.cell(row=row, column=self.COL_AMT).value

            if name and name != recipe_name and amt is not None:
                ing_id = f"ingredient_{row}"
                ingredient = {
                    'id': ing_id,
                    'type': 'ingredient',
                    'name': str(name).strip(),
                    'amount': amt,
                    'unit': self.ws.cell(row=row, column=self.COL_UNIT).value or '',
                }

                ingredients.append(ingredient)
                ingredient_map[row] = ing_id

        # Parse processing steps
        nodes = []
        node_id_counter = 0

        # Scan step columns
        for col in range(self.COL_STEP_START, min(self.COL_STEP_START + 10, self.ws.max_column + 1)):
            col_steps = {}  # (text, tuple(rows)) -> node

            for row in range(start_row, end_row + 1):
                cell = self.ws.cell(row=row, column=col)
                if not cell.value:
                    continue

                text = str(cell.value).strip()

                # Skip metadata columns (dates, URLs, categories)
                if any(x in text.lower() for x in ['http://', 'https://', '://']):
                    continue
                if re.match(r'^\d{4}-\d{2}-\d{2}', text):
                    continue

                # Get merged range to find inputs
                min_row, max_row, min_col, max_col = self.get_merged_range(cell)
                input_rows = tuple(range(min_row, max_row + 1))

                # Create unique key for this step
                key = (text, input_rows)
                if key not in col_steps:
                    # Find inputs for this step
                    inputs = []
                    for input_row in input_rows:
                        if input_row in ingredient_map:
                            inputs.append(ingredient_map[input_row])

                    # Create node
                    node_id = f"step_{node_id_counter}"
                    node_id_counter += 1

                    col_steps[key] = {
                        'id': node_id,
                        'type': 'step',
                        'operation': text,
                        'inputs': inputs,
                        'column': col
                    }

            nodes.extend(col_steps.values())

        # Find the root (final step) - usually the rightmost step
        root_id = None
        if nodes:
            # The last step in the rightmost column is typically the root
            rightmost_col = max(node['column'] for node in nodes)
            rightmost_steps = [n for n in nodes if n['column'] == rightmost_col]
            if rightmost_steps:
                root_id = rightmost_steps[-1]['id']

        # Build the tree
        tree = {
            'name': recipe_name,
            'portion': portion,
            'root': root_id,
            'ingredients': ingredients,
            'steps': nodes
        }

        return tree

    def tree_to_xlsx(self, tree: Dict[str, Any], output_path: str, recipe_index: str = None):
        """
        Convert a tree JSON format back to XLSX table format.
        Creates a new workbook with proper merged cells and borders.

        Args:
            tree: Recipe tree structure
            output_path: Path to save XLSX file
            recipe_index: Recipe index (e.g., "016"). If not provided, extracted from output_path
        """
        # Extract recipe index from filename if not provided
        if recipe_index is None:
            basename = os.path.basename(output_path)
            # Extract leading digits (e.g., "016" from "016_tikka_fried_chicken_tenders.xlsx")
            match = re.match(r'^(\d+)', basename)
            if match:
                recipe_index = match.group(1)

        # Create new workbook
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Recipes"

        # Write header row
        headers = ['Index', 'Adj Amt', 'Portion', 'Amt', 'Unit', 'Name',
                   'Step 1', 'Step 2', 'Step 3', 'Step 4', 'Step 5', 'Step 6', 'Step 7']
        for col_idx, header in enumerate(headers, 1):
            ws.cell(row=1, column=col_idx, value=header)

        # Start writing recipe at row 2
        current_row = 2

        # Write recipe index and metadata in first row (row 2)
        if recipe_index:
            ws.cell(row=current_row, column=self.COL_INDEX, value=recipe_index)
        ws.cell(row=current_row, column=self.COL_PORTION, value=tree.get('portion'))
        ws.cell(row=current_row, column=self.COL_NAME, value=tree['name'])

        # Create row mapping for ingredients
        row_map = {tree['name']: current_row}  # recipe name maps to first row

        # Write ingredients starting from row 3 (current_row + 1)
        for idx, ing in enumerate(tree['ingredients']):
            ing_row = current_row + 1 + idx  # Start ingredients from next row

            ws.cell(row=ing_row, column=self.COL_AMT, value=ing.get('amount'))
            ws.cell(row=ing_row, column=self.COL_UNIT, value=ing.get('unit', ''))
            ws.cell(row=ing_row, column=self.COL_NAME, value=ing['name'])

            row_map[ing['id']] = ing_row

        # Calculate max row used by ingredients
        max_ing_row = current_row + len(tree['ingredients'])

        # Organize steps by column
        # Adjust column numbers from old format (steps started at col 8) to new format (col 6)
        OLD_COL_STEP_START = 8  # Old format before removing columns E and F
        col_offset = OLD_COL_STEP_START - self.COL_STEP_START  # Should be 2

        steps_by_col = {}
        for step in tree['steps']:
            col = step.get('column', self.COL_STEP_START)
            # Adjust column number if it's from old format
            if col >= OLD_COL_STEP_START:
                col = col - col_offset
            if col not in steps_by_col:
                steps_by_col[col] = []
            steps_by_col[col].append(step)

        # Write steps
        for col_idx in sorted(steps_by_col.keys()):
            for step in steps_by_col[col_idx]:
                # Find which rows this step spans (based on inputs)
                step_rows = []
                for inp in step['inputs']:
                    if inp in row_map:
                        step_rows.append(row_map[inp])

                if not step_rows:
                    step_rows = [current_row]

                min_step_row = min(step_rows)
                max_step_row = max(step_rows)

                # Write step text
                ws.cell(row=min_step_row, column=col_idx, value=step['operation'])

                # Merge cells if spanning multiple rows
                if max_step_row > min_step_row:
                    ws.merge_cells(
                        start_row=min_step_row,
                        end_row=max_step_row,
                        start_column=col_idx,
                        end_column=col_idx
                    )

                # Add to row map
                row_map[step['id']] = min_step_row

        # Add borders to ALL cells (including empty ones) to create grid
        thin_border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )

        # Apply borders to all cells in the recipe area (including empty cells)
        for row in range(1, max_ing_row + 1):
            for col in range(1, self.COL_STEP_START + 7):
                cell = ws.cell(row=row, column=col)
                cell.border = thin_border

        # Save workbook
        wb.save(output_path)

    def split_recipes_to_files(self, output_dir: str = 'json'):
        """Split all recipes into individual JSON files"""
        os.makedirs(output_dir, exist_ok=True)

        boundaries = self.find_recipe_boundaries()
        recipes = []

        for idx, (start_row, end_row) in enumerate(boundaries):
            tree = self.xlsx_to_tree(start_row, end_row)

            # Skip empty recipes
            if not tree['ingredients']:
                continue

            recipes.append(tree)

            # Create filename
            safe_name = re.sub(r'[^a-z0-9]+', '_', tree['name'].lower())
            safe_name = safe_name.strip('_')
            filename = f"{idx:03d}_{safe_name}.json"
            filepath = os.path.join(output_dir, filename)

            # Save JSON
            with open(filepath, 'w') as f:
                json.dump(tree, f, indent=2)

            print(f"Saved: {filename}")

        return len(recipes)


def main():
    converter = RecipeTreeConverter('Recipes.xlsx')

    # Split recipes to individual files
    print("Splitting recipes to individual JSON files...")
    count = converter.split_recipes_to_files('json')
    print(f"\nSplit {count} recipes into json/ directory")

    # Test: Load first recipe and convert back to XLSX
    json_files = sorted([f for f in os.listdir('json') if f.endswith('.json')])
    if json_files:
        print(f"\nTesting bidirectional conversion with {json_files[0]}...")

        with open(os.path.join('json', json_files[0]), 'r') as f:
            tree = json.load(f)

        converter.tree_to_xlsx(tree, 'test_recipe.xlsx')
        print("Created test_recipe.xlsx")


if __name__ == "__main__":
    main()
