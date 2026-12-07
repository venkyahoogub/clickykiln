import tkinter as tk
from tkinter import ttk
import unittest

from source.view.scrollable_notebook import ScrollableNotebook


class ScrollableNotebookTests(unittest.TestCase):
    def setUp(self):
        try:
            self.root = tk.Tk()
        except tk.TclError as exc:
            self.skipTest(f"Tk display unavailable: {exc}")
        self.root.geometry("320x200")
        self.scrollable = ScrollableNotebook(self.root)
        self.scrollable.pack(fill="both", expand=True)
        self.notebook = self.scrollable.notebook

    def tearDown(self):
        if hasattr(self, "root"):
            self.root.destroy()

    def test_scrolls_to_controls_and_tab_labels(self):
        page = ttk.Frame(self.notebook, width=900, height=700)
        self.notebook.add(page, text="First")
        button = ttk.Button(page, text="Bottom right")
        button.place(x=780, y=650)
        for index in range(10):
            self.notebook.add(ttk.Frame(self.notebook), text=f"Another tab {index}")
        self.root.update()

        self.assertLess(self.scrollable.canvas.xview()[1], 1)
        self.assertLess(self.scrollable.canvas.yview()[1], 1)
        self.scrollable.canvas.xview_moveto(1)
        self.scrollable.canvas.yview_moveto(1)
        self.root.update()
        self.assertEqual(self.scrollable.canvas.xview()[1], 1)
        self.assertEqual(self.scrollable.canvas.yview()[1], 1)
        self.assertLessEqual(button.winfo_rootx() + button.winfo_width(),
                             self.scrollable.canvas.winfo_rootx() + self.scrollable.canvas.winfo_width())
        self.assertLessEqual(button.winfo_rooty() + button.winfo_height(),
                             self.scrollable.canvas.winfo_rooty() + self.scrollable.canvas.winfo_height())

    def test_height_follows_selected_page_and_window(self):
        short = ttk.Frame(self.notebook, width=400, height=100)
        tall = ttk.Frame(self.notebook, width=400, height=800)
        self.notebook.add(short, text="Short")
        self.notebook.add(tall, text="Tall")
        self.root.update()
        short_height = self.notebook.winfo_height()
        self.assertEqual(self.scrollable.canvas.yview(), (0.0, 1.0))

        self.notebook.select(tall)
        self.root.update()
        self.assertGreater(self.notebook.winfo_height(), short_height)
        self.assertLess(self.scrollable.canvas.yview()[1], 1)
        self.notebook.select(short)
        self.root.update()
        self.assertEqual(self.scrollable.canvas.yview(), (0.0, 1.0))

        self.root.geometry("1200x900")
        self.root.update()
        self.assertEqual(self.scrollable.canvas.xview(), (0.0, 1.0))
        self.assertEqual(self.scrollable.canvas.yview(), (0.0, 1.0))

    def test_selected_page_can_grow_after_content_changes(self):
        page = ttk.Frame(self.notebook)
        self.notebook.add(page, text="Changing")
        self.notebook.add(ttk.Frame(self.notebook, height=1000), text="Tall")
        content = ttk.Frame(page, height=80)
        content.pack()
        self.root.update()
        content.configure(height=500)
        ready = tk.BooleanVar(value=False)
        self.root.after(350, lambda: ready.set(True))
        self.root.wait_variable(ready)
        self.assertGreaterEqual(self.notebook.winfo_height(), page.winfo_reqheight())
        self.assertLess(self.scrollable.canvas.yview()[1], 1)

if __name__ == "__main__":
    unittest.main()
