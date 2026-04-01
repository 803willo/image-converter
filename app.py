"""
app.py
Main application window and UI logic.
"""

import tkinter as tk
from tkinter import filedialog, ttk
from pathlib import Path
import threading

from file_utils import scan_folder_for_images
from converter import convert_image_to_pdf, merge_images_to_pdf, convert_image

class ImageToPDFApp(tk.Tk):
    def __init__(self, heic_supported=True):
        super().__init__()
        
        # Color palette
        self.BG = '#f5f5f7'
        self.SURFACE = '#ffffff'
        self.ACCENT = '#0071e3'
        self.TEXT = '#1d1d1f'
        self.SUBTEXT = '#6e6e73'
        self.BORDER = '#d2d2d7'
        
        # Window configuration
        self.title("Image Converter")
        self.geometry("680x680")
        self.configure(bg=self.BG)
        self.resizable(True, True)
        self.minsize(600, 620)
        
        # Variables
        self.file_entries = []  # list of {'path': Path, 'var': tk.BooleanVar, 'label': str}
        self.output_folder = None
        self.selected_index = None
        self.heic_supported = heic_supported
        
        # Fonts
        self.font_body = ('Helvetica Neue', 12)
        self.font_small = ('Helvetica Neue', 10)
        self.font_heading = ('Helvetica Neue', 14, 'bold')
        self.font_btn = ('Helvetica Neue', 12)
        
        # Setup TTK styles
        self._setup_styles()
        
        # Header
        header = tk.Frame(self, bg=self.BG, pady=14)
        header.pack(fill=tk.X)
        tk.Label(header, text="Image Converter", font=self.font_heading,
                 bg=self.BG, fg=self.TEXT).pack(side=tk.LEFT, padx=20)
        tk.Label(header, text="JPG · PNG · HEIC → PDF · JPG · PNG",
                 font=self.font_small, bg=self.BG, fg=self.SUBTEXT).pack(side=tk.LEFT, padx=6)
        
        # Top controls row
        frame_top = tk.Frame(self, bg=self.BG, pady=10)
        frame_top.pack(fill=tk.X, padx=16)
        
        self._make_btn(frame_top, "Select Folder", self.select_folder, 'select').pack(side=tk.LEFT, padx=(0,8))
        self._make_btn(frame_top, "Select Files", self.select_files, 'select').pack(side=tk.LEFT, padx=(0,16))
        
        tk.Label(frame_top, text="Output:", font=self.font_small,
                 bg=self.BG, fg=self.SUBTEXT).pack(side=tk.LEFT, padx=(0,4))
        self.format_var = tk.StringVar(value="PDF")
        cb_format = ttk.Combobox(frame_top, textvariable=self.format_var,
                                  values=["PDF", "JPG", "PNG"], state="readonly", width=6)
        cb_format.pack(side=tk.LEFT)
        cb_format.bind("<<ComboboxSelected>>", self.on_format_change)
        
        # Merge note label
        self.lbl_merge_note = tk.Label(self, text="", font=self.font_small,
                                        bg=self.BG, fg=self.SUBTEXT)
        self.lbl_merge_note.pack(padx=16, anchor='w')
        
        # File list
        frame_list = tk.Frame(self, bg=self.BG, bd=0)
        frame_list.pack(fill=tk.BOTH, expand=True, padx=16, pady=(4,0))
        
        scrollbar = tk.Scrollbar(frame_list, relief='flat', bd=0)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.canvas = tk.Canvas(frame_list, bg=self.SURFACE, yscrollcommand=scrollbar.set,
                                 highlightthickness=1, highlightbackground=self.BORDER)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.canvas.yview)
        
        self.inner_frame = tk.Frame(self.canvas, bg=self.SURFACE)
        self.canvas.create_window((0,0), window=self.inner_frame, anchor="nw")
        self.inner_frame.bind("<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        
        # Select all / deselect all + move buttons
        frame_actions = tk.Frame(self, bg=self.BG, pady=8)
        frame_actions.pack(fill=tk.X, padx=16)
        
        self._make_btn(frame_actions, "Select All", self.select_all, 'secondary').pack(side=tk.LEFT, padx=(0,4))
        self._make_btn(frame_actions, "Deselect All", self.deselect_all, 'secondary').pack(side=tk.LEFT, padx=(0,16))
        self._make_btn(frame_actions, "▲  Move Up", self.move_up, 'secondary').pack(side=tk.LEFT, padx=(0,4))
        self._make_btn(frame_actions, "▼  Move Down", self.move_down, 'secondary').pack(side=tk.LEFT)
        
        # Output folder row
        frame_output = tk.Frame(self, bg=self.BG, pady=4)
        frame_output.pack(fill=tk.X, padx=16)
        
        tk.Label(frame_output, text="Save to:", font=self.font_small,
                 bg=self.BG, fg=self.SUBTEXT).pack(side=tk.LEFT, padx=(0,6))
        self.lbl_output = tk.Label(frame_output, text="Not selected",
                                     font=self.font_small, bg=self.BG, fg=self.TEXT)
        self.lbl_output.pack(side=tk.LEFT)
        self._make_btn(frame_output, "Change", self.select_output_folder, 'secondary').pack(side=tk.RIGHT)
        
        # Conversion mode
        frame_mode = tk.Frame(self, bg=self.BG, pady=4)
        frame_mode.pack(fill=tk.X, padx=16)
        
        tk.Label(frame_mode, text="Mode:", font=self.font_small,
                 bg=self.BG, fg=self.SUBTEXT).pack(side=tk.LEFT, padx=(0,10))
        self.mode_var = tk.StringVar(value="individual")
        
        for text, val in [("Individual Files", "individual"), ("Merge to One PDF", "merge")]:
            rb = tk.Radiobutton(frame_mode, text=text, variable=self.mode_var, value=val,
                                 bg=self.BG, fg=self.TEXT, selectcolor=self.ACCENT,
                                 activebackground=self.BG, activeforeground=self.ACCENT,
                                 font=self.font_small, relief='flat', bd=0, cursor='hand2')
            rb.pack(side=tk.LEFT, padx=(0,12))
            if val == "merge":
                self.rb_merge = rb
        
        # Bottom bar
        frame_bottom = tk.Frame(self, bg=self.BG, pady=12)
        frame_bottom.pack(fill=tk.X, side=tk.BOTTOM)
        
        self._make_btn(frame_bottom, "Convert", self.start_conversion, 'convert').pack(side=tk.RIGHT, padx=16)
        
        self.status_var = tk.StringVar(value="Ready")
        self.status_label = tk.Label(frame_bottom, textvariable=self.status_var, font=self.font_small,
                                      bg=self.BG, fg=self.SUBTEXT)
        self.status_label.pack(side=tk.LEFT, padx=16)
        
        self.progress = ttk.Progressbar(self, mode='determinate', style='TProgressbar')
        self.progress.pack(fill=tk.X, padx=16, pady=(0,4), side=tk.BOTTOM)
        
        # Hotkeys
        self.bind('<Command-a>', lambda e: self.select_all())  # macOS
        self.bind('<Control-a>', lambda e: self.select_all())  # Windows
        self.bind('<Shift-Control-Return>', lambda e: self.start_conversion())  # Windows
        self.bind('<Shift-Command-Return>', lambda e: self.start_conversion())  # macOS
    
    def _setup_styles(self):
        """Configure TTK styles for light macOS-style theme."""
        style = ttk.Style(self)
        style.theme_use('default')
        
        # Combobox
        style.configure('TCombobox',
            fieldbackground=self.SURFACE,
            background=self.SURFACE,
            foreground=self.TEXT,
            selectbackground=self.ACCENT,
            selectforeground='white',
            bordercolor=self.BORDER,
            arrowcolor=self.SUBTEXT,
            padding=5
        )
        
        # Progressbar
        style.configure('TProgressbar',
            troughcolor=self.BORDER,
            background=self.ACCENT,
            bordercolor=self.BG,
            lightcolor=self.ACCENT,
            darkcolor=self.ACCENT,
            thickness=6
        )
        
        # Radiobutton
        style.configure('TRadiobutton',
            background=self.BG,
            foreground=self.TEXT,
            focuscolor=self.BG,
            font=('Helvetica Neue', 12)
        )
    
    def _make_btn(self, parent, text, command, style='primary'):
        """Create a styled button with consistent appearance."""
        if style == 'select':
            bg, fg = self.ACCENT, self.TEXT  # Black text for Select buttons
            active_bg, active_fg = '#0077ed', 'white'
            font = self.font_btn
            padx, pady = 12, 6
        elif style == 'convert':
            bg, fg = '#34c759', 'white'
            active_bg, active_fg = '#2db44a', 'white'
            font = ('Helvetica Neue', 13, 'bold')
            padx, pady = 18, 8
        elif style == 'primary':
            bg, fg = self.ACCENT, 'white'
            active_bg, active_fg = '#0077ed', 'white'
            font = self.font_btn
            padx, pady = 12, 6
        else:  # secondary
            bg, fg = '#e8e8ed', self.TEXT
            active_bg, active_fg = '#d2d2d7', self.TEXT
            font = self.font_btn
            padx, pady = 12, 6
        
        btn = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            font=font,
            relief='flat',
            bd=0,
            padx=padx,
            pady=pady,
            cursor='hand2',
            activebackground=active_bg,
            activeforeground=active_fg,
            takefocus=1
        )
        return btn
    
    def _set_status(self, message, state='normal'):
        """Set status message with color-coded state (normal, success, error)."""
        if state == 'success':
            color = '#34c759'
        elif state == 'error':
            color = '#ff3b30'
        else:
            color = self.SUBTEXT
        self.status_var.set(message)
        self.status_label.configure(fg=color)
    
    def on_format_change(self, event):
        fmt = self.format_var.get()
        if fmt == "PDF":
            self.rb_merge.config(state=tk.NORMAL)
            self.lbl_merge_note.config(text="")
        else:
            self.rb_merge.config(state=tk.DISABLED)
            self.lbl_merge_note.config(text="Merge only available for PDF output")
    
    def select_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            images = scan_folder_for_images(Path(folder), self.heic_supported)
            self.file_entries = [
                {'path': p, 'var': tk.BooleanVar(value=True), 'label': p.name + (" (HEIC not supported)" if not self.heic_supported and p.suffix.lower() in ['.heic', '.heif'] else "")}
                for p in images
            ]
            self.update_file_list()
            if not self.output_folder:
                self.output_folder = Path(folder)
                self.lbl_output.config(text=str(self.output_folder))
            self.update_status()
    
    def select_files(self):
        files = filedialog.askopenfilenames(
            filetypes=[("Image files", "*.jpg *.jpeg *.png *.heic *.heif *.bmp *.tiff *.webp")]
        )
        if files:
            new_files = [Path(f) for f in files]
            for f in new_files:
                if not any(e['path'] == f for e in self.file_entries):
                    label = f.name + (" (HEIC not supported)" if not self.heic_supported and f.suffix.lower() in ['.heic', '.heif'] else "")
                    self.file_entries.append({'path': f, 'var': tk.BooleanVar(value=True), 'label': label})
            self.update_file_list()
            self.update_status()
    
    def update_file_list(self):
        """Redraw file list with light theme styling."""
        # Clear inner_frame
        for widget in self.inner_frame.winfo_children():
            widget.destroy()
        for i, entry in enumerate(self.file_entries):
            is_selected = (self.selected_index == i)
            row_bg = '#e8f0fe' if is_selected else self.SURFACE
            
            frame_row = tk.Frame(self.inner_frame, bg=row_bg, pady=5)
            frame_row.pack(fill=tk.X)
            
            cb = tk.Checkbutton(frame_row, variable=entry['var'], command=self.update_status,
                                 bg=row_bg, activebackground=row_bg,
                                 selectcolor=self.ACCENT, relief='flat', bd=0, cursor='hand2')
            cb.pack(side=tk.LEFT, padx=(10, 4))
            
            text_color = self.TEXT if is_selected else '#666666'
            lbl = tk.Label(frame_row, text=entry['label'], font=self.font_body,
                            bg=row_bg, fg=text_color)
            lbl.pack(side=tk.LEFT, padx=(0, 10))
            lbl.bind("<Button-1>", lambda e, idx=i: self.select_row(idx))
            frame_row.bind("<Button-1>", lambda e, idx=i: (self.select_row(idx), self.canvas.focus_set()))
            
            # Enter key binding to toggle checkbox
            def toggle_entry(ent):
                ent['var'].set(not ent['var'].get())
                self.update_status()
            
            cb.bind('<Return>', lambda e, ent=entry: toggle_entry(ent))
            frame_row.bind('<Return>', lambda e, ent=entry: toggle_entry(ent))
    
    def select_row(self, idx):
        self.selected_index = idx
        self.update_file_list()
    
    def select_all(self):
        for entry in self.file_entries:
            entry['var'].set(True)
        self.update_status()
    
    def deselect_all(self):
        for entry in self.file_entries:
            entry['var'].set(False)
        self.update_status()
    
    def update_status(self):
        total = len(self.file_entries)
        selected = sum(1 for e in self.file_entries if e['var'].get())
        self._set_status(f"{selected} of {total} files selected")
    
    def move_up(self):
        if self.selected_index is not None and self.selected_index > 0:
            i = self.selected_index
            self.file_entries[i], self.file_entries[i-1] = self.file_entries[i-1], self.file_entries[i]
            self.selected_index = i-1
            self.update_file_list()
    
    def move_down(self):
        if self.selected_index is not None and self.selected_index < len(self.file_entries) - 1:
            i = self.selected_index
            self.file_entries[i], self.file_entries[i+1] = self.file_entries[i+1], self.file_entries[i]
            self.selected_index = i+1
            self.update_file_list()
    
    def select_output_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.output_folder = Path(folder)
            self.lbl_output.config(text=str(self.output_folder))
    
    def start_conversion(self):
        selected_files = [e['path'] for e in self.file_entries if e['var'].get()]
        if not selected_files:
            self._set_status("No files selected", 'error')
            return
        if not self.output_folder:
            self._set_status("No output folder selected", 'error')
            return
        mode = self.mode_var.get()
        fmt = self.format_var.get()
        if mode == "merge" and fmt != "PDF":
            self._set_status("Merge only available for PDF", 'error')
            return
        # Run in thread to avoid freezing UI
        thread = threading.Thread(target=self.convert, args=(selected_files, mode, fmt))
        thread.start()
    
    def convert(self, selected_files, mode, fmt):
        try:
            self._set_status("Converting...")
            self.progress['value'] = 0
            if mode == "individual":
                total = len(selected_files)
                success_count = 0
                errors = []
                for i, img_path in enumerate(selected_files):
                    ext = ".pdf" if fmt == "PDF" else (".jpg" if fmt == "JPG" else ".png")
                    output_path = self.output_folder / (img_path.stem + ext)
                    if fmt == "PDF":
                        success, error = convert_image_to_pdf(img_path, output_path, self.heic_supported)
                    else:
                        success, error = convert_image(img_path, output_path, fmt, self.heic_supported)
                    if success:
                        success_count += 1
                    else:
                        errors.append(error)
                    self.progress['value'] = (i + 1) / total * 100
                self.progress['value'] = 100
                if errors:
                    self._set_status(f"Converted {success_count} files. Errors: {'; '.join(errors)}", 'error')
                else:
                    self._set_status(f"Successfully converted {success_count} files", 'success')
            else:  # merge
                output_path = filedialog.asksaveasfilename(
                    defaultextension=".pdf",
                    filetypes=[("PDF files", "*.pdf")]
                )
                if not output_path:
                    self._set_status("Conversion cancelled", 'normal')
                    return
                success, error, skipped = merge_images_to_pdf(selected_files, Path(output_path), self.heic_supported)
                if success:
                    msg = f"Successfully merged to PDF"
                    if skipped:
                        msg += f" ({len(skipped)} files skipped)"
                    self._set_status(msg, 'success')
                else:
                    self._set_status(f"Failed: {error}", 'error')
                self.progress['value'] = 100
        except Exception as e:
            self.after(0, lambda: self._set_status(f"Error: {str(e)}", 'error'))