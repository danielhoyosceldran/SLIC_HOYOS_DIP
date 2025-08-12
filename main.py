# main.py
import sys
import os

# Add the 'src' directory to the Python path
# This allows Python to find 'algorithms' and 'ui' as top-level packages
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), 'src')))

# Now you can import Interface
from ui.Interface import Interface
import tkinter as tk

if __name__ == "__main__":
    root = tk.Tk()
    app = Interface(root)
    root.mainloop()