# GUI User Guide - pdfgrep for Windows

## Quick Start

### Running the GUI

**Option 1 - Python Script:**
```bash
python pdfgrep_gui.py
```

**Option 2 - Batch File:**
Simply double-click `run_gui.bat`

**Option 3 - Executable (after building):**
```bash
dist\pdfgrep-gui.exe
```

## Interface Overview

### 1. Search Pattern Box
- Enter the text or pattern you want to search for
- **Case sensitive**: Check to match exact case
- **Regex**: Use regular expressions (uncheck for literal text search)

### 2. Search Location
- **Browse File**: Select a single PDF file
- **Browse Folder**: Select a folder to search (supports recursive search)
- Or type/paste the path directly

### 3. Options Panel

**Recursive search**: When searching a folder, include all subfolders

**Show page numbers**: Display which page each match was found on

**Page range**: Limit search to specific pages
- Example: `1-5` searches pages 1 through 5
- Example: `1-5,7,9-10` searches pages 1-5, 7, and 9-10

**Password**: Enter password for encrypted PDF files

### 4. Search Controls

- **🔍 Search**: Start the search
- **⏹ Stop**: Stop an ongoing search
- **Clear Results**: Clear the results window
- **Export Results**: Save results to a text file

### 5. Results Window
- Color-coded display:
  - **Blue/Bold**: File names
  - **Green**: Page numbers
  - **Red/Highlighted**: Matched text
- Scroll through results
- Copy text with Ctrl+C

## Example Workflows

### Search for a Word in One PDF
1. Click **Browse File**
2. Select your PDF
3. Type your search term (e.g., "invoice")
4. Uncheck **Regex** for literal search
5. Click **🔍 Search**

### Find All Occurrences in a Folder
1. Click **Browse Folder**
2. Select the folder containing PDFs
3. Ensure **Recursive search** is checked
4. Enter your search pattern
5. Click **🔍 Search**

### Search Specific Pages Only
1. Select file or folder
2. Enter search pattern
3. In **Page range**, type: `1-10`
4. Click **🔍 Search**

### Case-Insensitive Search
1. Enter your pattern
2. Leave **Case sensitive** unchecked
3. Click **🔍 Search**

### Using Regular Expressions
1. Ensure **Regex** is checked
2. Enter regex pattern (e.g., `\d{3}-\d{4}` for phone numbers)
3. Click **🔍 Search**

### Export Results
1. After searching, click **Export Results**
2. Choose location and filename
3. Results saved as plain text file

## Tips & Tricks

### Regex Patterns
- `\d+` - Match one or more digits
- `\w+` - Match word characters
- `email.*@` - Find email addresses
- `[0-9]{3}-[0-9]{4}` - Find formatted numbers

### Search Performance
- Searching large folders may take time
- Progress bar shows current file and page
- Use **Page range** to limit search scope
- Click **Stop** to cancel long searches

### Working with Results
- Results show full context of matched lines
- Page numbers help you navigate to exact location
- Use Ctrl+F in results window to find specific matches
- Export results for documentation or sharing

## Keyboard Shortcuts

- **Ctrl+C**: Copy selected text from results
- **Ctrl+A**: Select all text in results
- **Enter**: Start search (when pattern box is focused)

## Troubleshooting

**"PyPDF2 is required" error:**
- Run: `pip install PyPDF2`

**No results found:**
- Check spelling and case sensitivity
- Try unchecking **Case sensitive**
- If using regex, verify pattern syntax
- Some PDFs are scanned images with no searchable text

**Encrypted PDF:**
- Enter password in **Password** field
- Click Search - it will try to decrypt

**Application won't start:**
- Make sure Python is installed
- Run from terminal to see error messages
- Check that all dependencies are installed

**Slow performance:**
- Large PDFs take longer to process
- Use **Page range** to search specific sections
- Search single files instead of large folders

## Building the GUI Executable

To create a standalone `.exe` file:

```bash
build_gui_exe.bat
```

The executable will be in `dist\pdfgrep-gui.exe` and can run without Python installed!

**Note**: The executable is about 15-30 MB because it includes Python and all libraries.

## Comparison: GUI vs Command-Line

| Feature | GUI | Command-Line |
|---------|-----|--------------|
| Ease of use | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ |
| Visual feedback | ✅ Yes | ❌ No |
| Automation/scripting | ❌ No | ✅ Yes |
| Batch processing | Limited | ✅ Full |
| Learning curve | Low | Medium |
| Best for | Interactive use | Automation, scripts |

**Recommendation**: Use the GUI for occasional searches and the command-line tool for automation and scripting!
