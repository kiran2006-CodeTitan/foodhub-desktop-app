"""
dashboard.py — the FoodHub menu dashboard + order history (Tkinter edition).
"""

import os
import tkinter as tk
from tkinter import messagebox

FONT = "Segoe UI"

try:
    from PIL import Image, ImageOps, ImageTk
except ImportError:
    Image = ImageOps = ImageTk = None

def f(size, weight="normal"):
    return (FONT, size, weight)

def hover_button(btn, normal, hover, active, fg="#1C1917"):
    btn.configure(
        bg=normal, fg=fg, activebackground=active, activeforeground=fg,
        relief="flat", bd=0, cursor="hand2", font=f(11, "bold"),
    )
    btn.bind("<Enter>", lambda _e: btn.configure(bg=hover))
    btn.bind("<Leave>", lambda _e: btn.configure(bg=normal))

def bind_mousewheel(widget, canvas):
    widget.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", lambda ev: canvas.yview_scroll(-1 * (ev.delta // 120), "units")))
    widget.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"))

def make_scrollable(parent):
    canvas = tk.Canvas(parent, bg="#FAF9F6", highlightthickness=0, bd=0)
    scrollbar = tk.Scrollbar(parent, orient="vertical", command=canvas.yview, troughcolor="#FAF9F6", bd=0, activebackground="#FCA5A5")
    inner = tk.Frame(canvas, bg="#FAF9F6")
    
    inner.grid_columnconfigure(0, weight=1)
    inner.grid_columnconfigure(1, weight=1)
    inner.grid_columnconfigure(2, weight=1)

    inner.bind("<Configure>", lambda _e: canvas.configure(scrollregion=canvas.bbox("all")))
    window = canvas.create_window((0, 0), window=inner, anchor="nw", tags="inner")
    canvas.bind("<Configure>", lambda e: canvas.itemconfigure(window, width=e.width))
    canvas.configure(yscrollcommand=scrollbar.set)
    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")
    bind_mousewheel(canvas, canvas)
    return canvas, inner

def header_bar(parent, app, title, subtitle, show_back=False):
    bar = tk.Frame(parent, bg="#EA580C")
    bar.pack(fill="x")
    inner = tk.Frame(bar, bg="#EA580C")
    inner.pack(fill="x", padx=24, pady=14)

    if show_back:
        back = tk.Button(inner, text="← Menu", command=lambda: app.show_frame("DashboardPage"))
        hover_button(back, "#C2410C", "#9A3412", "#7C2D12", fg="#FFFFFF")
        back.pack(side="left", ipadx=10, ipady=5, padx=(0, 14))

    logo_path = os.path.join(app.images_dir, "logo.png")
    if Image is not None and os.path.exists(logo_path):
        try:
            img = Image.open(logo_path)
            logo_photo = ImageTk.PhotoImage(ImageOps.fit(img, (40, 40)))
            bar.logo_photo = logo_photo 
            logo_lbl = tk.Label(inner, image=logo_photo, bg="#EA580C")
            logo_lbl.pack(side="left", padx=(0, 12))
        except Exception:
            pass

    titles = tk.Frame(inner, bg="#EA580C")
    titles.pack(side="left")
    tk.Label(titles, text=title, font=f(19, "bold"), fg="#FFFFFF", bg="#EA580C").pack(anchor="w")
    tk.Label(titles, text=subtitle, font=f(10), fg="#FFEDD5", bg="#EA580C").pack(anchor="w")

    right = tk.Frame(inner, bg="#EA580C")
    right.pack(side="right")
    return right

