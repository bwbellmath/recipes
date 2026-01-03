#!/usr/bin/env python3
"""
Verify individual recipe conversion quality
"""
import openpyxl

def compare_recipe_detailed(source_path, gen_path, recipe_name, start_row, end_row):
    """Detailed comparison of a recipe"""
    print(f"\n{'='*70}")
    print(f"Verifying: {recipe_name}")
    print(f"Source rows: {start_row}-{end_row}")
    print('='*70)

    source_wb = openpyxl.load_workbook(source_path)
    source_ws = source_wb['Recipes']

    gen_wb = openpyxl.load_workbook(gen_path)
    gen_ws = gen_wb.active

    # Compare all rows
    source_rows = end_row - start_row + 1
    gen_rows = gen_ws.max_row

    print(f"\nRow count: Source={source_rows}, Generated={gen_rows}")

    # Compare each row
    matches = 0
    mismatches = 0

    for i in range(min(source_rows, gen_rows)):
        source_row = start_row + i
        gen_row = 2 + i  # Generated file starts at row 2 (row 1 is header)

        # Compare key columns
        src_name = source_ws.cell(row=source_row, column=7).value
        src_amt = source_ws.cell(row=source_row, column=3).value
        src_unit = source_ws.cell(row=source_row, column=4).value

        gen_name = gen_ws.cell(row=gen_row, column=7).value
        gen_amt = gen_ws.cell(row=gen_row, column=3).value
        gen_unit = gen_ws.cell(row=gen_row, column=4).value

        # Normalize values for comparison
        src_amt = float(src_amt) if src_amt is not None else None
        gen_amt = float(gen_amt) if gen_amt is not None else None

        if src_name == gen_name and src_amt == gen_amt and src_unit == gen_unit:
            matches += 1
            if i < 3:  # Show first 3
                print(f"  ✓ Row {i}: {gen_amt} {gen_unit} {gen_name}")
        else:
            mismatches += 1
            print(f"  ✗ Row {i}:")
            print(f"      Source: {src_amt} {src_unit} {src_name}")
            print(f"      Generated: {gen_amt} {gen_unit} {gen_name}")

    print(f"\nResults: {matches} matches, {mismatches} mismatches")

    # Check merged cells
    src_merges = len(list(source_ws.merged_cells.ranges))
    gen_merges = len(list(gen_ws.merged_cells.ranges))
    print(f"Merged cells: Source={src_merges} total, Generated={gen_merges}")

    if matches > mismatches:
        print("\n✓ CONVERSION QUALITY: GOOD")
    else:
        print("\n⚠  CONVERSION QUALITY: NEEDS IMPROVEMENT")


# Test a few recipes
print("Recipe Conversion Verification")
print("="*70)

tests = [
    ("Korean Pie Crust", 2, 8, "xlsx/000_korean_pie_crust.xlsx"),
    ("Moon Cookies (Oma)", 9, 16, "xlsx/001_moon_cookies_oma.xlsx"),
    ("Pad Thai", 125, 139, "xlsx/010_pad_thai.xlsx"),
    ("Sweet Red Beans", 98, 102, "xlsx/006_sweet_red_beans.xlsx"),
]

for name, start, end, gen_path in tests:
    compare_recipe_detailed("Recipes.xlsx", gen_path, name, start, end)

print(f"\n{'='*70}")
print("Verification complete!")
