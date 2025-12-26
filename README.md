# pdfgrep for Windows

A Python implementation of pdfgrep that works on Windows and can be compiled into a standalone executable.

**Available in two versions:**
- 🖥️ **Command-line tool** (`pdfgrepForWindows.py`) - For automation and scripting
- 🎨 **GUI application** (`pdfgrep_gui.py`) - User-friendly graphical interface

## Features

This implementation includes most of the core features of the original pdfgrep:

### Pattern Matching
- ✅ Extended regular expressions (default)
- ✅ Fixed string search (`-F`)
- ✅ Perl-compatible regex (`-P`)
- ✅ Case-insensitive search (`-i`)
- ✅ Multiple patterns (`-e`, `-f`)

### Output Control
- ✅ Count matches (`-c`, `-p`)
- ✅ List matching/non-matching files (`-l`, `-L`)
- ✅ Show only matched text (`-o`)
- ✅ Limit matches (`-m`)
- ✅ Quiet mode (`-q`)
- ✅ Color output (`--color`)

### File Selection
- ✅ Recursive search (`-r`, `-R`)
- ✅ Include/exclude patterns (`--include`, `--exclude`)
- ✅ Wildcard support

### Other Features
- ✅ Page numbers (`-n`)
- ✅ Context lines (`-A`, `-B`, `-C`)
- ✅ Password-protected PDFs (`--password`)
- ✅ Page range filtering (`--page-range`)
- ✅ Filename prefixes (`-H`, `-h`)
- ✅ Custom separators (`-Z`, `--match-prefix-separator`)

## Installation

### Option 1: Use as Python Script

1. Install Python 3.7 or higher
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the command-line version:
   ```bash
   python pdfgrepForWindows.py [OPTIONS] PATTERN FILE...
   ```
4. Or run the GUI version:
   ```bash
   python pdfgrep_gui.py
   # Or simply double-click run_gui.bat
   ```

### Option 2: Build Standalone Executables

**For Command-Line Tool:**
1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the build script:
   ```bash
   build_exe.bat
   ```
3. The executable will be created in `dist\pdfgrep.exe`

**For GUI Application:**
1. Install dependencies (if not already done)
2. Run the GUI build script:
   ```bash
   build_gui_exe.bat
   ```
3. The GUI executable will be created in `dist\pdfgrep-gui.exe`

4. Copy either or both executables to a directory in your PATH or use them directly

## GUI Application

The GUI version provides an intuitive interface with:
- **File/Folder Browser** - Easily select PDF files or folders
- **Pattern Input** - Enter search terms with regex support
- **Options Panel** - Toggle case-sensitivity, recursive search, page numbers
- **Live Progress** - See search progress with progress bar
- **Highlighted Results** - Matches are color-coded for easy reading
- **Export Function** - Save results to text file

**To use the GUI:**
```bash
python pdfgrep_gui.py
# Or use the shortcut:
run_gui.bat
# Or after building:
dist\pdfgrep-gui.exe
```

## Command-Line Usage Examples

### Basic Search
```bash
# Search for a pattern in a PDF
pdfgrep "search term" document.pdf

# Search with page numbers
pdfgrep -n "search term" document.pdf

# Case-insensitive search
pdfgrep -i "hello world" document.pdf
```

### Recursive Search
```bash
# Search all PDFs in current directory and subdirectories
pdfgrep -r "pattern" .

# Search with specific include pattern
pdfgrep -r --include "report*.pdf" "pattern" .

# Exclude certain files
pdfgrep -r --exclude "draft*.pdf" "pattern" .
```

### Count and List
```bash
# Count matches in each file
pdfgrep -c "pattern" *.pdf

# List files containing matches
pdfgrep -l "pattern" *.pdf

# List files NOT containing matches
pdfgrep -L "pattern" *.pdf
```

### Context Display
```bash
# Show 2 lines of context before and after matches
pdfgrep -C 2 "pattern" document.pdf

# Show 3 lines after matches
pdfgrep -A 3 "pattern" document.pdf

# Show 1 line before matches
pdfgrep -B 1 "pattern" document.pdf
```