def user_actions(parent, app):
    parent.cart_btn = tk.Button(parent, text="Cart (0)", command=lambda: app.show_frame("CartPage"))
    hover_button(parent.cart_btn, "#FACC15", "#EAB308", "#CA8A04", fg="#1C1917")
    parent.cart_btn.pack(side="left", ipadx=12, ipady=6, padx=(0, 8))

    orders_btn = tk.Button(parent, text="My orders", command=lambda: app.show_frame("OrdersPage"))
    hover_button(orders_btn, "#FACC15", "#EAB308", "#CA8A04", fg="#1C1917")
    orders_btn.pack(side="left", ipadx=12, ipady=6, padx=(0, 8))

    logout_btn = tk.Button(
        parent, text="Logout",
        command=lambda: (setattr(app, "current_user", None), app.show_frame("AuthPage")),
    )
    hover_button(logout_btn, "#DC2626", "#B91C1C", "#991B1B", fg="#FFFFFF")
    logout_btn.pack(side="left", ipadx=12, ipady=6)

class DashboardPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#FAF9F6")
        self.app = app
        self.db = app.db
        self.photos = {}
        self.filter_diet = "all"
        self.bg_raw_img = None
        self.bg_photo = None

        # Main background canvas for background pattern image
        self.bg_canvas = tk.Canvas(self, bg="#FAF9F6", highlightthickness=0, bd=0)
        self.bg_canvas.pack(fill="both", expand=True)

        doodles_path = os.path.join(app.images_dir, "doodles_pattern.png")
        if Image is not None and os.path.exists(doodles_path):
            try:
                self.bg_raw_img = Image.open(doodles_path)
            except Exception:
                self.bg_raw_img = None

        # Container frame inside canvas
        self.main_container = tk.Frame(self.bg_canvas, bg="#FAF9F6")
        self.canvas_window = self.bg_canvas.create_window(0, 0, window=self.main_container, anchor="nw")
        self.bg_canvas.bind("<Configure>", self._on_resize)

        # Build UI inside main_container
        right = header_bar(self.main_container, app, "FoodHub", "Fresh food, fast delivery")
        user_actions(right, app)

        self.greeting = tk.Label(self.main_container, text="", font=f(14, "bold"), fg="#1C1917", bg="#FAF9F6", anchor="w")
        self.greeting.pack(fill="x", padx=24, pady=(12, 0))

        ribbon = tk.Frame(self.main_container, bg="#FAF9F6")
        ribbon.pack(fill="x", padx=24, pady=(6, 4))
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_a: self.rebuild_grid())
        
        self.search_entry = tk.Entry(ribbon, textvariable=self.search_var, font=f(12),
                                     relief="flat", highlightthickness=2,
                                     highlightbackground="#E7DFD5", highlightcolor="#EA580C",
                                     insertbackground="#1C1917", bg="#FFFFFF", fg="#1C1917")
        self.search_entry.pack(side="left", fill="x", expand=True, ipady=8)
        
        self.placeholder_text = "Search dishes..."
        self.search_entry.insert(0, self.placeholder_text)
        self.search_entry.configure(fg="#9CA3AF")
        self.search_entry.bind("<FocusIn>", self._clear_placeholder)
        self.search_entry.bind("<FocusOut>", self._add_placeholder)

        self.diet_buttons = {}
        for key, label in (("all", "All"), ("veg", "Veg"), ("nonveg", "Non-veg")):
            btn = tk.Button(ribbon, text=label, command=lambda k=key: self.set_diet(k))
            btn.pack(side="left", padx=(8, 0), ipadx=12, ipady=7)
            self.diet_buttons[key] = btn

        content_frame = tk.Frame(self.main_container, bg="#FAF9F6")
        content_frame.pack(fill="both", expand=True, padx=16)
        self.canvas, self.grid_container = make_scrollable(content_frame)

        self.set_diet("all")
        self.refresh()

    def _on_resize(self, event):
        w, h = event.width, event.height
        self.bg_canvas.coords(self.canvas_window, 0, 0)
        self.bg_canvas.itemconfigure(self.canvas_window, width=w, height=h)

        if self.bg_raw_img and Image is not None and w > 10 and h > 10:
            resized = self.bg_raw_img.resize((w, h), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(resized)
            self.bg_canvas.delete("bg_img")
            self.bg_canvas.create_image(0, 0, image=self.bg_photo, anchor="nw", tags="bg_img")
            self.bg_canvas.tag_lower("bg_img")

    def _clear_placeholder(self, event):
        if self.search_entry.get() == self.placeholder_text:
            self.search_entry.delete(0, tk.END)
            self.search_entry.configure(fg="#1C1917")

    def _add_placeholder(self, event):
        if not self.search_entry.get().strip():
            self.search_entry.insert(0, self.placeholder_text)
            self.search_entry.configure(fg="#9CA3AF")

    def set_diet(self, key):
        self.filter_diet = key
        for k, btn in self.diet_buttons.items():
            active = k == key
            if active:
                btn.configure(
                    bg="#1C1917", fg="#FFFFFF",
                    activebackground="#292524", activeforeground="#FFFFFF",
                    font=f(11, "bold"), relief="flat", bd=0
                )
            else:
                btn.configure(
                    bg="#E7DFD5", fg="#1C1917",
                    activebackground="#D7CFC7", activeforeground="#1C1917",
                    font=f(11, "normal"), relief="flat", bd=0
                )
        self.rebuild_grid()

    def refresh(self):
        self.greeting.configure(text="What are we cooking today, Foodie?")
        self.rebuild_grid()
        self.refresh_cart_badge()

    def refresh_cart_badge(self):
        if self.app.current_user:
            count = sum(r["qty"] for r in self.db.get_cart(self.app.current_user["id"]))
            if hasattr(self, "cart_btn"):
                self.cart_btn.configure(text=f"Cart ({count})")

    def dish_image(self, filename, size=(300, 160)):
        path = os.path.join(self.app.images_dir, filename)
        key = (filename, size)
        if key in self.photos:
            return self.photos[key]
        if Image is None or not os.path.exists(path):
            return None
        photo = ImageTk.PhotoImage(ImageOps.fit(Image.open(path), size))
        self.photos[key] = photo
        return photo

    def rebuild_grid(self):
        if not self.grid_container:
            return
        for child in self.grid_container.winfo_children():
            child.destroy()
            
        search_val = self.search_var.get().strip().lower()
        if search_val == self.placeholder_text.lower():
            search_val = ""
            
        dishes = self.db.get_menu_items(search_val)
        if self.filter_diet == "veg":
            dishes = [d for d in dishes if d["is_veg"]]
        elif self.filter_diet == "nonveg":
            dishes = [d for d in dishes if not d["is_veg"]]

        if not dishes:
            tk.Label(self.grid_container, text="No dishes match that — try another search.", font=f(13), fg="#57534E", bg="#FAF9F6", pady=60).grid(row=0, column=0, columnspan=3)
            return

        for index, dish in enumerate(dishes):
            self.build_card(dish, index)

    def build_card(self, dish, index):
        card = tk.Frame(self.grid_container, bg="#FFFFFF", highlightbackground="#F2EBE5", highlightthickness=1, bd=0)
        card.grid(row=index // 3, column=index % 3, padx=10, pady=10, sticky="nsew")

        card.bind("<Enter>", lambda _e: card.configure(highlightbackground="#FED7AA", bg="#FFFBF7"))
        card.bind("<Leave>", lambda _e: card.configure(highlightbackground="#F2EBE5", bg="#FFFFFF"))

        photo = self.dish_image(dish["image"], size=(300, 160))
        if photo:
            tk.Label(card, image=photo, bg="#FFFFFF").pack(fill="x")
        else:
            tk.Label(card, text="🍽", font=(FONT, 40), bg="#FFF7ED", fg="#EA580C").pack(fill="x", pady=30)

        body = tk.Frame(card, bg="#FFFFFF")
        body.pack(fill="both", expand=True, padx=14, pady=(8, 14))
        
        veg_symbol = "🟢" if dish["is_veg"] else "🔴"
        
        tk.Label(body, text=f"{veg_symbol}  {dish['name']}", font=f(12, "bold"), fg="#1C1917", bg="#FFFFFF", anchor="w").pack(fill="x")
        tk.Label(body, text=dish["description"], font=f(9), fg="#57534E", bg="#FFFFFF", anchor="w", justify="left").pack(fill="x", pady=(3, 6))
        
        foot = tk.Frame(body, bg="#FFFFFF")
        foot.pack(fill="x", side="bottom")
        
        tk.Label(foot, text=f"₹{dish['price']}", font=f(15, "bold"), fg="#EA580C", bg="#FFFFFF").pack(side="left")
        if dish.get("tag"):
            tk.Label(foot, text=dish["tag"], font=f(8, "bold"), fg="#FFEDD5", bg="#7C2D12", padx=6, pady=2).pack(side="left", padx=8)

        add = tk.Button(foot, text="Add to cart", command=lambda: self.add_to_cart(dish))
        hover_button(add, "#EA580C", "#C2410C", "#9A3412", fg="#FFFFFF")
        add.pack(side="right", ipadx=12, ipady=5)

    def add_to_cart(self, dish):
        if not self.app.current_user:
            messagebox.showinfo("Sign in first", "Please sign in to start ordering.")
            self.app.show_frame("AuthPage")
            return
        self.db.add_to_cart(self.app.current_user["id"], dish["id"], 1)
        self.refresh_cart_badge()
        messagebox.showinfo("Added to cart", f"✓ {dish['name']} added to your cart!")

class OrdersPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#FAF9F6")
        self.app = app
        self.db = app.db
        right = header_bar(self, app, "Your orders", "Track every meal from kitchen to doorstep", show_back=True)
        self.total_label = tk.Label(right, text="", font=f(12, "bold"), fg="#FFEDD5", bg="#EA580C")
        self.total_label.pack(side="left", padx=12)
        
        content_frame = tk.Frame(self, bg="#FAF9F6")
        content_frame.pack(fill="both", expand=True)
        self.canvas, self.list = make_scrollable(content_frame)
        self.refresh()

    def refresh(self):
        for child in self.list.winfo_children():
            child.destroy()
        if not self.app.current_user:
            return
        orders = self.db.get_orders(self.app.current_user["id"])
        spent = sum(o["total"] for o in orders)
        self.total_label.configure(text=f"{len(orders)} orders · ₹{spent} spent")

        if not orders:
            tk.Label(self.list, text="No orders yet — your first delicious order is one tap away!", font=f(12), fg="#57534E", bg="#FAF9F6", pady=60).pack(fill="x")
            return

        for order in orders:
            card = tk.Frame(self.list, bg="#FFFFFF", highlightbackground="#F2EBE5", highlightthickness=1)
            card.pack(fill="x", padx=24, pady=10)
            head = tk.Frame(card, bg="#FFFFFF")
            head.pack(fill="x", padx=16, pady=(12, 4))
            tk.Label(head, text=f"{order['order_number']}  ·  {order['created_at'][:19]}", font=f(12, "bold"), fg="#1C1917", bg="#FFFFFF").pack(side="left")
            tk.Label(head, text=f"₹{order['total']}", font=f(13, "bold"), fg="#EA580C", bg="#FFFFFF").pack(side="right")
            summary = ", ".join(f"{i['qty']}× {i['name']}" for i in order["items"])
            tk.Label(card, text=summary, font=f(10), fg="#57534E", bg="#FFFFFF", wraplength=760, justify="left").pack(fill="x", padx=16)
            foot = tk.Frame(card, bg="#FFFFFF")
            foot.pack(fill="x", padx=16, pady=(4, 12))
            tk.Label(foot, text=f"Status: {order['status']}", font=f(10, "bold"), fg="#15803D", bg="#FFFFFF").pack(side="left")
            again = tk.Button(foot, text="Reorder", command=lambda o=order: self.reorder(o))
            hover_button(again, "#FFF7ED", "#FFEDD5", "#FED7AA", fg="#EA580C")
            again.pack(side="right", ipadx=12, ipady=4)

    def reorder(self, order):
        if not self.app.current_user:
            return
        for item in order["items"]:
            self.db.add_to_cart(self.app.current_user["id"], item["item_id"], item["qty"])
        self.app.show_frame("DashboardPage")
        messagebox.showinfo("Reordered", "Items added back to your cart!")