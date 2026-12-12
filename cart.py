"""
cart.py — the FoodHub shopping cart and checkout screen (Tkinter edition).
"""

import tkinter as tk
from tkinter import messagebox

from auth import f, hover_button
from dashboard import header_bar, make_scrollable

class CartPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#FAF9F6")
        self.app = app
        self.db = app.db
        
        self.address_options = [
            "123 Main Street, Apt 4B",
            "456 Park Avenue, Suite 201",
            "789 Silicon Valley Rd, Block C",
            "321 Sunset Boulevard"
        ]
        self.promo_options = [
            "NONE",
            "FOODHUB10",
            "WELCOME50"
        ]

        self.address_var = tk.StringVar(value=self.address_options[0])
        self.promo_var = tk.StringVar(value=self.promo_options[0])
        self.tip_var = tk.IntVar(value=0)

        header_bar(self, app, "Your cart", "Review dishes and checkout securely", show_back=True)
        
        body = tk.Frame(self, bg="#FAF9F6")
        body.pack(fill="both", expand=True, padx=24, pady=16)

        left_wrap = tk.Frame(body, bg="#FAF9F6")
        left_wrap.pack(side="left", fill="both", expand=True, padx=(0, 16))
        self.canvas, self.items_list = make_scrollable(left_wrap)

        summary_card = tk.Frame(body, bg="#FFFFFF", highlightbackground="#F2EBE5", highlightthickness=1, padx=20, pady=20)
        summary_card.pack(side="right", fill="y", ipadx=20)

        tk.Label(summary_card, text="Order Summary", font=f(15, "bold"), fg="#1C1917", bg="#FFFFFF").pack(anchor="w", pady=(0, 12))

        tk.Label(summary_card, text="Delivery Address", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w", pady=(4, 2))
        addr_menu = tk.OptionMenu(summary_card, self.address_var, *self.address_options)
        addr_menu.configure(font=f(11), bg="#FFFFFF", fg="#1C1917", relief="flat", highlightthickness=1, highlightbackground="#E7DFD5", activebackground="#F5F0EA")
        addr_menu["menu"].configure(font=f(10), bg="#FFFFFF", fg="#1C1917")
        addr_menu.pack(fill="x", pady=(0, 10))

        tk.Label(summary_card, text="Promo Code", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w", pady=(4, 2))
        promo_row = tk.Frame(summary_card, bg="#FFFFFF")
        promo_row.pack(fill="x", pady=(0, 10))
        
        promo_menu = tk.OptionMenu(promo_row, self.promo_var, *self.promo_options)
        promo_menu.configure(font=f(11), bg="#FFFFFF", fg="#1C1917", relief="flat", highlightthickness=1, highlightbackground="#E7DFD5", activebackground="#F5F0EA")
        promo_menu["menu"].configure(font=f(10), bg="#FFFFFF", fg="#1C1917")
        promo_menu.pack(side="left", fill="x", expand=True)

        apply_btn = tk.Button(promo_row, text="Apply", command=self.refresh)
        hover_button(apply_btn, "#16A34A", "#15803D", "#166534", fg="#FFFFFF")
        apply_btn.configure(font=f(10, "bold"))
        apply_btn.pack(side="right", padx=(8, 0), ipadx=10, ipady=6)

        tk.Label(summary_card, text="Delivery Tip", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w", pady=(4, 2))
        tip_row = tk.Frame(summary_card, bg="#FFFFFF")
        tip_row.pack(fill="x", pady=(0, 14))
        for amt in (0, 20, 50, 100):
            tb = tk.Radiobutton(
                tip_row, text=f"₹{amt}" if amt > 0 else "None", 
                variable=self.tip_var, value=amt, command=self.refresh, 
                font=f(10), bg="#FFFFFF", fg="#1C1917", 
                selectcolor="#FFFFFF", activebackground="#FFFFFF", activeforeground="#EA580C", cursor="hand2"
            )
            tb.pack(side="left", padx=(0, 8))

        tk.Frame(summary_card, bg="#F2EBE5", height=1).pack(fill="x", pady=10)

        self.sub_lbl = tk.Label(summary_card, text="Subtotal: ₹0", font=f(11), fg="#57534E", bg="#FFFFFF")
        self.sub_lbl.pack(anchor="w", pady=2)
        self.disc_lbl = tk.Label(summary_card, text="Discount: ₹0", font=f(11), fg="#15803D", bg="#FFFFFF")
        self.disc_lbl.pack(anchor="w", pady=2)
        self.del_lbl = tk.Label(summary_card, text="Delivery Fee: ₹30", font=f(11), fg="#57534E", bg="#FFFFFF")
        self.del_lbl.pack(anchor="w", pady=2)
        self.tip_lbl = tk.Label(summary_card, text="Tip: ₹0", font=f(11), fg="#57534E", bg="#FFFFFF")
        self.tip_lbl.pack(anchor="w", pady=2)
        
        self.tot_lbl = tk.Label(summary_card, text="Total: ₹0", font=f(16, "bold"), fg="#EA580C", bg="#FFFFFF")
        self.tot_lbl.pack(anchor="w", pady=(10, 16))

        checkout_btn = tk.Button(summary_card, text="Place Order", command=self.place_order)
        hover_button(checkout_btn, "#EA580C", "#C2410C", "#9A3412")
        checkout_btn.pack(fill="x", ipady=12)

        self.refresh()

    def refresh(self):
        for child in self.items_list.winfo_children():
            child.destroy()

        if not self.app.current_user:
            return

        cart_items = self.db.get_cart(self.app.current_user["id"])
        if not cart_items:
            tk.Label(self.items_list, text="Your cart is empty — explore the menu and add some cravings!", font=f(13), fg="#57534E", bg="#FAF9F6", pady=60).pack(fill="x")
            self.sub_lbl.configure(text="Subtotal: ₹0")
            self.disc_lbl.configure(text="Discount: ₹0")
            self.del_lbl.configure(text="Delivery Fee: ₹0")
            self.tip_lbl.configure(text="Tip: ₹0")
            self.tot_lbl.configure(text="Total: ₹0")
            return

        for item in cart_items:
            card = tk.Frame(self.items_list, bg="#FFFFFF", highlightbackground="#F2EBE5", highlightthickness=1)
            card.pack(fill="x", padx=10, pady=6)
            
            inner = tk.Frame(card, bg="#FFFFFF")
            inner.pack(fill="x", padx=16, pady=12)

            info = tk.Frame(inner, bg="#FFFFFF")
            info.pack(side="left", fill="x", expand=True)
            veg = "🟢" if item["is_veg"] else "🔴"
            tk.Label(info, text=f"{veg}  {item['name']}", font=f(12, "bold"), fg="#1C1917", bg="#FFFFFF", anchor="w").pack(fill="x")
            tk.Label(info, text=f"₹{item['price']} each", font=f(10), fg="#57534E", bg="#FFFFFF", anchor="w").pack(fill="x", pady=(2, 0))

            ctrls = tk.Frame(inner, bg="#FFFFFF")
            ctrls.pack(side="right")

            minus = tk.Button(ctrls, text="−", command=lambda i=item: self.update_qty(i, -1))
            hover_button(minus, "#F5F0EA", "#E7DFD5", "#D7CFC7", fg="#1C1917")
            minus.pack(side="left", ipadx=8, ipady=2)

            tk.Label(ctrls, text=str(item["qty"]), font=f(12, "bold"), fg="#1C1917", bg="#FFFFFF", width=3).pack(side="left", padx=4)

            plus = tk.Button(ctrls, text="+", command=lambda i=item: self.update_qty(i, 1))
            hover_button(plus, "#EA580C", "#C2410C", "#9A3412")
            plus.pack(side="left", ipadx=8, ipady=2)

        subtotal = self.db.cart_subtotal(self.app.current_user["id"])
        from database import promo_discount, DELIVERY_FEE, FREE_DELIVERY_ABOVE
        selected_promo = self.promo_var.get()
        discount = promo_discount(subtotal, "" if selected_promo == "NONE" else selected_promo)
        delivery_fee = 0 if subtotal >= FREE_DELIVERY_ABOVE else DELIVERY_FEE
        tip = self.tip_var.get()
        total = max(subtotal - discount, 0) + delivery_fee + tip

        self.sub_lbl.configure(text=f"Subtotal: ₹{subtotal}")
        self.disc_lbl.configure(text=f"Discount: -₹{discount}" if discount > 0 else "Discount: ₹0")
        self.del_lbl.configure(text=f"Delivery Fee: ₹{delivery_fee}" + (" (FREE)" if delivery_fee == 0 else ""))
        self.tip_lbl.configure(text=f"Tip: ₹{tip}")
        self.tot_lbl.configure(text=f"Total: ₹{total}")

    def update_qty(self, item, delta):
        new_qty = item["qty"] + delta
        self.db.update_cart_qty(self.app.current_user["id"], item["item_id"], new_qty)
        self.refresh()

    def place_order(self):
        if not self.app.current_user:
            return
        addr = self.address_var.get().strip()
        selected_promo = self.promo_var.get()
        
        order_num, breakdown = self.db.place_order(
            self.app.current_user["id"],
            promo="" if selected_promo == "NONE" else selected_promo,
            tip=self.tip_var.get(),
            address=addr
        )
        if not order_num:
            messagebox.showinfo("Cart Empty", breakdown)
            return

        messagebox.showinfo("Order Placed!", f"Success! Order #{order_num} has been placed and is being prepared.")
        self.app.show_frame("OrdersPage")