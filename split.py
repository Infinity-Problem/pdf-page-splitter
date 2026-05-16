#!/usr/bin/env python3
"""PDF Page Splitter — drop a multi-page PDF, pick an output folder, hit Run.
Each page is exported as <original-filename>-<page-number>.pdf"""

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    from tkinterdnd2 import TkinterDnD, DND_FILES
    HAS_DND = True
except ImportError:
    HAS_DND = False

from pypdf import PdfReader, PdfWriter


BG = "#0e0e10"
PANEL = "#17171a"
ACCENT = "#8b5cf6"
ACCENT_DIM = "#3a2a55"
FG = "#f4f4f5"
DIM = "#9ca3af"


class App:
    def __init__(self):
        self.root = TkinterDnD.Tk() if HAS_DND else tk.Tk()
        self.root.title("PDF Page Splitter")
        self.root.geometry("560x440")
        self.root.configure(bg=BG)
        self.root.minsize(420, 380)

        self.input_pdf = None
        self.output_dir = None
        self._build_ui()

        # macOS: handle PDFs dropped onto the dock icon or double-clicked from Finder
        try:
            self.root.createcommand("::tk::mac::OpenDocument", self.on_apple_open)
        except tk.TclError:
            pass

    def _build_ui(self):
        tk.Label(self.root, text="PDF Page Splitter",
                 bg=BG, fg=ACCENT,
                 font=("Helvetica", 22, "bold")).pack(pady=(20, 4))

        tk.Label(self.root,
                 text="Drop a PDF, pick an output folder, hit Run.",
                 bg=BG, fg=DIM, font=("Helvetica", 11)).pack(pady=(0, 18))

        # Drop zone
        self.drop_frame = tk.Frame(self.root, bg=PANEL, height=130,
                                    highlightthickness=2,
                                    highlightbackground=ACCENT_DIM,
                                    highlightcolor=ACCENT)
        self.drop_frame.pack(fill="x", padx=24, pady=(0, 14))
        self.drop_frame.pack_propagate(False)

        self.drop_label = tk.Label(self.drop_frame,
                                   text=("Drag a PDF here" if HAS_DND
                                         else "Click to browse for a PDF\n(install tkinterdnd2 for drag-drop)"),
                                   bg=PANEL, fg=DIM,
                                   font=("Helvetica", 13))
        self.drop_label.pack(expand=True)

        if HAS_DND:
            self.drop_frame.drop_target_register(DND_FILES)
            self.drop_frame.dnd_bind('<<Drop>>', self.on_drop)
        # always also clickable
        self.drop_frame.bind("<Button-1>", lambda e: self.browse_input())
        self.drop_label.bind("<Button-1>", lambda e: self.browse_input())

        # Output folder row
        out_row = tk.Frame(self.root, bg=BG)
        out_row.pack(fill="x", padx=24, pady=(0, 16))

        tk.Button(out_row, text="Browse Output Folder",
                  command=self.browse_output,
                  bg="#1f1f22", fg=FG,
                  activebackground="#2a2a30", activeforeground="white",
                  relief="flat", borderwidth=0, padx=14, pady=6,
                  highlightthickness=0,
                  font=("Helvetica", 11)).pack(side="left")

        self.out_label = tk.Label(out_row, text="(no folder selected)",
                                  bg=BG, fg=DIM,
                                  font=("Helvetica", 10),
                                  anchor="w", justify="left")
        self.out_label.pack(side="left", padx=(12, 0), fill="x", expand=True)

        # Run button
        self.run_btn = tk.Button(self.root, text="RUN",
                                  command=self.run,
                                  bg=ACCENT_DIM, fg="#666",
                                  activebackground=ACCENT_DIM,
                                  activeforeground="#666",
                                  relief="flat", borderwidth=0,
                                  pady=12, font=("Helvetica", 14, "bold"),
                                  highlightthickness=0,
                                  cursor="arrow",
                                  state="disabled")
        self.run_btn.pack(fill="x", padx=24, pady=(8, 14))

        # Status line
        self.status = tk.Label(self.root, text="",
                                bg=BG, fg=DIM,
                                font=("Helvetica", 10))
        self.status.pack(pady=(2, 0))

    def on_apple_open(self, *paths):
        # macOS sends one or more file paths when the user drops a file on the
        # dock icon or "Open With"s a PDF.
        for p in paths:
            if p.lower().endswith(".pdf") and Path(p).is_file():
                self.set_input(p)
                self.root.lift()
                self.root.focus_force()
                return

    def on_drop(self, event):
        # event.data is space-separated paths, possibly wrapped in {} when they contain spaces
        raw = event.data
        # Take the first path: handle either "{path with spaces}" or "path"
        if raw.startswith("{"):
            path = raw[1:raw.index("}")]
        else:
            path = raw.split()[0]
        if path.lower().endswith(".pdf") and Path(path).is_file():
            self.set_input(path)
        else:
            messagebox.showerror("Not a PDF", "Drop a single .pdf file.")

    def browse_input(self):
        path = filedialog.askopenfilename(
            title="Choose a PDF",
            filetypes=[("PDF files", "*.pdf")]
        )
        if path:
            self.set_input(path)

    def set_input(self, path):
        self.input_pdf = Path(path)
        try:
            n = len(PdfReader(str(self.input_pdf)).pages)
        except Exception as e:
            messagebox.showerror("Bad PDF", f"Couldn't read that file:\n{e}")
            self.input_pdf = None
            return
        self.drop_label.config(
            text=f"{self.input_pdf.name}\n({n} pages)",
            fg=FG
        )
        self.update_run_button()

    def browse_output(self):
        path = filedialog.askdirectory(title="Pick output folder")
        if path:
            self.output_dir = Path(path)
            self.out_label.config(text=str(self.output_dir), fg=ACCENT)
            self.update_run_button()

    def update_run_button(self):
        if self.input_pdf and self.output_dir:
            self.run_btn.config(state="normal", bg=ACCENT, fg="white",
                                activebackground="#a78bfa",
                                activeforeground="white",
                                cursor="hand2")
        else:
            self.run_btn.config(state="disabled", bg=ACCENT_DIM, fg="#666",
                                cursor="arrow")

    def run(self):
        if not (self.input_pdf and self.output_dir):
            return
        try:
            reader = PdfReader(str(self.input_pdf))
            stem = self.input_pdf.stem
            n = len(reader.pages)
            pad = max(2, len(str(n)))  # zero-pad page numbers (-01, -02, …, -10)
            for i, page in enumerate(reader.pages, start=1):
                writer = PdfWriter()
                writer.add_page(page)
                out_path = self.output_dir / f"{stem}-{str(i).zfill(pad)}.pdf"
                with open(out_path, "wb") as f:
                    writer.write(f)
                self.status.config(text=f"Wrote page {i}/{n}: {out_path.name}")
                self.root.update_idletasks()
            self.status.config(
                text=f"Done — wrote {n} files to {self.output_dir}",
                fg=ACCENT
            )
            messagebox.showinfo("Done",
                                f"Split {n} pages into:\n{self.output_dir}")
        except Exception as e:
            messagebox.showerror("Error", str(e))
            self.status.config(text=f"Error: {e}", fg="#ef4444")

    def go(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().go()
