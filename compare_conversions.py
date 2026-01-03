#!/usr/bin/env python3
"""
Compare source XLSX with JSON-generated XLSX to verify conversion quality
"""
import openpyxl
from openpyxl.utils import get_column_letter

def compare_recipe(original_wb, generated_path, recipe_name, start_row, end_row):
    """Compare a specific recipe between original and generated XLSX"""
    print(f"\n{'='*70}")
    print(f"Comparing: {recipe_name}")
    print(f"Original rows: {start_row}-{end_row}")
    print(f"Generated file: {generated_path}")
    print('='*70)

    # Load generated file
    try:
        gen_wb = openpyxl.load_workbook(generated_path)
        gen_ws = gen_wb.active
    except FileNotFoundError:
        print(f"  ⚠️  Generated file not found!")
        return

    orig_ws = original_wb['Recipes']

    # Compare dimensions
    orig_rows = end_row - start_row + 1
    gen_rows = gen_ws.max_row
    print(f"\nDimensions:")
    print(f"  Original: {orig_rows} rows")
    print(f"  Generated: {gen_rows} rows")
    if gen_rows != orig_rows:
        print(f"  ⚠️  Row count mismatch!")

    # Compare recipe name and portion
    orig_name = orig_ws.cell(row=start_row, column=7).value
    gen_name = gen_ws.cell(row=2, column=7).value
    print(f"\nRecipe Name:")
    print(f"  Original: {orig_name}")
    print(f"  Generated: {gen_name}")
    if orig_name == gen_name:
        print(f"  ✓ Match!")
    else:
        print(f"  ⚠️  Mismatch!")

    orig_portion = orig_ws.cell(row=start_row, column=2).value
    gen_portion = gen_ws.cell(row=2, column=2).value
    print(f"\nPortion:")
    print(f"  Original: {orig_portion}")
    print(f"  Generated: {gen_portion}")
    if orig_portion == gen_portion:
        print(f"  ✓ Match!")
    else:
        print(f"  ⚠️  Mismatch!")

    # Compare ingredients (simplified - just count and first few)
    print(f"\nIngredients (first 5):")
    for i in range(min(5, orig_rows)):
        orig_row = start_row + i
        gen_row = 2 + i

        orig_ing = orig_ws.cell(row=orig_row, column=7).value
        orig_amt = orig_ws.cell(row=orig_row, column=3).value
        orig_unit = orig_ws.cell(row=orig_row, column=4).value

        gen_ing = gen_ws.cell(row=gen_row, column=7).value
        gen_amt = gen_ws.cell(row=gen_row, column=3).value
        gen_unit = gen_ws.cell(row=gen_row, column=4).value

        print(f"\n  Row {i}:")
        print(f"    Original: {orig_amt} {orig_unit} {orig_ing}")
        print(f"    Generated: {gen_amt} {gen_unit} {gen_ing}")

        if orig_ing == gen_ing and orig_amt == gen_amt and orig_unit == gen_unit:
            print(f"    ✓ Match!")
        else:
            print(f"    ⚠️  Mismatch!")

    # Compare merged cells
    print(f"\nMerged Cells:")
    print(f"  Original: {len(list(orig_ws.merged_cells.ranges))} total merges")
    print(f"  Generated: {len(list(gen_ws.merged_cells.ranges))} total merges")

    # Show a few merged cells from generated
    if gen_ws.merged_cells.ranges:
        print(f"\n  Sample merges from generated:")
        for i, merged in enumerate(list(gen_ws.merged_cells.ranges)[:5]):
            print(f"    {merged}")

    # Compare step text (column H onwards)
    print(f"\nSteps (first 3 step columns):")
    for col in [8, 9, 10]:  # H, I, J
        col_letter = get_column_letter(col)
        orig_step = orig_ws.cell(row=start_row, column=col).value
        gen_step = gen_ws.cell(row=2, column=col).value

        print(f"\n  Column {col_letter}:")
        print(f"    Original: {orig_step}")
        print(f"    Generated: {gen_step}")

        if orig_step == gen_step:
            print(f"    ✓ Match!")
        elif orig_step is None and gen_step is None:
            print(f"    ✓ Both empty")
        else:
            print(f"    ⚠️  Mismatch!")


def main():
    """Main comparison"""
    print("Recipe Conversion Comparison Tool")
    print("="*70)

    # Load original workbook
    original_wb = openpyxl.load_workbook('Recipes.xlsx')

    # Define recipe boundaries (from our earlier parsing)
    recipes = [
        ("Korean Pie Crust", 2, 8, "xlsx/000_korean_pie_crust.xlsx"),
        ("Deep Quiche", 26, 48, "xlsx/001_deep_quiche.xlsx"),
        ("Moo-Ping-Marinade", 79, 87, "xlsx/002_moo_ping_marinade_beef_chicken_shrimp_etc.xlsx"),
        ("Sweet Red Beans", 88, 96, "xlsx/003_sweet_red_beans.xlsx"),
        ("Pad Thai", 117, 139, "xlsx/007_pad_thai.xlsx"),
    ]

    for name, start, end, gen_path in recipes:
        compare_recipe(original_wb, gen_path, name, start, end)

    print(f"\n{'='*70}")
    print("Comparison complete!")
    print("="*70)


if __name__ == "__main__":
    main()
