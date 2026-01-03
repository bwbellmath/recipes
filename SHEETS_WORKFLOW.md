# Google Sheets Workflow Guide

Complete workflow for syncing recipes with Google Sheets.

## Quick Reference

```bash
# 1. Check what's in your sheet
python3 check_sheet_status.py YOUR_SPREADSHEET_ID

# 2. Push only NEW recipes
python3 push_new_recipes.py YOUR_SPREADSHEET_ID

# 3. Update an existing recipe (careful!)
python3 update_recipe.py YOUR_SPREADSHEET_ID 013
```

## Detailed Workflows

### Initial Setup: Push All Recipes

If you're starting with an empty Google Sheet:

```bash
# Check status (should be empty)
python3 check_sheet_status.py YOUR_SPREADSHEET_ID

# Push all recipes
python3 push_new_recipes.py YOUR_SPREADSHEET_ID
# Confirm 'y' when prompted
```

### Regular Workflow: Adding New Recipes

When you create a new recipe locally:

```bash
# 1. Create recipe JSON (manually or with helper script)
# Files: json/015_new_recipe.json

# 2. Convert to XLSX
python3 -c "
import json
from recipe_converter import RecipeTreeConverter
c = RecipeTreeConverter()
t = json.load(open('json/015_new_recipe.json'))
c.tree_to_xlsx(t, 'xlsx/015_new_recipe.xlsx')
"

# 3. Check what's in sheet
python3 check_sheet_status.py YOUR_SPREADSHEET_ID

# 4. Push only new recipes
python3 push_new_recipes.py YOUR_SPREADSHEET_ID
```

The script automatically:
- ✅ Detects recipes already in the sheet (by 3-digit ID)
- ✅ Skips existing recipes
- ✅ Pushes only new ones
- ✅ Shows you what will be pushed before confirming

### Updating an Existing Recipe

When you modify a recipe locally:

```bash
# 1. Modify the JSON file
# Edit: json/013_protein_chia_pancakes.json

# 2. Regenerate XLSX
python3 -c "
import json
from recipe_converter import RecipeTreeConverter
c = RecipeTreeConverter()
t = json.load(open('json/013_protein_chia_pancakes.json'))
c.tree_to_xlsx(t, 'xlsx/013_protein_chia_pancakes.xlsx')
"

# 3. Update in Google Sheets (⚠️ careful!)
python3 update_recipe.py YOUR_SPREADSHEET_ID 013
```

**Safety features:**
- ⚠️ Requires TWO confirmations
- ⚠️ Shows exactly what rows will be replaced
- ⚠️ You must type the recipe ID to confirm

## Script Details

### 1. check_sheet_status.py

**Purpose:** See what recipes are currently in your Google Sheet

**Output:**
```
🍳 Recipes in Google Sheet:
──────────────────────────────────────────────────────────────────────
  Row    2: [000] Korean Pie Crust
  Row   10: [001] Moon Cookies (Oma)
  Row   19: [013] Protein Chia Pancakes

Total recipes in sheet: 3
Recipe IDs present: ['000', '001', '013']
```

**Use when:**
- First time connecting to check what's there
- Before pushing new recipes
- To verify updates worked

### 2. push_new_recipes.py

**Purpose:** Push only NEW recipes (skip existing ones)

**How it works:**
1. Scans Google Sheet for existing recipe IDs
2. Scans local `json/` directory for all recipes
3. Compares and finds NEW recipes
4. Shows you what will be pushed
5. Asks for confirmation
6. Pushes only new recipes

**Example output:**
```
📊 Summary:
  New recipes to push: 2
  Existing (skip): 13

⏭️  Skipping existing recipes:
    [000] 000_korean_pie_crust.json
    [001] 001_moon_cookies_oma.json
    ...

📤 New recipes to push:
    [013] Protein Chia Pancakes
    [014] Protein Chia Pancakes (Baking Powder)

Push these 2 new recipes? (y/n):
```

**Safe to run:** ✅ Yes! Won't duplicate existing recipes.

### 3. update_recipe.py

**Purpose:** Replace an existing recipe in Google Sheets

