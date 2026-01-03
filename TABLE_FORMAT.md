# Table Format Documentation

## Overview

The table format is inspired by "Cooking for Engineers" and uses a spreadsheet layout where:
- **Rows** represent ingredients
- **Columns** represent processing steps
- **Merged cells** show the flow of ingredients through processing steps to the final dish

This format visually represents the recipe as a dependency graph, making it easy to see which ingredients go into which steps.

## Column Structure

### Ingredient Columns (A-F)

| Column | Name     | Description                                      | Example       |
|--------|----------|--------------------------------------------------|---------------|
| A      | Adj Amt  | Adjusted amount (auto-calculated from formulas)  | 400.0         |
| B      | Portion  | Number of servings this recipe makes            | 2.0           |
| C      | Amt      | Base amount of ingredient                        | 200.0         |
| D      | Unit     | Unit of measurement                              | g, cup, tbsp  |
| E      | Grams    | Weight in grams (for metric conversion)          | 200.0         |
| F      | -        | Reserved (often "Ingredients" label)            |               |

### Name Column (G)

| Column | Name     | Description                                      |
|--------|----------|--------------------------------------------------|
| G      | Name     | Ingredient or recipe name                        |

### Step Columns (H+)

| Column | Name     | Description                                      |
|--------|----------|--------------------------------------------------|
| H      | Step 1   | First processing step                            |
| I      | Step 2   | Second processing step                           |
| J      | Step 3   | Third processing step                            |
| K      | Step 4   | Fourth processing step                           |
| ...    | ...      | Additional steps as needed                       |

## How Merged Cells Work

Merged cells indicate which ingredients (rows) are used in which steps (columns).

### Example: Korean Pie Crust

```
Row | Portion | Amt   | Unit | Name           | Step 1                    | Step 2                  | Step 3
----|---------|-------|------|----------------|---------------------------|-------------------------|------------------
2   | 2.0     | -     | -    | Korean Pie     | Food Process till Sandy   | Add Water till comes    | Bake at 200C
    |         |       |      | Crust          | ┐                         | together                | for 60-65 min
3   |         | 200   | g    | Pastry Flour   | │ (merged)                | ┐                       | ┐
4   |         | 3     | g    | Salt           | │                         | │                       | │
5   |         | 30    | g    | Sugar          | │                         | │ (merged)              | │
6   |         | 130   | g    | Butter (Cold)  | ┘                         | │                       | │ (merged)
7   |         | 35    | g    | Water (Cold)   |                           | ┘                       | ┘
```

In this example:
- **Step 1** (H2:H6): "Food Process till Sandy" uses ingredients from rows 2-6 (Pastry Flour, Salt, Sugar, Butter)
- **Step 2** (I2:I7): "Add Water till comes together" uses the result from Step 1 plus Water (row 7)
- **Step 3** (J2:J7): "Bake at 200C for 60-65 minutes" uses the result from Step 2

## Reading the Flow

1. **Start with ingredients**: Each row with an amount is an ingredient
2. **Follow horizontally**: Look at which steps (columns) use that ingredient
3. **Merged cells show grouping**: A merged cell spanning rows 3-6 means those ingredients are combined in that step
4. **Steps build on each other**: Later columns (steps) often use outputs from earlier steps

## Visual Interpretation

The table format creates a visual flow diagram:

```
Ingredient A ────┐
Ingredient B ────┤──> Step 1 ──┐
Ingredient C ────┘             │
                               ├──> Step 2 ──> Final Dish
Ingredient D ──────────────────┘
```

In table form:
```
        | A  | B  | C  | Step 1      | Step 2      | Final
--------|----|----|----|--------------┐-------------|-------
Amt     | 1c | 2c | 3c | Combine     │  Mix        |
Unit    |  │ |  │ |  │ │   ▼         │   ▼         |
Name A  | A  |    |    │  (merged)   │  (merged)   |
Name B  | B  |    |    │     ▼       │     ▼       |
Name C  | C  |    |    ┘             │             |
Name D  |    | D  |    |             ┘             |
```

## Format Rules

### Recipe Title Row

The first row of a recipe contains:
- **Column B**: Portion size (number of servings)
- **Column G**: Recipe name
- **Columns H+**: May contain final step or category information

### Ingredient Rows

Subsequent rows contain:
- **Columns A-E**: Measurement information
- **Column G**: Ingredient name
- **Columns H+**: Empty (the merged cells from above span down)

### Empty Rows

- Empty rows separate different recipes
- At least one empty row should appear between recipes

