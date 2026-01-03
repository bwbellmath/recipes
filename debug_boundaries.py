#!/usr/bin/env python3
"""
Debug recipe boundaries to understand the structure better
"""
import openpyxl

wb = openpyxl.load_workbook('Recipes.xlsx')
ws = wb['Recipes']

print("Analyzing Recipe Structure in Recipes.xlsx")
print("="*80)
print("\nLooking for recipe starts (rows with both Portion in col B and Name in col G):")
print("="*80)

for row in range(1, min(200, ws.max_row + 1)):
    portion = ws.cell(row=row, column=2).value  # Column B
    name = ws.cell(row=row, column=7).value     # Column G
    amt = ws.cell(row=row, column=3).value      # Column C

    # Check if this looks like a recipe title row
    if portion and name:
        print(f"\nRow {row:3d}:")
        print(f"  Portion: {portion}")
        print(f"  Name: {name}")
        print(f"  Amount: {amt}")

        # Show next few rows to see ingredients
        print(f"  Next 3 rows:")
        for i in range(1, 4):
            next_row = row + i
            if next_row <= ws.max_row:
                next_name = ws.cell(row=next_row, column=7).value
                next_amt = ws.cell(row=next_row, column=3).value
                next_unit = ws.cell(row=next_row, column=4).value
                print(f"    Row {next_row}: {next_amt} {next_unit} {next_name}")
