#!/usr/bin/env python3
"""
pdfgrep GUI - Graphical interface for searching PDF files
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import threading
import queue
import os
import sys
from pathlib import Path
import re

try:
    import PyPDF2
except ImportError:
    print("Error: PyPDF2 is required. Install with: pip install PyPDF2")
    sys.exit(1)

# Import the core functionality from pdfgrepForWindows
# We'll reuse the PDFGrep class logic
import PyPDF2


class Tooltip:
    """Create a tooltip for a widget"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tipwindow = None
        self.id = None
        self.x = self.y = 0
        widget.bind("<Enter>", self.on_enter, add="+")
        widget.bind("<Leave>", self.on_leave, add="+")
        widget.bind("<Motion>", self.on_motion, add="+")
    
    def on_enter(self, event=None):
        self.show_tip()
    
    def on_leave(self, event=None):
        self.hide_tip()
    
    def on_motion(self, event=None):
        if self.tipwindow or not self.text:
            return
        self.show_tip()
    
    def show_tip(self):
        if self.tipwindow or not self.text:
            return
        x = self.widget.winfo_rootx() + 20
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 10
        
        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.wm_geometry(f"+{x}+{y}")
        
        label = tk.Label(tw, text=self.text, background="#ffffea", relief=tk.SOLID,
                        borderwidth=1, font=('Arial', 9), wraplength=250, justify=tk.LEFT)
        label.pack(ipadx=5, ipady=3)
    
    def hide_tip(self):
        if self.tipwindow:
            self.tipwindow.destroy()
            self.tipwindow = None


class PDFSearcher:
    """Core PDF search functionality for GUI"""
    
    def __init__(self, progress_callback=None):
        self.progress_callback = progress_callback
        self.stop_flag = False
    
    def search_pdf(self, pdf_path, pattern, case_sensitive=True, page_range=None, password=None):
        """Search a single PDF file"""
        results = []
        
        try:
            flags = 0 if case_sensitive else re.IGNORECASE
            regex = re.compile(pattern, flags)
            
            with open(pdf_path, 'rb') as file:
                reader = PyPDF2.PdfReader(file)
                
                # Handle encryption
                if reader.is_encrypted and password:
                    try:
                        reader.decrypt(password)
                    except:
                        return [(0, f"Failed to decrypt {pdf_path}", [])]
                
                total_pages = len(reader.pages)
                
                # Parse page range
                if page_range:
                    pages_to_search = self._parse_page_range(page_range, total_pages)
                else:
                    pages_to_search = range(1, total_pages + 1)
                
                for page_num in pages_to_search:
                    if self.stop_flag:
                        break
                    
                    try:
                        page = reader.pages[page_num - 1]
                        text = page.extract_text()
                        
                        if not text:
                            continue
                        
                        # Search each line
                        for line in text.split('\n'):
                            matches = list(regex.finditer(line))
                            if matches:
                                results.append((page_num, line.strip(), [(m.start(), m.end()) for m in matches]))
                    
                    except Exception as e:
                        results.append((page_num, f"Error reading page: {e}", []))
                    
                    # Update progress
                    if self.progress_callback:
                        progress = (page_num / total_pages) * 100
                        self.progress_callback(pdf_path, page_num, total_pages, progress)
        
        except FileNotFoundError:
            results.append((0, f"File not found: {pdf_path}", []))
        except Exception as e:
            results.append((0, f"Error: {e}", []))
        
        return results
    
    def _parse_page_range(self, range_str, total_pages):
        """Parse page range string like '1-5,7,9-10'"""
        pages = set()
        for part in range_str.split(','):
            part = part.strip()
            if '-' in part:
                start, end = part.split('-')
                pages.update(range(int(start), int(end) + 1))
            else:
                pages.add(int(part))
        return sorted([p for p in pages if 1 <= p <= total_pages])
    
    def search_directory(self, directory, pattern, recursive=True, result_callback=None, **kwargs):
        """Search all PDFs in a directory"""
        pdf_files = []
        
        # Find all PDF files
        if recursive:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if file.lower().endswith('.pdf'):
                        pdf_files.append(os.path.join(root, file))
        else:
            for file in os.listdir(directory):
                if file.lower().endswith('.pdf'):
                    pdf_files.append(os.path.join(directory, file))
        
        # Search each file and emit results immediately
        for i, pdf_file in enumerate(pdf_files):
            if self.stop_flag:
                break
            
            results = self.search_pdf(pdf_file, pattern, **kwargs)
            if results:
                # Emit results immediately after finding them
                if result_callback:
                    result_callback(pdf_file, results)


class PDFGrepGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("pdfgrep - PDF Search Tool")
        self.root.geometry("900x700")
        
        self.searcher = PDFSearcher(progress_callback=self.update_progress)
        self.search_thread = None
        self.results_queue = queue.Queue()
        
        self.create_widgets()
        
        # Check for results periodically
        self.root.after(100, self.check_queue)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(6, weight=1)
        
        # === Search Pattern Section ===
        pattern_label_frame = ttk.Frame(main_frame)
        pattern_label_frame.grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        
        ttk.Label(pattern_label_frame, text="Search Pattern:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        pattern_help = ttk.Label(pattern_label_frame, text="?", font=('Arial', 9, 'bold'), 
                                foreground="#0066CC", cursor="hand2")
        pattern_help.pack(side=tk.LEFT, padx=(5, 0))
        Tooltip(pattern_help, "Enter the text or regex pattern to search for.\nEnable 'Regex' to use regular expressions.\nExamples: 'invoice', '[0-9]{3}-[0-9]{4}', '^Date:.*2024$'")
        
        pattern_frame = ttk.Frame(main_frame)
        pattern_frame.grid(row=1, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        pattern_frame.columnconfigure(0, weight=1)
        
        self.pattern_var = tk.StringVar()
        pattern_entry = ttk.Entry(pattern_frame, textvariable=self.pattern_var, font=('Arial', 10))
        pattern_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        case_frame = ttk.Frame(pattern_frame)
        case_frame.grid(row=0, column=1, padx=5)
        self.case_var = tk.BooleanVar()
        case_check = ttk.Checkbutton(case_frame, text="Case sensitive", variable=self.case_var)
        case_check.pack(side=tk.LEFT)
        case_help = ttk.Label(case_frame, text="?", font=('Arial', 9, 'bold'), 
                             foreground="#0066CC", cursor="hand2")
        case_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(case_help, "When enabled, 'Hello' will not match 'hello'.\nWhen disabled, case is ignored.")
        
        regex_frame = ttk.Frame(pattern_frame)
        regex_frame.grid(row=0, column=2)
        self.regex_var = tk.BooleanVar(value=True)
        regex_check = ttk.Checkbutton(regex_frame, text="Regex", variable=self.regex_var)
        regex_check.pack(side=tk.LEFT)
        regex_help = ttk.Label(regex_frame, text="?", font=('Arial', 9, 'bold'), 
                              foreground="#0066CC", cursor="hand2")
        regex_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(regex_help, "Regular Expression - Advanced pattern matching:\n. = any char, * = 0+ times, + = 1+ times\n[0-9] = digit, [a-z] = letter, ^ = start, $ = end\nDisable for literal text search")

        
        # === File/Folder Selection ===
        location_label_frame = ttk.Frame(main_frame)
        location_label_frame.grid(row=2, column=0, columnspan=3, sticky=tk.W, pady=(0, 5))
        ttk.Label(location_label_frame, text="Search Location:", font=('Arial', 10, 'bold')).pack(side=tk.LEFT)
        
        location_frame = ttk.Frame(main_frame)
        location_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        location_frame.columnconfigure(0, weight=1)
        
        self.location_var = tk.StringVar()
        location_entry = ttk.Entry(location_frame, textvariable=self.location_var, font=('Arial', 10))
        location_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 5))
        
        ttk.Button(location_frame, text="Browse File...", command=self.browse_file).grid(
            row=0, column=1, padx=2)
        ttk.Button(location_frame, text="Browse Folder...", command=self.browse_folder).grid(
            row=0, column=2, padx=2)
        
        # === Options ===
        options_frame = ttk.LabelFrame(main_frame, text="Options", padding="10")
        options_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        options_frame.columnconfigure(0, weight=1)
        options_frame.columnconfigure(1, weight=1)
        
        # Left side options
        left_opts = ttk.Frame(options_frame)
        left_opts.grid(row=0, column=0, sticky=tk.NW, padx=(5, 20), pady=5)
        
        rec_frame = ttk.Frame(left_opts)
        rec_frame.grid(row=0, column=0, sticky=tk.W, pady=(0, 10))
        self.recursive_var = tk.BooleanVar(value=True)
        rec_check = ttk.Checkbutton(rec_frame, text="Recursive search", variable=self.recursive_var)
        rec_check.pack(side=tk.LEFT)
        rec_help = ttk.Label(rec_frame, text="?", font=('Arial', 9, 'bold'), 
                            foreground="#0066CC", cursor="hand2")
        rec_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(rec_help, "When enabled, search in all subdirectories.\nWhen disabled, search only the selected folder.")
        
        page_frame = ttk.Frame(left_opts)
        page_frame.grid(row=1, column=0, sticky=tk.W, pady=(0, 10))
        self.show_pages_var = tk.BooleanVar(value=True)
        page_check = ttk.Checkbutton(page_frame, text="Show page numbers", variable=self.show_pages_var)
        page_check.pack(side=tk.LEFT)
        page_help = ttk.Label(page_frame, text="?", font=('Arial', 9, 'bold'), 
                             foreground="#0066CC", cursor="hand2")
        page_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(page_help, "Display the page number where each match was found.\nUseful for finding exact locations in PDFs.")
        
        # Right side options
        right_opts = ttk.Frame(options_frame)
        right_opts.grid(row=0, column=1, sticky=tk.NW, padx=5, pady=5)
        
        range_label_frame = ttk.Frame(right_opts)
        range_label_frame.grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=(0, 8))
        ttk.Label(range_label_frame, text="Page range:").pack(side=tk.LEFT)
        range_help = ttk.Label(range_label_frame, text="?", font=('Arial', 9, 'bold'), 
                              foreground="#0066CC", cursor="hand2")
        range_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(range_help, "Limit search to specific pages.\nFormat: '1-5' (pages 1-5), '1,3,5' (pages 1,3,5)\nor combine: '1-3,5,7-9' (pages 1-3, 5, and 7-9)\nLeave empty to search all pages.")
        
        self.page_range_var = tk.StringVar()
        ttk.Entry(right_opts, textvariable=self.page_range_var, width=20).grid(
            row=0, column=2, padx=(5, 0), sticky=tk.W)
        
        pwd_label_frame = ttk.Frame(right_opts)
        pwd_label_frame.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(0, 8))
        ttk.Label(pwd_label_frame, text="Password:").pack(side=tk.LEFT)
        pwd_help = ttk.Label(pwd_label_frame, text="?", font=('Arial', 9, 'bold'), 
                            foreground="#0066CC", cursor="hand2")
        pwd_help.pack(side=tk.LEFT, padx=(3, 0))
        Tooltip(pwd_help, "Password for encrypted/protected PDF files.\nLeave empty if PDF is not password-protected.")
        
        self.password_var = tk.StringVar()
        ttk.Entry(right_opts, textvariable=self.password_var, width=20, show="*").grid(
            row=1, column=2, padx=(5, 0), sticky=tk.W)
        
        # === Search Button ===
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=10)
        
        self.search_btn = ttk.Button(button_frame, text="🔍 Search", command=self.start_search, 
                                     style='Accent.TButton')
        self.search_btn.grid(row=0, column=0, padx=5)
        
        self.stop_btn = ttk.Button(button_frame, text="⏹ Stop", command=self.stop_search, 
                                   state=tk.DISABLED)
        self.stop_btn.grid(row=0, column=1, padx=5)
        
        ttk.Button(button_frame, text="Clear Results", command=self.clear_results).grid(
            row=0, column=2, padx=5)
        
        export_btn = ttk.Button(button_frame, text="Export Results", command=self.export_results)
        export_btn.grid(row=0, column=3, padx=5)
        Tooltip(export_btn, "Save search results to a text file.\nYou can then view, share, or print the results.")
        
        # === Progress Bar ===
        self.progress_var = tk.StringVar(value="Ready")
        ttk.Label(main_frame, textvariable=self.progress_var).grid(
            row=6, column=0, columnspan=3, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(main_frame, mode='determinate')
        self.progress_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # === Results Area ===
        results_frame = ttk.LabelFrame(main_frame, text="Results", padding="5")
        results_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S))
        results_frame.columnconfigure(0, weight=1)
        results_frame.rowconfigure(0, weight=1)
        
        # Create Text widget with scrollbar
        self.results_text = scrolledtext.ScrolledText(results_frame, height=20, wrap=tk.WORD, 
                                                       font=('Consolas', 9))
        self.results_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configure tags for colored output
        self.results_text.tag_configure("filename", foreground="#0066CC", font=('Consolas', 9, 'bold'))
        self.results_text.tag_configure("page", foreground="#006600")
        self.results_text.tag_configure("match", foreground="#CC0000", background="#FFFF99")
        self.results_text.tag_configure("error", foreground="#CC0000")
        self.results_text.tag_configure("summary", foreground="#666666", font=('Consolas', 9, 'italic'))
    
    def browse_file(self):
        """Browse for a single PDF file"""
        filename = filedialog.askopenfilename(
            title="Select PDF File",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.location_var.set(filename)
            self.recursive_var.set(False)
    
    def browse_folder(self):
        """Browse for a folder"""
        folder = filedialog.askdirectory(title="Select Folder")
        if folder:
            self.location_var.set(folder)
            self.recursive_var.set(True)
    
    def start_search(self):
        """Start the search in a background thread"""
        pattern = self.pattern_var.get()
        location = self.location_var.get()
        
        if not pattern:
            messagebox.showwarning("Missing Pattern", "Please enter a search pattern.")
            return
        
        if not location:
            messagebox.showwarning("Missing Location", "Please select a file or folder to search.")
            return
        
        if not os.path.exists(location):
            messagebox.showerror("Invalid Location", "The selected file or folder does not exist.")
            return
        
        # Disable search button, enable stop button
        self.search_btn.config(state=tk.DISABLED)
        self.stop_btn.config(state=tk.NORMAL)
        self.progress_bar['value'] = 0
        
        # Clear previous results
        self.results_text.delete(1.0, tk.END)
        
        # Start search thread
        self.searcher.stop_flag = False
        self.search_thread = threading.Thread(target=self.perform_search, daemon=True)
        self.search_thread.start()
    
    def emit_file_result(self, pdf_file, results):
        """Callback to emit results for a single file"""
        self.results_queue.put(('file_result', (pdf_file, results)))
    
    def perform_search(self):
        """Perform the actual search (runs in background thread)"""
        try:
            pattern = self.pattern_var.get()
            location = self.location_var.get()
            
            # Escape pattern if not using regex
            if not self.regex_var.get():
                pattern = re.escape(pattern)
            
            # Prepare search options
            options = {
                'case_sensitive': self.case_var.get(),
                'page_range': self.page_range_var.get() or None,
                'password': self.password_var.get() or None
            }
            
            if os.path.isfile(location):
                # Search single file
                results = self.searcher.search_pdf(location, pattern, **options)
                if results:
                    self.emit_file_result(location, results)
            else:
                # Search directory
                self.searcher.search_directory(
                    location, pattern, 
                    recursive=self.recursive_var.get(),
                    result_callback=self.emit_file_result,
                    **options
                )
        
        except re.error as e:
            self.results_queue.put(('error', f"Invalid regex pattern: {e}"))
        except Exception as e:
            self.results_queue.put(('error', f"Search error: {e}"))
        finally:
            self.results_queue.put(('done', None))
    
    def stop_search(self):
        """Stop the current search"""
        self.searcher.stop_flag = True
        self.progress_var.set("Stopping...")
    
    def update_progress(self, filename, current_page, total_pages, progress):
        """Update progress bar (called from search thread)"""
        self.results_queue.put(('progress', (filename, current_page, total_pages, progress)))
    
    def check_queue(self):
        """Check for messages from the search thread"""
        try:
            while True:
                msg_type, data = self.results_queue.get_nowait()
                
                if msg_type == 'progress':
                    filename, current_page, total_pages, progress = data
                    basename = os.path.basename(filename)
                    self.progress_var.set(f"Searching {basename} - Page {current_page}/{total_pages}")
                    self.progress_bar['value'] = progress
                
                elif msg_type == 'file_result':
                    pdf_file, results = data
                    self.display_file_results(pdf_file, results)
                
                elif msg_type == 'error':
                    self.results_text.insert(tk.END, f"ERROR: {data}\n", "error")
                
                elif msg_type == 'done':
                    self.search_complete()
        
        except queue.Empty:
            pass
        
        # Schedule next check
        self.root.after(100, self.check_queue)
    
    def display_file_results(self, pdf_file, results):
        """Display search results for a single file (appends to existing results)"""
        # File header
        self.results_text.insert(tk.END, f"\n{'='*80}\n")
        self.results_text.insert(tk.END, f"File: {pdf_file}\n", "filename")
        self.results_text.insert(tk.END, f"{'='*80}\n\n")
        
        total_matches = 0
        
        for page_num, line, match_positions in results:
            total_matches += len(match_positions)
            
            # Show page number if enabled
            if self.show_pages_var.get() and page_num > 0:
                self.results_text.insert(tk.END, f"[Page {page_num}] ", "page")
            
            # Highlight matches in the line
            if match_positions:
                last_pos = 0
                for start, end in match_positions:
                    # Text before match
                    self.results_text.insert(tk.END, line[last_pos:start])
                    # Matched text
                    self.results_text.insert(tk.END, line[start:end], "match")
                    last_pos = end
                # Text after last match
                self.results_text.insert(tk.END, line[last_pos:] + "\n")
            else:
                # No match positions (error message)
                self.results_text.insert(tk.END, line + "\n", "error")
        
        # Summary for this file
        self.results_text.insert(tk.END, 
                                f"\nFound {total_matches} match(es) in this file\n\n", 
                                "summary")
        
        # Auto-scroll to the bottom to show latest results
        self.results_text.see(tk.END)
    
    def search_complete(self):
        """Called when search is complete"""
        self.progress_var.set("Search complete")
        self.progress_bar['value'] = 100
        self.search_btn.config(state=tk.NORMAL)
        self.stop_btn.config(state=tk.DISABLED)
    
    def clear_results(self):
        """Clear the results area"""
        self.results_text.delete(1.0, tk.END)
        self.progress_var.set("Ready")
        self.progress_bar['value'] = 0
    
    def export_results(self):
        """Export results to a text file"""
        content = self.results_text.get(1.0, tk.END)
        if not content.strip():
            messagebox.showinfo("No Results", "There are no results to export.")
            return
        
        filename = filedialog.asksaveasfilename(
            title="Export Results",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(content)
                messagebox.showinfo("Success", f"Results exported to {filename}")
            except Exception as e:
                messagebox.showerror("Export Error", f"Failed to export results: {e}")


def main():
    root = tk.Tk()
    
    # Set theme (try to use modern theme if available)
    try:
        root.tk.call("source", "azure.tcl")
        root.tk.call("set_theme", "light")
    except:
        pass
    
    app = PDFGrepGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
