"""
main.py — FoodHub, an online food delivery system (Tkinter + MySQL edition).
"""

import os
import sys
import tkinter as tk

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from auth import AuthPage
from cart import CartPage
from dashboard import DashboardPage, OrdersPage
from database import Database

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGES_DIR = os.path.join(BASE_DIR, "images")

class FoodHubApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("FoodHub — Fresh Food, Fast Delivery")
        self.geometry("1120x720")
        self.minsize(960, 640)
        self.configure(bg="#FAF9F6")

        self.images_dir = IMAGES_DIR
        self.db = Database()
        self.current_user = None

        container = tk.Frame(self, bg="#FAF9F6")
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        for page_class in (AuthPage, DashboardPage, CartPage, OrdersPage):
            frame = page_class(container, self)
            self.frames[page_class.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("AuthPage")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def show_frame(self, name):
        frame = self.frames[name]
        if hasattr(frame, "refresh"):
            frame.refresh()
        frame.tkraise()

    def on_auth_success(self, user):
        self.current_user = user
        self.show_frame("DashboardPage")

    def on_close(self):
        self.db.close()
        self.destroy()

if __name__ == "__main__":
    FoodHubApp().mainloop()