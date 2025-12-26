#!/usr/bin/env python3
"""
pdfgrep for Windows - Search for text patterns in PDF files
A Python implementation compatible with Windows that can be compiled to .exe
"""

import argparse
import os
import sys
import re
import glob as glob_module
from pathlib import Path
from typing import List, Tuple, Optional
import fnmatch

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is required. Install with: pip install PyPDF2", file=sys.stderr)
    sys.exit(2)

# ANSI color codes
class Colors:
    RESET = '\033[0m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    
    @staticmethod
    def is_terminal():
        """Check if stdout is a terminal"""
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()


class PDFGrep:
    def __init__(self, args):
        self.args = args
        self.total_matches = 0
        self.files_with_matches = []
        self.use_colors = self._should_use_colors()
        
    def _should_use_colors(self):
        """Determine if colors should be used"""
        if self.args.color == 'never':
            return False
        elif self.args.color == 'always':
            return True
        else:  # auto
            return Colors.is_terminal()
    
    def colorize(self, text: str, color: str) -> str:
        """Add color to text if colors are enabled"""
        if not self.use_colors:
            return text
        return f"{color}{text}{Colors.RESET}"
    
    def search_pdf(self, pdf_path: str, patterns: List[re.Pattern]) -> List[Tuple[int, str, List[Tuple[int, int]]]]:
        """
        Search for patterns in a PDF file
        Returns: List of (page_num, text, [(match_start, match_end)])
        """
        matches = []
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Handle password-protected PDFs
                if reader.is_encrypted:
                    decrypted = False
                    if self.args.password:
                        for pwd in self.args.password:
                            try:
                                reader.decrypt(pwd)
                                decrypted = True
                                break
                            except:
                                continue
                    if not decrypted:
                        print(f"Warning: {pdf_path} is encrypted and could not be decrypted", file=sys.stderr)
                        return matches
                
                # Get page range
                total_pages = len(reader.pages)
                pages_to_search = self._get_page_range(total_pages)
                
                matches_found = 0
                
                for page_num in pages_to_search:
                    if self.args.max_count and matches_found >= self.args.max_count:
                        break
                    
                    try:
                        page = reader.pages[page_num - 1]  # 0-indexed
                        text = page.extract_text()
                        
                        if not text and self.args.warn_empty and page_num == 1:
                            print(f"Warning: {pdf_path} contains no searchable text", file=sys.stderr)
                            continue
                        
                        # Search for patterns
                        for pattern in patterns:
                            if self.args.max_count and matches_found >= self.args.max_count:
                                break
                            
                            # Split text into lines for context
                            lines = text.split('\n')
                            
                            for line_idx, line in enumerate(lines):
                                if self.args.max_count and matches_found >= self.args.max_count:
                                    break
                                
                                search_text = line if not self.args.ignore_case else line.lower()
                                pattern_to_use = pattern if not self.args.ignore_case else re.compile(pattern.pattern, pattern.flags | re.IGNORECASE)
                                
                                for match in pattern_to_use.finditer(line):
                                    if self.args.max_count and matches_found >= self.args.max_count:
                                        break
                                    
                                    # Get context lines
                                    context_before = []
                                    context_after = []
                                    
                                    if self.args.before_context:
                                        start_idx = max(0, line_idx - self.args.before_context)
                                        context_before = lines[start_idx:line_idx]
                                    
                                    if self.args.after_context:
                                        end_idx = min(len(lines), line_idx + self.args.after_context + 1)
                                        context_after = lines[line_idx + 1:end_idx]
                                    
                                    matches.append((
                                        page_num,
                                        line,
                                        [(match.start(), match.end())],
                                        context_before,
                                        context_after
                                    ))
                                    matches_found += 1
                    
                    except Exception as e:
                        if self.args.debug:
                            print(f"Debug: Error reading page {page_num} of {pdf_path}: {e}", file=sys.stderr)
                        continue
        
        except FileNotFoundError:
            print(f"Error: {pdf_path} not found", file=sys.stderr)
            return []
        except Exception as e:
            print(f"Error: Failed to read {pdf_path}: {e}", file=sys.stderr)
            return []
        
        return matches
    
    def _get_page_range(self, total_pages: int) -> List[int]:
        """Parse page range argument and return list of page numbers"""
        if not self.args.page_range:
            return list(range(1, total_pages + 1))
        
        pages = set()
        for part in self.args.page_range.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                start = int(start.strip())
                end = int(end.strip())
                pages.update(range(start, end + 1))
            else:
                pages.add(int(part))
        
        return sorted([p for p in pages if 1 <= p <= total_pages])
    
    def format_output(self, pdf_path: str, page_num: int, line: str, match_positions: List[Tuple[int, int]], 
                      context_before: List[str] = None, context_after: List[str] = None) -> str:
        """Format a match for output"""
        parts = []
        
        # Filename
        if self.args.with_filename or (not self.args.no_filename and len(self.args.files) > 1):
            filename = self.colorize(pdf_path, Colors.MAGENTA)
            parts.append(filename)
        
        # Page number
        if self.args.page_number:
            page_str = self.colorize(str(page_num), Colors.GREEN)
            parts.append(page_str)
        
        # Separator
        separator = '\0' if self.args.null else self.args.match_prefix_separator
        prefix = separator.join(parts)
        
        if prefix:
            prefix += separator
        
        # Handle only-matching option
        if self.args.only_matching:
            results = []
            for start, end in match_positions:
                matched_text = line[start:end]
                matched_text = self.colorize(matched_text, Colors.RED)
                results.append(prefix + matched_text)
            return '\n'.join(results)
        
        # Highlight matches in line
        output_line = line
        if self.use_colors and match_positions:
            # Sort positions in reverse to avoid offset issues
            sorted_positions = sorted(match_positions, reverse=True)
            for start, end in sorted_positions:
                matched_text = self.colorize(line[start:end], Colors.RED)
                output_line = output_line[:start] + matched_text + output_line[end:]
        
        result_lines = []
        
        # Add context before
        if context_before and not self.args.only_matching:
            for ctx_line in context_before:
                result_lines.append(prefix + ctx_line)
        
        # Add main line
        result_lines.append(prefix + output_line)
        
        # Add context after
        if context_after and not self.args.only_matching:
            for ctx_line in context_after:
                result_lines.append(prefix + ctx_line)
        
        return '\n'.join(result_lines)
    
    def process_file(self, pdf_path: str, patterns: List[re.Pattern]) -> int:
        """Process a single PDF file"""
        matches = self.search_pdf(pdf_path, patterns)
        match_count = len(matches)
        
        if match_count > 0:
            self.files_with_matches.append(pdf_path)
        
        # Handle different output modes
        if self.args.files_with_matches:
            if match_count > 0:
                separator = '\0' if self.args.null else '\n'
                print(pdf_path, end=separator)
        elif self.args.files_without_match:
            if match_count == 0:
                separator = '\0' if self.args.null else '\n'
                print(pdf_path, end=separator)
        elif self.args.count:
            print(f"{pdf_path}{self.args.match_prefix_separator}{match_count}")
        elif self.args.page_count:
            # Count matches per page
            page_counts = {}
            for page_num, _, _, _, _ in matches:
                page_counts[page_num] = page_counts.get(page_num, 0) + 1
            for page_num, count in sorted(page_counts.items()):
                print(f"{pdf_path}{self.args.match_prefix_separator}{page_num}{self.args.match_prefix_separator}{count}")
        elif not self.args.quiet:
            # Print all matches
            last_page = None
            for page_num, line, match_positions, context_before, context_after in matches:
                # Add separator between different pages with context
                if (self.args.before_context or self.args.after_context) and last_page is not None and last_page != page_num:
                    print("--")
                
                output = self.format_output(pdf_path, page_num, line, match_positions, context_before, context_after)
                print(output)
                last_page = page_num
        
        return match_count
    
    def find_files(self, path: str, recursive: bool = False) -> List[str]:
        """Find PDF files based on include/exclude patterns"""
        files = []
        
        path_obj = Path(path)
        
        if path_obj.is_file():
            return [str(path_obj)]
        
        if path_obj.is_dir():
            if recursive:
                # Recursive search
                for root, dirs, filenames in os.walk(path, followlinks=self.args.dereference_recursive):
                    for filename in filenames:
                        if self._should_include_file(filename):
                            files.append(os.path.join(root, filename))
            else:
                # Non-recursive, just the directory
                for item in path_obj.iterdir():
                    if item.is_file() and self._should_include_file(item.name):
                        files.append(str(item))
        
        return files
    
    def _should_include_file(self, filename: str) -> bool:
        """Check if file should be included based on include/exclude patterns"""
        # Check exclude patterns first
        if self.args.exclude:
            for pattern in self.args.exclude:
                if fnmatch.fnmatch(filename, pattern):
                    return False
        
        # Check include patterns
        if self.args.include:
            for pattern in self.args.include:
                if fnmatch.fnmatch(filename, pattern):
                    return True
            return False
        
        # Default include pattern for PDFs
        return fnmatch.fnmatch(filename.lower(), '*.pdf')
    
    def compile_patterns(self) -> List[re.Pattern]:
        """Compile search patterns from arguments"""
        patterns = []
        
        # Patterns from -e/--regexp
        if self.args.regexp:
            for pattern_str in self.args.regexp:
                patterns.append(self._compile_pattern(pattern_str))
        
        # Patterns from -f/--file
        if self.args.pattern_file:
            for file_path in self.args.pattern_file:
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        for line in f:
                            line = line.rstrip('\n')
                            if line:  # Skip empty lines
                                patterns.append(self._compile_pattern(line))
                except FileNotFoundError:
                    print(f"Error: Pattern file {file_path} not found", file=sys.stderr)
                    sys.exit(2)
        
        # Pattern from positional argument
        if self.args.pattern:
            patterns.append(self._compile_pattern(self.args.pattern))
        
        if not patterns:
            print("Error: No pattern specified", file=sys.stderr)
            sys.exit(2)
        
        return patterns
    
    def _compile_pattern(self, pattern_str: str) -> re.Pattern:
        """Compile a single pattern string to regex"""
        flags = 0
        
        if self.args.ignore_case:
            flags |= re.IGNORECASE
        
        if self.args.fixed_strings:
            # Escape special regex characters
            pattern_str = re.escape(pattern_str)
        elif self.args.perl_regexp:
            # Python's re module is similar to PCRE
            pass
        
        try:
            return re.compile(pattern_str, flags)
        except re.error as e:
            print(f"Error: Invalid regex pattern '{pattern_str}': {e}", file=sys.stderr)
            sys.exit(2)
    
    def run(self) -> int:
        """Main execution"""
        # Compile patterns
        patterns = self.compile_patterns()
        
        # Collect all files to search
        all_files = []
        
        if not self.args.files:
            # No files specified, search current directory if recursive
            if self.args.recursive or self.args.dereference_recursive:
                all_files = self.find_files('.', recursive=True)
            else:
                print("Error: No files specified", file=sys.stderr)
                return 2
        else:
            for file_arg in self.args.files:
                if self.args.recursive or self.args.dereference_recursive:
                    all_files.extend(self.find_files(file_arg, recursive=True))
                else:
                    # Handle glob patterns
                    expanded = glob_module.glob(file_arg)
                    if expanded:
                        all_files.extend(expanded)
                    elif os.path.exists(file_arg):
                        all_files.append(file_arg)
                    else:
                        print(f"Warning: {file_arg} not found", file=sys.stderr)
        
        if not all_files:
            print("Error: No PDF files found", file=sys.stderr)
            return 2
        
        # Process each file
        total_matches = 0
        error_occurred = False
        
        for pdf_file in all_files:
            try:
                match_count = self.process_file(pdf_file, patterns)
                total_matches += match_count
                
                # Exit early if quiet mode and match found
                if self.args.quiet and match_count > 0:
                    return 0
            except Exception as e:
                error_occurred = True
                if self.args.debug:
                    print(f"Debug: Error processing {pdf_file}: {e}", file=sys.stderr)
        
        # Determine exit status
        if self.args.quiet and total_matches > 0:
            return 0
        elif total_matches > 0:
            return 0
        elif error_occurred:
            return 2
        else:
            return 1


