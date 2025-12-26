# Quick Start Guide - pdfgrep for Windows

## 1. Install Dependencies

Open PowerShell or Command Prompt in this directory and run:

```bash
pip install -r requirements.txt
```

## 2. Test the Script

Try a simple search:

```bash
python pdfgrepForWindows.py --help
```

Search in a PDF file:

```bash
python pdfgrepForWindows.py "search term" yourfile.pdf
```

## 3. Build the Executable

Simply run the batch file:

```bash
build_exe.bat
```

This will:
- Install all required dependencies
- Compile the Python script into a standalone `.exe` file
- Place the executable in the `dist` folder

## 4. Use the Executable

After building, you can use it like this:

```bash
dist\pdfgrep.exe "search term" yourfile.pdf
```

## 5. Install System-Wide (Optional)

To use `pdfgrep` from anywhere:

1. Copy `dist\pdfgrep.exe` to a permanent location (e.g., `C:\Program Files\pdfgrep\`)
2. Add that location to your PATH environment variable

Or simply copy it to an existing PATH directory like `C:\Windows\System32\`

## Common Usage Examples

```bash
# Search with page numbers
pdfgrep -n "important text" document.pdf

# Search all PDFs in a folder
pdfgrep -r "keyword" C:\Documents\

# Count occurrences
pdfgrep -c "keyword" *.pdf

# Case-insensitive search
pdfgrep -i "Hello World" file.pdf

# Show 2 lines of context
pdfgrep -C 2 "keyword" file.pdf
```

## Troubleshooting

**Issue**: "pip is not recognized"
- Install Python from python.org and make sure "Add to PATH" is checked

**Issue**: "PyInstaller failed"
- Make sure you have the latest pip: `pip install --upgrade pip`
- Try installing PyInstaller separately: `pip install pyinstaller`

**Issue**: Executable is very large
- This is normal. PyInstaller bundles Python and all libraries (~15-30 MB)

**Issue**: Antivirus flags the executable
- This is a false positive common with PyInstaller. Add an exception or build with `--clean` flag
