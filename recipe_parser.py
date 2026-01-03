#!/usr/bin/env python3
"""
Recipe parser for cooking-for-engineers table format.

The format uses merged cells to show the flow of ingredients through processing steps.
Each recipe is a tree where:
- Ingredients are leaves (bottom nodes)
- Processing steps are internal nodes
- The final dish is the root
"""
import openpyxl
from openpyxl.utils import get_column_letter
from typing import Dict, List, Tuple, Any
import json
import re


class RecipeParser:
    """Parser for cooking-for-engineers recipe format"""

    def __init__(self, xlsx_path: str):
        self.wb = openpyxl.load_workbook(xlsx_path)
        self.ws = self.wb['Recipes']

    def find_recipe_boundaries(self) -> List[Tuple[int, int]]:
        """
        Find the start and end rows of each recipe.
        A recipe starts when column G (Name) has a value and there's a portion in column B.
        """
        boundaries = []
        start_row = None

        for row_idx in range(2, self.ws.max_row + 1):
            name_cell = self.ws.cell(row=row_idx, column=7)  # Column G
            portion_cell = self.ws.cell(row=row_idx, column=2)  # Column B

            # Check if this is a recipe title (has name and portion)
            if name_cell.value and portion_cell.value:
                if start_row is not None:
                    # End the previous recipe
                    boundaries.append((start_row, row_idx - 1))
                start_row = row_idx

            # Check for empty rows that might signal end of recipe
            all_empty = all(
                self.ws.cell(row=row_idx, column=col).value is None
                for col in range(1, 15)
            )
            if all_empty and start_row is not None:
                boundaries.append((start_row, row_idx - 1))
                start_row = None

        # Don't forget the last recipe
        if start_row is not None:
            boundaries.append((start_row, self.ws.max_row))

        return boundaries

    def get_merged_range(self, cell) -> Tuple[int, int, int, int]:
        """
        Get the range of a merged cell.
        Returns (min_row, max_row, min_col, max_col)
        """
        for merged_range in self.ws.merged_cells.ranges:
            if cell.coordinate in merged_range:
                return (
                    merged_range.min_row,
                    merged_range.max_row,
                    merged_range.min_col,
                    merged_range.max_col
                )
        # Not merged, return single cell
        return (cell.row, cell.row, cell.column, cell.column)

    def parse_recipe(self, start_row: int, end_row: int) -> Dict[str, Any]:
        """
        Parse a single recipe from the given row range.
        """
        # Get recipe name from column G (column 7)
        name_cell = self.ws.cell(row=start_row, column=7)
        recipe_name = str(name_cell.value).strip() if name_cell.value else f"Recipe_{start_row}"

        # Get portion info
        portion_cell = self.ws.cell(row=start_row, column=2)
        portion = portion_cell.value if portion_cell.value else None

        # Parse ingredients (columns A-F)
        ingredients = []
        for row in range(start_row, end_row + 1):
            name = self.ws.cell(row=row, column=7).value  # Column G
            if name and name != recipe_name:  # This is an ingredient
                ingredient = {
                    'row': row,
                    'adj_amt': self.ws.cell(row=row, column=1).value,  # A
                    'portion': self.ws.cell(row=row, column=2).value,  # B
                    'amt': self.ws.cell(row=row, column=3).value,      # C
                    'unit': self.ws.cell(row=row, column=4).value,     # D
                    'grams': self.ws.cell(row=row, column=5).value,    # E
                    'name': name                                        # G
                }
                # Clean up None values
                ingredient = {k: v for k, v in ingredient.items() if v is not None}
                if 'name' in ingredient:  # Only add if it has a name
                    ingredients.append(ingredient)

        # Parse steps (columns H onwards)
        # Column H = 8 (Step 1), I = 9 (Step 2), etc.
        steps = []
        step_column = 8  # Start at column H

        while step_column <= self.ws.max_column:
            step_cells = []
            for row in range(start_row, end_row + 1):
                cell = self.ws.cell(row=row, column=step_column)
                if cell.value:
                    min_row, max_row, min_col, max_col = self.get_merged_range(cell)
                    step_cells.append({
                        'text': str(cell.value).strip(),
                        'input_rows': list(range(min_row, max_row + 1)),
                        'row': row
                    })

            if step_cells:
                # Remove duplicates (merged cells appear multiple times)
                unique_steps = []
                seen = set()
                for step in step_cells:
                    key = (step['text'], tuple(step['input_rows']))
                    if key not in seen:
                        seen.add(key)
                        unique_steps.append(step)

                if unique_steps:
                    steps.append({
                        'column': step_column,
                        'operations': unique_steps
                    })

            step_column += 1

            # Stop if we've gone beyond reasonable step columns
            if step_column > 20:
                break

        recipe = {
            'name': recipe_name,
            'portion': portion,
            'start_row': start_row,
            'end_row': end_row,
            'ingredients': ingredients,
            'steps': steps
        }

        return recipe

    def parse_all_recipes(self) -> List[Dict[str, Any]]:
        """Parse all recipes from the workbook"""
        boundaries = self.find_recipe_boundaries()
        recipes = []

        for start_row, end_row in boundaries:
            recipe = self.parse_recipe(start_row, end_row)
            if recipe['ingredients']:  # Only add if it has ingredients
                recipes.append(recipe)

        return recipes


def main():
    parser = RecipeParser('Recipes.xlsx')
    recipes = parser.parse_all_recipes()

    print(f"Found {len(recipes)} recipes:\n")
    for i, recipe in enumerate(recipes, 1):
        print(f"{i}. {recipe['name']}")
        print(f"   Portion: {recipe.get('portion', 'N/A')}")
        print(f"   Ingredients: {len(recipe['ingredients'])}")
        print(f"   Steps: {len(recipe['steps'])}")
        print()

    # Save first recipe as example JSON
    if recipes:
        with open('example_recipe.json', 'w') as f:
            json.dump(recipes[0], f, indent=2)
        print(f"\nFirst recipe saved to example_recipe.json")


if __name__ == "__main__":
    main()