def main():
    parser = argparse.ArgumentParser(
        description='Search for PATTERN in PDF files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  pdfgrep -n pattern file.pdf           Search for pattern and show page numbers
  pdfgrep -r pattern                    Search recursively in current directory
  pdfgrep -i "hello world" *.pdf        Case-insensitive search in all PDFs
  pdfgrep -c pattern file.pdf           Count matches in file
  pdfgrep -l pattern *.pdf              List files with matches
        """
    )
    
    # Pattern specification
    parser.add_argument('pattern', nargs='?', help='Pattern to search for')
    parser.add_argument('files', nargs='*', help='PDF files to search')
    
    # Pattern interpretation
    parser.add_argument('-e', '--regexp', action='append', help='Use PATTERN as the pattern')
    parser.add_argument('-f', '--file', dest='pattern_file', action='append', help='Read patterns from FILE')
    parser.add_argument('-F', '--fixed-strings', action='store_true', help='Interpret pattern as fixed strings')
    parser.add_argument('-P', '--perl-regexp', action='store_true', help='Interpret pattern as Perl regexp')
    parser.add_argument('-i', '--ignore-case', action='store_true', help='Ignore case distinctions')
    
    # Output control
    parser.add_argument('-c', '--count', action='store_true', help='Print count of matches per file')
    parser.add_argument('-p', '--page-count', action='store_true', help='Print count of matches per page')
    parser.add_argument('-L', '--files-without-match', action='store_true', help='Print files without matches')
    parser.add_argument('-l', '--files-with-matches', action='store_true', help='Print files with matches')
    parser.add_argument('-m', '--max-count', type=int, help='Stop after NUM matches')
    parser.add_argument('-o', '--only-matching', action='store_true', help='Print only matched parts')
    parser.add_argument('-q', '--quiet', action='store_true', help='Suppress all output')
    parser.add_argument('--color', choices=['always', 'never', 'auto'], default='auto', help='Use colors in output')
    
    # Line prefix control
    parser.add_argument('-H', '--with-filename', action='store_true', help='Print filename with matches')
    parser.add_argument('-h', '--no-filename', action='store_true', help='Suppress filename prefix')
    parser.add_argument('-n', '--page-number', action='store_true', help='Print page number with matches')
    parser.add_argument('-Z', '--null', action='store_true', help='Output null byte as separator')
    parser.add_argument('--match-prefix-separator', default=':', help='Separator for filename:page:text')
    
    # Context control
    parser.add_argument('-A', '--after-context', type=int, default=0, help='Print NUM lines after match')
    parser.add_argument('-B', '--before-context', type=int, default=0, help='Print NUM lines before match')
    parser.add_argument('-C', '--context', type=int, help='Print NUM lines before and after match')
    
    # File selection
    parser.add_argument('-r', '--recursive', action='store_true', help='Search directories recursively')
    parser.add_argument('-R', '--dereference-recursive', action='store_true', help='Search recursively, follow all symlinks')
    parser.add_argument('--exclude', action='append', help='Skip files matching GLOB')
    parser.add_argument('--include', action='append', help='Search only files matching GLOB')
    
    # Other options
    parser.add_argument('--password', action='append', help='Password for encrypted PDFs')
    parser.add_argument('--page-range', help='Limit search to page range (e.g., 1-5,7,9-10)')
    parser.add_argument('--debug', action='store_true', help='Enable debug output')
    parser.add_argument('--warn-empty', action='store_true', help='Warn if PDF has no searchable text')
    parser.add_argument('-V', '--version', action='version', version='pdfgrep for Windows v1.0.0')
    
    args = parser.parse_args()
    
    # Handle -C context option
    if args.context:
        args.before_context = args.context
        args.after_context = args.context
    
    # Page count implies page number
    if args.page_count:
        args.page_number = True
    
    # Create and run PDFGrep
    grep = PDFGrep(args)
    exit_code = grep.run()
    sys.exit(exit_code)


if __name__ == '__main__':
    main()
