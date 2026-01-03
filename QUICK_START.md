# Quick Start Guide

## Setup (First Time Only)

```bash
./setup.sh
```

This will:
- Install Python dependencies
- Create necessary directories
- Convert your Recipes.xlsx to JSON

## Common Operations

### 1. Add a New Recipe

#### Option A: Create JSON directly

```bash
# Copy an existing recipe as template
cp json/000_korean_pie_crust.json json/999_my_new_recipe.json

# Edit the file
nano json/999_my_new_recipe.json

# Push to Google Sheets
python3 -c "
from google_sheets_pusher import GoogleSheetsPusher
pusher = GoogleSheetsPusher('YOUR_SPREADSHEET_ID')
pusher.push_recipe_from_json('json/999_my_new_recipe.json')
"
```

#### Option B: Add to Recipes.xlsx

```bash
# Edit Recipes.xlsx in Excel/Numbers
# Add your recipe following the table format

# Re-convert to JSON
python3 recipe_converter.py

# Push updated recipe to Google Sheets
python3 google_sheets_pusher.py
```

### 2. Update Existing Recipe

```bash
# Edit the JSON file
nano json/007_pad_thai.json

# Convert back to XLSX (optional)
python3 -c "
import json
from recipe_converter import RecipeTreeConverter
with open('json/007_pad_thai.json') as f:
    tree = json.load(f)
converter = RecipeTreeConverter()
converter.tree_to_xlsx(tree, 'updated_recipe.xlsx')
"

# Push to Google Sheets
python3 -c "
from google_sheets_pusher import GoogleSheetsPusher
pusher = GoogleSheetsPusher('YOUR_SPREADSHEET_ID')
pusher.push_recipe_from_json('json/007_pad_thai.json')
"
```

### 3. Sync from Google Sheets

```bash
# Download your Google Sheet as Excel
# Save as Recipes.xlsx

# Re-convert to JSON
python3 recipe_converter.py

# Commit changes to git
git add json/
git commit -m "Updated recipes from Google Sheets"
```

### 4. View Recipe as JSON

```bash
cat json/007_pad_thai.json | python3 -m json.tool
```

### 5. Search for Recipe

```bash
# Search by name
ls json/ | grep -i "thai"

# Search for ingredient
grep -r "Tamarind" json/

# Search for technique
grep -r "Simmer" json/
```

### 6. Create Shopping List (Manual)

```bash
# View ingredients for multiple recipes
for recipe in 007_pad_thai 008_sweet_ginger_cardamom_chai; do
  echo "=== $recipe ==="
  cat json/${recipe}.json | python3 -c "
import json, sys
data = json.load(sys.stdin)
for ing in data['ingredients']:
    print(f\"  {ing['amount']} {ing['unit']} {ing['name']}\")
"
done
```

## Google Sheets Setup

### One-Time Setup

1. Go to https://console.cloud.google.com/
2. Create new project: "Recipe Manager"
3. Enable "Google Sheets API"
4. Create OAuth 2.0 credentials
5. Download as `credentials.json`
6. Find your spreadsheet ID in the URL:
   ```
   https://docs.google.com/spreadsheets/d/[THIS_IS_YOUR_ID]/edit
   ```
7. Update `google_sheets_pusher.py`:
   ```python
   SPREADSHEET_ID = 'paste-your-id-here'
   ```

### First Run

```bash
python3 google_sheets_pusher.py
```

This will:
- Open browser for authentication
- Save credentials to `token.pickle`
- Push recipe to Google Sheets

### Subsequent Runs

Just run the script - authentication is saved:

```bash
python3 google_sheets_pusher.py
```

## File Organization

```
recipes/
├── json/                      # Individual recipes (JSON)
│   ├── 000_korean_pie_crust.json
│   ├── 001_deep_quiche.json
│   └── ...
├── Recipes.xlsx              # Master file (download from Sheets)
├── recipe_converter.py       # Main converter
├── google_sheets_pusher.py   # Push to Sheets
└── credentials.json          # Google API credentials (you add this)
```

## Workflow Examples

### Solo Workflow

```bash
# 1. Edit recipe in JSON
nano json/007_pad_thai.json

# 2. Push to Google Sheets
python3 -c "from google_sheets_pusher import GoogleSheetsPusher; \
GoogleSheetsPusher('YOUR_ID').push_recipe_from_json('json/007_pad_thai.json')"

# 3. View on phone via Google Sheets app
```

### Collaborative Workflow

```bash
# Person A: Add recipe in Google Sheets
# (edit directly in browser)

# Person B: Sync locally
# 1. Download Sheet as XLSX
# 2. Save as Recipes.xlsx
python3 recipe_converter.py
git add json/
git commit -m "Added new recipe from collaborator"
git push

# Person C: Pull updates
git pull
# Now json/ has the new recipe
```

## Tips

### Backup Strategy

```bash
# Commit JSON files regularly
git add json/
git commit -m "Recipe updates $(date +%Y-%m-%d)"
git push

# Keep Google Sheets as online backup
# Download XLSX periodically
```

### Portion Scaling

Edit the JSON:
```json
{
  "portion": 8.0,  // Change this number
  ...
}
```

Ingredients will auto-scale when viewing in Google Sheets (if formulas are set up).

### Finding Recipes

```bash
# By ingredient
grep -l "chicken" json/*.json

# By name
ls json/*thai*.json

# Count recipes
ls json/*.json | wc -l
```

### Cleanup

```bash
# Remove test files
rm test_*.xlsx example_recipe.json

# Re-sync everything
rm -rf json/
python3 recipe_converter.py
```

## Troubleshooting

### "ModuleNotFoundError: No module named 'openpyxl'"

```bash
pip3 install -r requirements.txt
```

### "FileNotFoundError: credentials.json"

You need to set up Google Sheets API credentials (see above).

### "Recipe not splitting correctly"

Check that:
- Each recipe has a portion value in column B
- Recipe name is in column G
- Empty row exists between recipes

### "Merged cells not showing in Google Sheets"

The current implementation creates basic merges. For full formatting:
- Manually adjust in Google Sheets after pushing
- Or use the original XLSX file

## Next Steps

1. Read [TABLE_FORMAT.md](TABLE_FORMAT.md) to understand the table structure
2. Read [LISP_FORMAT.md](LISP_FORMAT.md) for the planned LISP format
3. Explore the JSON files to see the tree structure
4. Customize the scripts for your workflow

## Getting Help

- Check README.md for detailed information
- Look at example JSON files for structure
- Read the Python scripts (they're commented)
