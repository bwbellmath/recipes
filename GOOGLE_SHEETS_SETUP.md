# Google Sheets API Setup Guide

## Overview

This guide walks you through setting up Google Sheets API access to push recipes from your local files to Google Sheets.

## Step-by-Step Instructions

### 1. Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click the project dropdown at the top
3. Click "New Project"
4. Name it "Recipe Manager" (or whatever you prefer)
5. Click "Create"

### 2. Enable Google Sheets API

1. In the search bar at top, type "Google Sheets API"
2. Click on "Google Sheets API"
3. Click the blue "ENABLE" button
4. Wait for it to enable (takes a few seconds)

### 3. Configure OAuth Consent Screen

1. Go to "APIs & Services" → "OAuth consent screen" (left sidebar)
2. Choose "External" user type
3. Click "CREATE"

**Fill in the form:**
- App name: `Recipe Manager`
- User support email: (your email)
- Developer contact information: (your email)
- Click "SAVE AND CONTINUE"

**Scopes page:**
- Click "SAVE AND CONTINUE" (no need to add scopes)

**Test users page:**
- Click "SAVE AND CONTINUE" (no need to add test users for personal use)

**Summary page:**
- Click "BACK TO DASHBOARD"

### 4. Create OAuth 2.0 Credentials

1. Go to "APIs & Services" → "Credentials" (left sidebar)
2. Click "+ CREATE CREDENTIALS" at the top
3. Select "OAuth client ID"

**Configure:**
- Application type: **Desktop app**
- Name: `Recipe Manager Desktop` (or any name)
- Click "CREATE"

**Important:** A popup appears with your credentials
- Click "DOWNLOAD JSON" button
- Save the file

### 5. Install the Credentials File

Rename and move the downloaded file:

```bash
# The file will be named something like:
# client_secret_123456789-abc123.apps.googleusercontent.com.json

# Rename it to credentials.json and move to recipes directory
mv ~/Downloads/client_secret_*.json ~/docs/recipes/credentials.json
```

Or manually:
1. Locate the downloaded JSON file in your Downloads folder
2. Rename it to `credentials.json`
3. Move it to your `recipes/` directory

### 6. Verify the File

Check that it looks similar to `credentials.json.template`:

```bash
cat credentials.json
```

Should have structure:
```json
{
  "installed": {
    "client_id": "...apps.googleusercontent.com",
    "project_id": "...",
    "client_secret": "...",
    ...
  }
}
```

### 7. Get Your Spreadsheet ID

1. Open your Google Sheets document
2. Look at the URL in your browser:
   ```
   https://docs.google.com/spreadsheets/d/1a2b3c4d5e6f7g8h9i0j1k2l3m4n5o6p7q8r9s0t/edit
                                          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
                                          This is your SPREADSHEET_ID
   ```
3. Copy that long alphanumeric string

### 8. Test the Connection

```bash
python3 test_sheets_push.py YOUR_SPREADSHEET_ID
```

Replace `YOUR_SPREADSHEET_ID` with the ID you copied above.

### 9. First Run - Authorization Flow

When you run the script for the first time:

1. **Browser opens automatically** to Google sign-in
2. **Sign in** with your Google account
3. You'll see a warning "Google hasn't verified this app"
   - Click "Advanced"
   - Click "Go to Recipe Manager (unsafe)"
   - This is normal for personal projects
4. **Grant permissions**
   - Click "Allow" to let the app access your sheets
5. **Browser shows success message**
   - "The authentication flow has completed"
   - Close the browser tab
6. **Return to terminal**
   - Script continues automatically

### 10. What Gets Saved

After successful authentication:
- `token.pickle` is created (contains your auth token)
- Future runs won't require browser authentication
- Token is valid until you revoke it

## Troubleshooting

### "credentials.json not found"
- Make sure the file is named exactly `credentials.json`
- Check it's in the `recipes/` directory
- Verify it's valid JSON (not corrupted)

### "invalid_client" error
- The credentials.json file is invalid
- Re-download from Google Cloud Console
- Make sure you selected "Desktop app" not "Web application"

### "Access denied" or permission errors
- Make sure you own the Google Sheet
- Or have edit access to it
- The Google account you authorize must have access

### Can't open browser automatically
The script will print a URL you can copy/paste into your browser manually.

### Token expired
- Delete `token.pickle`
- Run script again to re-authenticate

## Security Notes

- ✅ `credentials.json` and `token.pickle` are in `.gitignore`
- ✅ They won't be committed to git
- ⚠️  Don't share these files with anyone
- ⚠️  Don't commit them to public repositories

## What the Script Can Do

Once authenticated, the script can:
- ✅ Read your spreadsheet structure
- ✅ Write new recipes to your sheets
- ✅ Format cells (borders, merging)
- ❌ Cannot delete data
- ❌ Cannot access other Google services

## Alternative: Service Account (Advanced)

For automated scripts without browser interaction, you can use a service account instead:

1. Create service account in Google Cloud Console
2. Download service account JSON key
3. Share your Google Sheet with the service account email
4. Modify the authentication code to use service account

(Not covered in this guide - OAuth is easier for personal use)

## Need Help?

Common issues:
- Make sure Sheets API is enabled in your project
- Verify the spreadsheet ID is correct
- Check you have edit access to the sheet
- Ensure credentials.json is valid JSON

If stuck, the error messages usually point to the issue!
