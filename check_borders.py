#!/usr/bin/env python3
"""Check if borders are applied to cells"""
import openpyxl

wb = openpyxl.load_workbook('xlsx/000_korean_pie_crust.xlsx')
ws = wb.active

print("Checking borders in 000_korean_pie_crust.xlsx")
print("="*60)

# Check first 5 rows and 10 columns
border_count = 0
no_border_count = 0

for row in range(1, 8):
    for col in range(1, 15):
        cell = ws.cell(row=row, column=col)
        has_border = (
            cell.border and
            cell.border.left and
            cell.border.left.style is not None
        )

        if has_border:
            border_count += 1
        else:
            no_border_count += 1

        # Show details for first row
        if row == 2:
            value = str(cell.value)[:20] if cell.value else "(empty)"
            border_status = "✓" if has_border else "✗"
            col_letter = openpyxl.utils.get_column_letter(col)
            print(f"  {col_letter}{row}: {border_status} {value}")

print(f"\nResults:")
print(f"  Cells with borders: {border_count}")
print(f"  Cells without borders: {no_border_count}")

if no_border_count == 0:
    print("\n✓ ALL CELLS HAVE BORDERS!")
else:
    print(f"\n⚠ {no_border_count} cells missing borders")
