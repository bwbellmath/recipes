#!/usr/bin/env python3
"""Verify the bidirectional conversion"""
import openpyxl

wb = openpyxl.load_workbook('test_recipe.xlsx')
ws = wb.active

print("Test Recipe XLSX Contents:")
print("=" * 60)

for row_idx in range(1, min(20, ws.max_row + 1)):
    row_data = []
    for col_idx in range(1, min(12, ws.max_column + 1)):
        cell = ws.cell(row=row_idx, column=col_idx)
        value = str(cell.value) if cell.value else ""
        if len(value) > 30:
            value = value[:27] + "..."
        row_data.append(value)
    print(f"Row {row_idx:2d}: {' | '.join(row_data)}")

print("\nMerged cells:")
for merged_range in ws.merged_cells.ranges:
    print(f"  {merged_range}")
