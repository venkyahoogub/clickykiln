import tkinter as tk
from tkinter import ttk


class ScrollableNotebook(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.canvas = tk.Canvas(self, highlightthickness=0)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vertical = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal = ttk.Scrollbar(self, orient="horizontal", command=self.canvas.xview)
        horizontal.grid(row=1, column=0, sticky="ew")
        self.canvas.configure(xscrollcommand=horizontal.set, yscrollcommand=vertical.set)

        self.notebook = ttk.Notebook(self.canvas)
        self.window = self.canvas.create_window(0, 0, anchor="nw", window=self.notebook)
        self.canvas.bind("<Configure>", self._schedule_resize)
        self.notebook.bind("<Configure>", self._schedule_resize)
        self.notebook.bind("<<NotebookTabChanged>>", self._schedule_resize, add="+")
        self.bind("<Destroy>", self._on_destroy, add="+")
        self._resize_pending = False
        self._check_page_size()

    def _check_page_size(self):
        # A selected page can change its requested size without resizing the notebook.
        self._schedule_resize()
        self._check_id = self.after(250, self._check_page_size)

    def _on_destroy(self, event):
        if event.widget is self:
            self.after_cancel(self._check_id)
            if self._resize_pending:
                self.after_cancel(self._resize_id)

    def _schedule_resize(self, event=None):
        if not self._resize_pending:
            self._resize_pending = True
            self._resize_id = self.after_idle(self._resize)

    def _resize(self):
        self._resize_pending = False
        pages = [self.notebook.nametowidget(tab) for tab in self.notebook.tabs()]
        selected = self.notebook.select()
        if not selected:
            return

        # The notebook's requested size includes its largest page, even when hidden.
        chrome_height = max(0, self.notebook.winfo_reqheight() -
                            max(page.winfo_reqheight() for page in pages))
        page = self.notebook.nametowidget(selected)
        width = max(self.canvas.winfo_width(), self.notebook.winfo_reqwidth())
        height = max(self.canvas.winfo_height(), page.winfo_reqheight() + chrome_height)
        if (width, height) != (self.notebook.winfo_width(), self.notebook.winfo_height()):
            self.canvas.itemconfigure(self.window, width=width, height=height)
        self.canvas.configure(scrollregion=(0, 0, width, height))
