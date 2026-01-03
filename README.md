# Recipe Management System

A comprehensive recipe management system that converts between Excel/Google Sheets table format, JSON tree format, and (planned) LISP format. Inspired by the "Cooking for Engineers" table format.

## Features

- **Multiple Format Support**: Convert recipes between XLSX, JSON, and Google Sheets
- **Tree Structure**: Recipes represented as dependency trees (ingredients → steps → final dish)
- **Bidirectional Conversion**: Seamlessly convert between formats without data loss
- **Individual Recipe Files**: Each recipe stored in its own file for version control
- **Google Sheets Integration**: Push recipes directly to Google Sheets with formatting
- **Preserves Formatting**: Maintains merged cells, borders, and structure

## Directory Structure

```
recipes/
├── json/                    # Individual recipe JSON files
│   ├── 000_korean_pie_crust.json
│   ├── 001_deep_quiche.json
│   └── ...
├── xlsx/                    # Individual recipe XLSX files (optional)
├── Recipes.xlsx            # Master recipe collection
├── recipe_parser.py        # Parse recipes from XLSX
├── recipe_converter.py     # Convert between formats
├── google_sheets_pusher.py # Push to Google Sheets
└── README.md              # This file
```

## Quick Start

### 1. Install Dependencies

```bash
pip3 install openpyxl pandas google-auth google-auth-oauthlib google-auth-httplib2 google-api-python-client
```

### 2. Split Your Recipes

Convert your master `Recipes.xlsx` into individual JSON files:

```bash
python3 recipe_converter.py
```

This creates numbered JSON files in the `json/` directory:
- `000_korean_pie_crust.json`
- `001_deep_quiche.json`
- etc.

### 3. Set Up Google Sheets (Optional)

To push recipes to Google Sheets:

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable the Google Sheets API
4. Create OAuth 2.0 credentials
5. Download as `credentials.json` and place in this directory
6. Update `SPREADSHEET_ID` in `google_sheets_pusher.py`
7. Run: `python3 google_sheets_pusher.py`

### 4. Push a Recipe to Google Sheets

```python
from google_sheets_pusher import GoogleSheetsPusher

pusher = GoogleSheetsPusher('YOUR_SPREADSHEET_ID')
pusher.push_recipe_from_json('json/000_korean_pie_crust.json')
```

## Usage Examples

### Convert XLSX to JSON

```python
from recipe_converter import RecipeTreeConverter

converter = RecipeTreeConverter('Recipes.xlsx')
converter.split_recipes_to_files('json')
```

### Convert JSON back to XLSX

```python
import json
from recipe_converter import RecipeTreeConverter

with open('json/000_korean_pie_crust.json', 'r') as f:
    tree = json.load(f)

converter = RecipeTreeConverter()
converter.tree_to_xlsx(tree, 'output_recipe.xlsx')
```

### Push All Recipes to Google Sheets

```python
from google_sheets_pusher import GoogleSheetsPusher

pusher = GoogleSheetsPusher('YOUR_SPREADSHEET_ID')
pusher.push_multiple_recipes('json')
```

## File Formats

### XLSX Table Format (Cooking for Engineers Style)

See [TABLE_FORMAT.md](TABLE_FORMAT.md) for detailed documentation.

The table format uses:
- Columns A-E: Ingredient measurements (Adj Amt, Portion, Amt, Unit, Grams)
- Column G: Ingredient/Recipe name
- Columns H+: Processing steps
- Merged cells indicate which ingredients/steps flow into each processing step

### JSON Tree Format

See example in `json/` directory. Structure:

```json
{
  "name": "Recipe Name",
  "portion": 8.0,
  "root": "step_id_of_final_dish",
  "ingredients": [
    {
      "id": "ingredient_1",
      "type": "ingredient",
      "name": "Flour",
      "amount": 2.0,
      "unit": "cup"
    }
  ],
  "steps": [
    {
      "id": "step_1",
      "type": "step",
      "operation": "Mix together",
      "inputs": ["ingredient_1", "ingredient_2"],
      "column": 8
    }
  ]
}
```

### LISP Format (Planned)

See [LISP_FORMAT.md](LISP_FORMAT.md) for specification.

## Workflow

### Adding a New Recipe

1. **Option A: Create JSON**
   ```json
   {
     "name": "My New Recipe",
     "portion": 4.0,
     "ingredients": [...],
     "steps": [...]
   }
   ```
   Save as `json/999_my_new_recipe.json`

2. **Option B: Create in Excel**
   - Add to `Recipes.xlsx` using the table format
   - Run `recipe_converter.py` to extract

3. **Push to Google Sheets**
   ```bash
   python3 -c "from google_sheets_pusher import GoogleSheetsPusher; \
   pusher = GoogleSheetsPusher('YOUR_ID'); \
   pusher.push_recipe_from_json('json/999_my_new_recipe.json')"
   ```

### Syncing Changes

- **Local → Google Sheets**: Use `google_sheets_pusher.py`
- **Google Sheets → Local**: Download as XLSX, run `recipe_converter.py`
- **Version Control**: Commit JSON files to git

## Recipe Naming Convention

Files use Unix-friendly naming:
- Zero-padded index: `000_`, `001_`, etc.
- Lowercase recipe name
- Underscores instead of spaces
- No special characters

Examples:
- `000_korean_pie_crust.json`
- `007_pad_thai.json`
- `009_avocado_spinach_salad.json`

## Tips

- **Backup**: The JSON files serve as a plain-text backup of your recipes
- **Version Control**: Commit JSON files to git for history tracking
- **Phone Access**: Keep Google Sheets as your master for easy mobile access
- **Editing**: Edit JSON files for programmatic recipe manipulation
- **Sharing**: Share individual recipe files easily

## Troubleshooting

### Google Sheets Authentication
If you get authentication errors:
1. Delete `token.pickle`
2. Run the script again
3. Follow the OAuth flow in your browser

### Merged Cells Not Showing
The current implementation creates basic merged cells. For full formatting preservation:
- Use the original XLSX file
- Or manually adjust in Google Sheets

### Recipe Splitting Issues
If recipes aren't splitting correctly:
- Check that each recipe has a portion value in column B
- Ensure there's an empty row between recipes
- Verify the recipe name is in column G

## Future Enhancements

- [ ] LISP format implementation
- [ ] Advanced merged cell handling in Google Sheets
- [ ] Recipe scaling/portion adjustment
- [ ] Ingredient substitution tracking
- [ ] Nutrition information integration
- [ ] Shopping list generation from recipes

## License

Personal use project. Feel free to adapt for your own recipe management!
