"""
auth.py — Authentication page (Login & Register) for FoodHub (Tkinter edition).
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

class AuthPage(tk.Frame):
    def __init__(self, parent, app):
        super().__init__(parent, bg="#FAF9F6")
        self.app = app
        self.db = app.db
        self.is_register = False
        self.photos = {}
        self.bg_raw_img = None
        self.bg_photo = None

        # Full window background canvas for doodles pattern
        self.canvas = tk.Canvas(self, bg="#FAF9F6", highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        # Load food_doodles.png background safely
        doodles_path = os.path.join(app.images_dir, "food_doodles.png")
        if Image is not None and os.path.exists(doodles_path):
            try:
                self.bg_raw_img = Image.open(doodles_path)
            except Exception:
                self.bg_raw_img = None

        # Main split container floating over canvas
        self.main_container = tk.Frame(self.canvas, bg="#FAF9F6", highlightbackground="#E7DFD5", highlightthickness=1)
        self.canvas_window = self.canvas.create_window(0, 0, window=self.main_container, anchor="center")

        self.canvas.bind("<Configure>", self._on_resize)

        # ---------------------------------------------------------
        # LEFT PANEL (Orange Brand Side: Website Name on Top, Logo in Center)
        # ---------------------------------------------------------
        left_panel = tk.Frame(self.main_container, bg="#EA580C")
        left_panel.pack(side="left", fill="both", expand=True)

        left_inner = tk.Frame(left_panel, bg="#EA580C")
        left_inner.pack(anchor="center", expand=True, padx=40, pady=40)

        # 1. Website Name on Top (Increased Font Size)
        tk.Label(left_inner, text="FoodHub", font=f(38, "bold"), fg="#FFFFFF", bg="#EA580C", justify="center").pack(pady=(0, 16))

        # 2. Expanded Logo in the Center
        logo_path = os.path.join(app.images_dir, "logo.png")
        if Image is not None and os.path.exists(logo_path):
            try:
                img = Image.open(logo_path)
                hero_photo = ImageTk.PhotoImage(ImageOps.fit(img, (260, 200)))
                self.photos["hero"] = hero_photo
                tk.Label(left_inner, image=hero_photo, bg="#EA580C").pack(pady=(0, 16))
            except Exception:
                pass

        # 3. Tagline below Logo
        tk.Label(left_inner, text="Order & Eat Delicious Food", font=f(18, "bold"), fg="#FFEDD5", bg="#EA580C", justify="center").pack(pady=(0, 10))
        tk.Label(left_inner, text="Fresh meals delivered hot and fast to your doorstep.\nSatisfy your cravings with just one click.", font=f(11), fg="#FFF7ED", bg="#EA580C", justify="center").pack()

        # ---------------------------------------------------------
        # RIGHT PANEL (White Form Card Side)
        # ---------------------------------------------------------
        right_panel = tk.Frame(self.main_container, bg="#FFFFFF")
        right_panel.pack(side="right", fill="both", expand=True)

        right_inner = tk.Frame(right_panel, bg="#FFFFFF")
        right_inner.pack(anchor="center", expand=True, padx=50, pady=40)

        tk.Label(right_inner, text="Welcome User", font=f(22, "bold"), fg="#1C1917", bg="#FFFFFF").pack(anchor="w", pady=(0, 16))

        # Mode Tabs (Sign in / Create account)
        self.mode_btn_frame = tk.Frame(right_inner, bg="#FFFFFF")
        self.mode_btn_frame.pack(anchor="w", pady=(0, 16))

        self.signin_tab_btn = tk.Button(self.mode_btn_frame, text="Sign in", command=lambda: self.switch_mode(False))
        hover_button(self.signin_tab_btn, "#EA580C", "#C2410C", "#9A3412", fg="#FFFFFF")
        self.signin_tab_btn.pack(side="left", ipadx=14, ipady=6, padx=(0, 10))

        self.register_tab_btn = tk.Button(self.mode_btn_frame, text="Create account", command=lambda: self.switch_mode(True))
        hover_button(self.register_tab_btn, "#F5F5F4", "#E7E5E4", "#D7D3D0", fg="#1C1917")
        self.register_tab_btn.pack(side="left", ipadx=14, ipady=6)

        # Form Inputs Frame
        form_frame = tk.Frame(right_inner, bg="#FFFFFF")
        form_frame.pack(fill="x", anchor="w")

        # Name field (only for registration)
        self.name_frame = tk.Frame(form_frame, bg="#FFFFFF")
        tk.Label(self.name_frame, text="Full Name", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w")
        self.name_entry = tk.Entry(self.name_frame, font=f(11), relief="flat", highlightthickness=2, highlightbackground="#E7DFD5", highlightcolor="#EA580C", bg="#FAF9F6", fg="#1C1917")
        self.name_entry.pack(fill="x", ipady=8, pady=(4, 12))

        # Email field
        tk.Label(form_frame, text="Email Id", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w")
        self.email_entry = tk.Entry(form_frame, font=f(11), relief="flat", highlightthickness=2, highlightbackground="#E7DFD5", highlightcolor="#EA580C", bg="#FAF9F6", fg="#1C1917")
        self.email_entry.pack(fill="x", ipady=8, pady=(4, 12))

        # Password field
        tk.Label(form_frame, text="Password", font=f(10, "bold"), fg="#57534E", bg="#FFFFFF").pack(anchor="w")
        self.password_entry = tk.Entry(form_frame, font=f(11), show="•", relief="flat", highlightthickness=2, highlightbackground="#E7DFD5", highlightcolor="#EA580C", bg="#FAF9F6", fg="#1C1917")
        self.password_entry.pack(fill="x", ipady=8, pady=(4, 6))

        # Options Row (Remember Me)
        opt_row = tk.Frame(form_frame, bg="#FFFFFF")
        opt_row.pack(fill="x", pady=(4, 16))
        
        show_pw_var = tk.BooleanVar(value=False)
        def toggle_password():
            if show_pw_var.get():
                self.password_entry.configure(show="")
            else:
                self.password_entry.configure(show="•")
        tk.Checkbutton(opt_row, text="Remember Me", variable=show_pw_var, command=toggle_password, bg="#FFFFFF", activebackground="#FFFFFF", font=f(9), fg="#57534E", selectcolor="#FFFFFF").pack(side="left")

        # Login Action Button
        self.action_btn = tk.Button(form_frame, text="Login", command=self.submit)
        hover_button(self.action_btn, "#EA580C", "#C2410C", "#9A3412", fg="#FFFFFF")
        self.action_btn.pack(fill="x", ipady=10, pady=(0, 10))

        # Activate Demo Account Button
        demo_btn = tk.Button(form_frame, text="Activate Demo Account", command=self.fill_demo_account)
        hover_button(demo_btn, "#FFF7ED", "#FFEDD5", "#FED7AA", fg="#EA580C")
        demo_btn.pack(fill="x", ipady=8, pady=(0, 14))

        # Footer Sign Up prompt
        signup_row = tk.Frame(form_frame, bg="#FFFFFF")
        signup_row.pack(anchor="w")
        tk.Label(signup_row, text="Don't have an account?", font=f(9), fg="#78716C", bg="#FFFFFF").pack(side="left", padx=(0, 4))
        signup_link = tk.Button(signup_row, text="Sign Up", font=f(9, "bold"), fg="#EA580C", bg="#FFFFFF", relief="flat", bd=0, cursor="hand2", command=lambda: self.switch_mode(True))
        signup_link.pack(side="left")

    def _on_resize(self, event):
        w, h = event.width, event.height
        card_w = min(940, int(w * 0.88))
        card_h = min(580, int(h * 0.88))
        self.canvas.coords(self.canvas_window, w / 2, h / 2)
        self.main_container.config(width=card_w, height=card_h)

        if self.bg_raw_img and Image is not None and w > 10 and h > 10:
            resized = self.bg_raw_img.resize((w, h), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(resized)
            self.canvas.delete("bg_img")
            self.canvas.create_image(0, 0, image=self.bg_photo, anchor="nw", tags="bg_img")
            self.canvas.tag_lower("bg_img")

    def fill_demo_account(self):
        self.email_entry.delete(0, tk.END)
        self.email_entry.insert(0, "demo@foodhub.in")
        self.password_entry.delete(0, tk.END)
        self.password_entry.insert(0, "demo1234")

    def switch_mode(self, register: bool):
        self.is_register = register
        if register:
            self.action_btn.configure(text="Register & Continue")
            self.name_frame.pack(before=self.email_entry.master.winfo_children()[1], fill="x", pady=(0, 12))
            self.name_frame.pack(anchor="w", fill="x")
            self.register_tab_btn.configure(bg="#EA580C", fg="#FFFFFF")
            hover_button(self.register_tab_btn, "#EA580C", "#C2410C", "#9A3412", fg="#FFFFFF")
            self.signin_tab_btn.configure(bg="#F5F5F4", fg="#1C1917")
            hover_button(self.signin_tab_btn, "#F5F5F4", "#E7E5E4", "#D7D3D0", fg="#1C1917")
        else:
            self.action_btn.configure(text="Login")
            self.name_frame.pack_forget()
            self.signin_tab_btn.configure(bg="#EA580C", fg="#FFFFFF")
            hover_button(self.signin_tab_btn, "#EA580C", "#C2410C", "#9A3412", fg="#FFFFFF")
            self.register_tab_btn.configure(bg="#F5F5F4", fg="#1C1917")
            hover_button(self.register_tab_btn, "#F5F5F4", "#E7E5E4", "#D7D3D0", fg="#1C1917")

    def submit(self):
        email = self.email_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not email or not password:
            messagebox.showerror("Error", "Please fill in all required fields.")
            return

        if self.is_register:
            name = self.name_entry.get().strip()
            if not name:
                messagebox.showerror("Error", "Please enter your full name.")
                return
            success, result = self.db.register_user(name, email, password)
            if not success:
                messagebox.showerror("Registration Failed", result)
                return
            self.app.current_user = result
            self.app.show_frame("DashboardPage")
        else:
            success, user, err = self.db.login_user(email, password)
            if not success:
                messagebox.showerror("Login Failed", err)
                return
            self.app.current_user = user
            self.app.show_frame("DashboardPage")