**⚠️ WARNING:** This DELETES and REPLACES rows!

**How it works:**
1. Finds the recipe in Google Sheets (by ID)
2. Shows you which rows will be deleted
3. Asks for confirmation (TWICE!)
4. Deletes old version
5. Pushes updated version

**Example usage:**
```bash
# Update recipe 013
python3 update_recipe.py YOUR_SPREADSHEET_ID 013

# You'll see:
⚠️  FINAL CONFIRMATION
This will REPLACE 8 rows in your Google Sheet!
Type the recipe ID to confirm: 013
```

**Use when:**
- You've modified a recipe locally
- You want those changes in Google Sheets
- You're SURE you want to replace it

**NOT safe to run accidentally:** ⚠️ Multiple confirmations required

## Recipe ID System

Recipes are identified by their **3-digit prefix**:
- `000` = Korean Pie Crust
- `001` = Moon Cookies (Oma)
- `002` = Moon Cookie Frosting (Oma)
- `013` = Protein Chia Pancakes
- `014` = Protein Chia Pancakes (Baking Powder)
- etc.

The scripts match these IDs between:
- Local filenames: `013_protein_chia_pancakes.json`
- Google Sheet names: Recipe name in column G

## Common Tasks

### "I created a new recipe, how do I add it?"

```bash
# 1. Create JSON file: json/015_new_recipe.json
# 2. Push new recipes
python3 push_new_recipes.py YOUR_SPREADSHEET_ID
```

### "I edited a recipe, how do I update the sheet?"

```bash
# Option 1: Delete and re-push (safest)
# - Manually delete the recipe rows in Google Sheets
# - Run: python3 push_new_recipes.py YOUR_SPREADSHEET_ID

# Option 2: Use update script (faster)
python3 update_recipe.py YOUR_SPREADSHEET_ID 013
```

### "How do I push ALL recipes to a new sheet?"

```bash
# Just run push_new_recipes on an empty sheet
python3 push_new_recipes.py YOUR_SPREADSHEET_ID
# It will push all 14+ recipes
```

### "I accidentally pushed the wrong version!"

```bash
# Fix the JSON file locally, then:
python3 update_recipe.py YOUR_SPREADSHEET_ID 013
```

### "How do I know if a recipe is already in the sheet?"

```bash
python3 check_sheet_status.py YOUR_SPREADSHEET_ID
# Shows all recipe IDs present
```

## Tips

1. **Always check status first:**
   ```bash
   python3 check_sheet_status.py YOUR_SPREADSHEET_ID
   ```

2. **Use push_new_recipes for safety:**
   - Won't duplicate recipes
   - Safe to run anytime
   - Shows what will be pushed

3. **Be careful with update_recipe:**
   - Only use when you're sure
   - Check the row numbers it shows
   - Read the confirmations carefully

4. **Keep your spreadsheet ID handy:**
   ```bash
   # Save it as an environment variable
   export RECIPE_SHEET_ID="your_long_spreadsheet_id_here"

   # Then use:
   python3 check_sheet_status.py $RECIPE_SHEET_ID
   python3 push_new_recipes.py $RECIPE_SHEET_ID
   ```

5. **Backup before big changes:**
   - Google Sheets has version history
   - File → Version history → See version history
   - Can restore if something goes wrong

## Troubleshooting

### "Recipe not found in sheet"
- Check the recipe ID matches the filename
- Run check_sheet_status.py to see what's there
- Recipe names must match (first 3 digits)

### "Skipping all recipes"
- They're already in the sheet
- Use update_recipe.py to replace instead

### "Error: Invalid credentials"
- Delete token.pickle
- Re-run script to re-authenticate

### "Permission denied"
- Make sure you own the Google Sheet
- Or have edit access
- Check the spreadsheet ID is correct

## What Gets Pushed

Each recipe in Google Sheets includes:
- ✅ Recipe name with ID
- ✅ Portion size
- ✅ All ingredients (amounts, units, names)
- ✅ Cell borders (grid structure)
- ✅ Merged cells for steps (simplified)

Note: The Google Sheets version is slightly simplified compared to the XLSX files - complex merged cell structures are converted to a simpler format.