### Advanced Options
```bash
# Search only specific pages
pdfgrep --page-range "1-5,10,15-20" "pattern" document.pdf

# Search password-protected PDF
pdfgrep --password "mypassword" "pattern" secure.pdf

# Show only matched text (no context)
pdfgrep -o "pattern" document.pdf

# Stop after 10 matches
pdfgrep -m 10 "pattern" document.pdf
```

### Multiple Patterns
```bash
# Search for multiple patterns
pdfgrep -e "pattern1" -e "pattern2" document.pdf

# Read patterns from file
pdfgrep -f patterns.txt document.pdf
```

### Output Formatting
```bash
# Use null separator (good for piping to xargs)
pdfgrep -Z -l "pattern" *.pdf | xargs -0 ...

# Custom separator
pdfgrep --match-prefix-separator "|" "pattern" document.pdf

# Disable colors
pdfgrep --color=never "pattern" document.pdf
```

## Command-Line Options

```
usage: pdfgrep [OPTION...] PATTERN FILE...

Pattern Interpretation:
  -e, --regexp PATTERN      Use PATTERN as the pattern
  -f, --file FILE          Read patterns from FILE
  -F, --fixed-strings      Interpret pattern as fixed strings
  -P, --perl-regexp        Interpret pattern as Perl regexp
  -i, --ignore-case        Ignore case distinctions

Output Control:
  -c, --count              Print count of matches per file
  -p, --page-count         Print count of matches per page
  -L, --files-without-match Print files without matches
  -l, --files-with-matches  Print files with matches
  -m, --max-count NUM      Stop after NUM matches
  -o, --only-matching      Print only matched parts
  -q, --quiet              Suppress all output
  --color WHEN             Use colors (always, never, auto)

Line Prefix Control:
  -H, --with-filename      Print filename with matches
  -h, --no-filename        Suppress filename prefix
  -n, --page-number        Print page number with matches
  -Z, --null               Output null byte as separator
  --match-prefix-separator SEP  Use SEP instead of colon

Context Control:
  -A, --after-context NUM  Print NUM lines after match
  -B, --before-context NUM Print NUM lines before match
  -C, --context NUM        Print NUM lines before and after

File Selection:
  -r, --recursive          Search directories recursively
  -R, --dereference-recursive  Search recursively, follow symlinks
  --exclude GLOB           Skip files matching GLOB
  --include GLOB           Search only files matching GLOB

Other Options:
  --password PASSWORD      Password for encrypted PDFs
  --page-range RANGE       Limit to page range (e.g., 1-5,7,9-10)
  --debug                  Enable debug output
  --warn-empty             Warn if PDF has no searchable text
  -V, --version            Show version information
```

## Exit Status

- **0**: At least one match found
- **1**: No match found
- **2**: An error occurred

## Building from Source

To customize the build or create optimized executables:

```bash
# Basic build
pyinstaller --onefile --name pdfgrep pdfgrepForWindows.py

# Optimized build (smaller size)
pyinstaller --onefile --name pdfgrep --strip pdfgrepForWindows.py

# With custom icon
pyinstaller --onefile --name pdfgrep --icon=icon.ico pdfgrepForWindows.py
```

## Requirements

- Python 3.7+
- PyPDF2 3.0.0+
- PyInstaller 5.0.0+ (for building executable)

## Limitations

- The `--cache` and `--unac` options from original pdfgrep are not implemented
- Performance may differ from the native C implementation
- Some advanced PCRE features may not be available

## Troubleshooting

### "PyPDF2 not found" error
Install dependencies: `pip install PyPDF2`

### Executable won't run
Make sure you have Visual C++ Redistributable installed (for PyInstaller builds)

### No text found in PDF
Some PDFs (especially scanned documents) contain only images. Use `--warn-empty` to detect these.
Consider using OCR tools for scanned PDFs before searching.

## License

This implementation is created for educational and personal use.

## Credits

Based on the original pdfgrep by Hans-Peter Deifel
- Website: https://pdfgrep.org
- Repository: https://gitlab.com/pdfgrep/pdfgrep
