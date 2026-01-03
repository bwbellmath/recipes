#!/usr/bin/env python3
"""
Script to examine the structure of Recipes.xlsx
"""
import openpyxl
from openpyxl.utils import get_column_letter

def examine_xlsx(file_path):
    """Examine the structure of the Excel file"""
    wb = openpyxl.load_workbook(file_path)

    print(f"Workbook has {len(wb.sheetnames)} sheet(s): {wb.sheetnames}")
    print()

    for sheet_name in wb.sheetnames:
        ws = wb[sheet_name]
        print(f"=== Sheet: {sheet_name} ===")
        print(f"Dimensions: {ws.dimensions}")
        print(f"Max row: {ws.max_row}, Max column: {ws.max_column}")
        print()

        # Show merged cells
        if ws.merged_cells:
            print("Merged cells:")
            for merged_range in ws.merged_cells.ranges:
                print(f"  {merged_range}")
        print()

        # Show first 20 rows to understand the structure
        print("First 20 rows:")
        for row_idx in range(1, min(21, ws.max_row + 1)):
            row_data = []
            for col_idx in range(1, min(15, ws.max_column + 1)):  # Show first 15 columns
                cell = ws.cell(row=row_idx, column=col_idx)
                value = cell.value if cell.value is not None else ""

                # Check if this cell is part of a merged range
                is_merged = False
                for merged_range in ws.merged_cells.ranges:
                    if cell.coordinate in merged_range:
                        is_merged = True
                        break

                # Show cell borders
                border_info = ""
                if cell.border:
                    borders = []
                    if cell.border.left and cell.border.left.style:
                        borders.append("L")
                    if cell.border.right and cell.border.right.style:
                        borders.append("R")
                    if cell.border.top and cell.border.top.style:
                        borders.append("T")
                    if cell.border.bottom and cell.border.bottom.style:
                        borders.append("B")
                    if borders:
                        border_info = f"[{','.join(borders)}]"

                merge_marker = "*M*" if is_merged else ""
                row_data.append(f"{value}{merge_marker}{border_info}")

            print(f"Row {row_idx:2d}: {' | '.join(row_data)}")
        print()

if __name__ == "__main__":
    examine_xlsx("Recipes.xlsx")