## Cell Borders

All cells in the recipe table should have borders:
- **Top, Bottom, Left, Right**: Thin borders
- Helps visually separate the recipe from surrounding content

## Cell Merging Strategy

### Vertical Merging (Most Common)

Merge cells vertically to show which ingredients go into a step:

```
H2:H5  = "Mix together"    (uses ingredients from rows 2-5)
I3:I6  = "Add to mixture"  (uses ingredients from rows 3-6)
```

### Rules for Merging

1. **Start Row**: First row that provides input to this step
2. **End Row**: Last row that provides input to this step
3. **Text Placement**: The step description goes in the top cell of the merge
4. **Visual Flow**: Merged cells should show the "flow" of ingredients through processing

## Examples

### Simple Recipe: Two Ingredients, One Step

```
| Portion | Amt | Unit | Name      | Step 1  |
|---------|-----|------|-----------|---------|
| 4       | -   | -    | Smoothie  | Blend   |
|         | 1   | cup  | Milk      | ┐       |
|         | 1   | cup  | Berries   | ┘       |
```

Merged cell: H2:H3 contains "Blend"

### Complex Recipe: Multiple Steps

```
| Portion | Amt | Unit | Name       | Step 1   | Step 2      | Step 3    |
|---------|-----|------|------------|----------|-------------|-----------|
| 8       | -   | -    | Cake       | Mix      | Combine     | Bake      |
|         | 2   | cup  | Flour      | ┐        | ┐           | ┐         |
|         | 1   | cup  | Sugar      | │        | │           | │         |
|         | 1   | tsp  | Baking Pdr | ┘        | │           | │         |
|         | 2   |      | Eggs       |          | │ (merged)  | │         |
|         | 1   | cup  | Milk       |          | │           | │         |
|         | 0.5 | cup  | Oil        |          | ┘           | ┘         |
```

- H2:H4: "Mix" dry ingredients
- I2:I7: "Combine" everything
- J2:J7: "Bake" the combined mixture

## Formulas

### Adjusted Amount (Column A)

The adjusted amount formula scales ingredients based on portion size:

```excel
=IFERROR(
  IF(OR(
    MAX(FILTER(ROW(B$1:B7), B$1:B7<>"")) = ROW(),
    D7 = ""
  ),
  "",
  C7 * (
    INDEX(B$1:B7, MAX(FILTER(ROW(B$1:B7), B$1:B7<>""))) /
    INDEX(C$1:C7, MAX(FILTER(ROW(B$1:B7), B$1:B7<>"")))
  )
), "")
```

This formula:
1. Finds the current recipe's portion size (in column B)
2. Calculates the ratio of current portion to base portion
3. Multiplies the ingredient amount by this ratio

### Grams Conversion (Column E)

```excel
=IF(D7="g", C7, IFERROR(VLOOKUP(D7, Conversions!B:C, 2, FALSE) * C7, "No Match"))
```

This formula:
1. If unit is already grams, use the amount directly
2. Otherwise, look up the conversion factor from the Conversions sheet
3. Multiply the amount by the conversion factor

## Best Practices

1. **Consistent Units**: Use standard abbreviations (g, cup, tbsp, tsp)
2. **Meaningful Steps**: Use clear, action-oriented step descriptions
3. **Logical Flow**: Steps should flow left to right in order of execution
4. **Empty Rows**: Always add empty rows between recipes
5. **Merged Cell Accuracy**: Ensure merged cells accurately reflect ingredient usage

## Conversion to Other Formats

### To JSON Tree

Each merged cell becomes a step node:
- The rows it spans become its inputs (ingredient or step IDs)
- The text becomes the operation description
- The column becomes the step order

### To LISP (Planned)

The nested structure of merged cells maps naturally to LISP S-expressions:

```lisp
(recipe "Korean Pie Crust"
  :portions 2
  (step "Bake at 200C for 60-65 minutes"
    (step "Add Water till comes together"
      (step "Food Process till Sandy"
        (ingredient "Pastry Flour" :amount 200 :unit "g")
        (ingredient "Salt" :amount 3 :unit "g")
        (ingredient "Sugar" :amount 30 :unit "g")
        (ingredient "Butter (Cold)" :amount 130 :unit "g"))
      (ingredient "Water (Cold)" :amount 35 :unit "g"))))
```

## Metadata Columns

Additional columns may contain metadata:
- Recipe category (e.g., "Pastry", "Main Course")
- Date created/modified
- Source URLs
- Notes

These are typically placed after the step columns and are not included in the processing flow.
