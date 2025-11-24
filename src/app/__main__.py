"""
Entry point for running the Speed Limit App as a module.
Usage: python -m src.app.speed_limit_app
"""
import tkinter as tk
from .speed_limit_app import SpeedLimitApp

if __name__ == "__main__":
    root = tk.Tk()
    app = SpeedLimitApp(root)
    root.mainloop()
