import ctypes
import json
import os
import re
from datetime import datetime

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception:
    try:
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass

import tkinter as tk
from tkinter import messagebox, ttk

import book_management
import member_management
import borrow_return
import fine_payment
import summary_report

# =====================================
# LIBRARY COLOUR THEME & DATA FILES
# =====================================

BG = "#F3EBDD"
SIDEBAR = "#314A3D"
PRIMARY = "#71856A"
PRIMARY_HOVER = "#5E7258"
BROWN = "#8B6F47"
CARD = "#FFFDF8"
FIELD_BG = "#F9F5EE"
TEXT = "#343434"
SUBTEXT = "#625D54"
BORDER = "#DED5C5"

FONT = ("Segoe UI", 11)
TITLE_FONT = ("Segoe UI", 24, "bold")

SIDEBAR_TITLE_FONT = ("Segoe UI", 13, "bold")
SIDEBAR_FONT = ("Segoe UI", 10, "bold")
CARD_TITLE_FONT = ("Segoe UI", 14, "bold")
SMALL_FONT = ("Segoe UI", 9)

# =====================================
# SHARED THEME FOR MODULES
# =====================================

theme = {
    "BG": BG,
    "CARD": CARD,
    "BORDER": BORDER,
    "SIDEBAR": SIDEBAR,
    "CARD_TITLE_FONT": CARD_TITLE_FONT,
    "SUBTEXT": SUBTEXT,
    "SMALL_FONT": SMALL_FONT,
    "TEXT": TEXT,
    "FIELD_BG": FIELD_BG,
    "FONT": FONT,
    "BROWN": BROWN,
    "PRIMARY": PRIMARY,
    "PRIMARY_HOVER": PRIMARY_HOVER
}

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_FILE = os.path.join(BASE_DIR, "library_data.json")
HISTORY_FILE = os.path.join(BASE_DIR, "return_history.json")
MEMBER_FILE = os.path.join(BASE_DIR, "member_data.json")
FINE_FILE = os.path.join(BASE_DIR, "fine_data.json")
PAYMENT_HISTORY_FILE = os.path.join(BASE_DIR, "payment_history.json")

def load_members():
    return member_management.load_members(MEMBER_FILE)


def find_member_id(borrower_name):
    members = load_members()

    for member in members:
        if member.get("name", "").strip().lower() == str(borrower_name).strip().lower():
            return member.get("id", "Not Linked")

    return "Not Linked"

# =====================================
# DATA & LOGIC MANAGER (Encapsulation)
# =====================================

class LibraryDataManager:
    """Handles encapsulated JSON read/write and borrow/return business logic."""

    def __init__(self, filepath, history_filepath):
        self.__filepath = filepath
        self.__history_filepath = history_filepath
        if not os.path.exists(self.__filepath):
            self.save_books([])

    def get_filepath(self):
        return self.__filepath

    def read_books(self):
        """Read book records from library_data.json."""
        if not os.path.exists(self.__filepath):
            messagebox.showerror(
                "File Error",
                f"Cannot find '{self.__filepath}'. Please ensure it is in the same directory."
            )
            return []
        try:
            with open(self.__filepath, "r", encoding="utf-8") as file:
                data = json.load(file)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError) as err:
            messagebox.showerror("File Error", f"Failed to read data file: {err}")
            return []

    def save_books(self, books_data):
        """Write updated book records to library_data.json."""
        try:
            temp_file = self.__filepath + ".tmp"
            with open(temp_file, "w", encoding="utf-8") as file:
                json.dump(books_data, file, indent=4, ensure_ascii=False)
            os.replace(temp_file, self.__filepath)
            return True
        except OSError as err:
            messagebox.showerror("Save Error", f"Unable to save book information: {err}")
            return False

    def save_return_history(self, book, borrower_name="-", borrow_date=None, member_id=None):
        """Append a returned book record with borrower, member ID, and dates (DD/MM/YYYY) to return_history.json."""
        try:
            with open(self.__history_filepath, "r", encoding="utf-8") as file:
                history = json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            history = []

        today_str = datetime.now().strftime("%d/%m/%Y")
        clean_borrow_date = str(borrow_date).split()[0] if (borrow_date and borrow_date != "-") else today_str
        resolved_id = member_id if (member_id and member_id != "Not Linked") else find_member_id(borrower_name)

        history.append({
            "id": book.get("id", ""),
            "title": book.get("title", ""),
            "author": book.get("author", ""),
            "category": book.get("category", ""),
            "member_id": resolved_id,
            "borrower": borrower_name,
            "borrow_date": clean_borrow_date,
            "return_date": today_str
        })

        try:
            with open(self.__history_filepath, "w", encoding="utf-8") as file:
                json.dump(history, file, indent=4, ensure_ascii=False)
            return True
        except OSError:
            return False

    def view_return_history(self):
        """Read and return all records from return_history.json."""
        try:
            with open(self.__history_filepath, "r", encoding="utf-8") as file:
                return json.load(file)
        except (FileNotFoundError, json.JSONDecodeError):
            return []

    @staticmethod
    def get_book_qty(book):
        if "quantity" in book:
            return int(book["quantity"])
        return 1 if book.get("status", "").lower() == "available" else 0

    @staticmethod
    def determine_status(quantity):
        """Determine book status using match-case selection."""
        match quantity:
            case 0:
                return "Borrowed"
            case _:
                return "Available"

    @staticmethod
    def find_book_by_id(books, target_id):
        """Find a book by ID using a while loop."""
        index = 0
        while index < len(books):
            if str(books[index].get("id", "")).upper() == target_id.upper():
                return books[index]
            index += 1
        return None


data_manager = LibraryDataManager(JSON_FILE, HISTORY_FILE)


# =====================================
# MAIN WINDOW
# =====================================

root = tk.Tk()
root.title("Library Management System")
root.geometry("1200x690")
root.configure(bg=BG)
root.minsize(1000, 580)


# =====================================
# SIDEBAR
# =====================================

sidebar = tk.Frame(root, bg=SIDEBAR, width=230)
sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar,
    text="📚 LIBRARY SYSTEM",
    bg=SIDEBAR,
    fg=CARD,
    font=SIDEBAR_TITLE_FONT
).pack(pady=(30, 5))

tk.Label(
    sidebar,
    text="MANAGEMENT MENU",
    bg=SIDEBAR,
    fg="#C8D2C8",
    font=SMALL_FONT
).pack(pady=(0, 25))


# =====================================
# CONTENT AREA
# =====================================

content = tk.Frame(root, bg=BG)
content.pack(side="left", fill="both", expand=True, padx=30, pady=25)


# =====================================
# SHARED UI HELPERS
# =====================================

def clear_content():
    for widget in content.winfo_children():
        widget.destroy()


def page_header(title, description):
    tk.Label(
        content,
        text=title,
        bg=BG,
        fg=SIDEBAR,
        font=TITLE_FONT
    ).pack(anchor="w")

    tk.Label(
        content,
        text=description,
        bg=BG,
        fg=SUBTEXT,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", pady=(5, 18))


def create_card(title, description, parent=None):
    target = parent if parent is not None else content
    card = tk.Frame(
        target,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    card.pack(fill="x", pady=8, ipady=15)

    tk.Label(
        card,
        text=title,
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    ).pack(anchor="w", padx=20, pady=(10, 5))

    tk.Label(
        card,
        text=description,
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=20, pady=(0, 10))

    return card


def styled_button(parent, text, command, bg_color=PRIMARY, hover_color=PRIMARY_HOVER):
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg_color,
        fg=CARD,
        activebackground=hover_color,
        activeforeground=CARD,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        padx=12,
        pady=7,
        cursor="hand2"
    )
    btn.bind("<Enter>", lambda e: btn.config(bg=hover_color))
    btn.bind("<Leave>", lambda e: btn.config(bg=bg_color))
    return btn


def sidebar_button(text, command):
    btn = tk.Button(
        sidebar,
        text=text,
        command=command,
        bg=SIDEBAR,
        fg=CARD,
        activebackground=PRIMARY,
        activeforeground=CARD,
        font=SIDEBAR_FONT,
        relief="flat",
        bd=0,
        anchor="w",
        padx=18,
        pady=11,
        cursor="hand2"
    )
    btn.pack(fill="x", padx=8, pady=2)
    return btn

# =====================================
# MODULE CONNECTIONS
# =====================================

def show_register_book():
    book_management.show_register_book(globals())


def show_member():
    member_management.show_member(globals())


def show_borrow_return():
    borrow_return.show_borrow_return(globals())

def show_fine_payment():
    fine_payment.show_fine_payment(globals())

def show_report():
    summary_report.show_report(globals())

# =====================================
# DASHBOARD CARD
# =====================================

def dashboard_card(title, description, icon, command, color):

    card = tk.Frame(
        content,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1,
        cursor="hand2"
    )
    card.pack(fill="x", pady=7, ipady=8)

    top = tk.Frame(card, bg=CARD)
    top.pack(fill="x", padx=20, pady=(12, 3))

    icon_label = tk.Label(
        top,
        text=icon,
        bg=CARD,
        fg=color,
        font=("Segoe UI", 22),
        cursor="hand2"
    )
    icon_label.pack(side="left", padx=(0, 15))

    title_label = tk.Label(
        top,
        text=title,
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT,
        cursor="hand2"
    )
    title_label.pack(side="left")

    desc_label = tk.Label(
        card,
        text=description,
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT,
        cursor="hand2"
    )
    desc_label.pack(anchor="w", padx=73, pady=(0, 12))

    def on_click(event):
        command()
        return "break"

    def bind_click(widget):
        widget.bind("<Button-1>", on_click)

        for child in widget.winfo_children():
            bind_click(child)

    bind_click(card)

    def on_enter(event):
        card.config(
            highlightbackground=PRIMARY,
            highlightthickness=2
        )

    def on_leave(event):
        card.config(
            highlightbackground=BORDER,
            highlightthickness=1
        )

    card.bind("<Enter>", on_enter)
    card.bind("<Leave>", on_leave)


# =====================================
# DASHBOARD
# =====================================

def show_dashboard():

    clear_content()

    page_header(
        "Welcome to Library System",
        "Library Management System Dashboard"
    )

    dashboard_card(
        "Book Management",
        "Register, update, delete and search books.",
        "📚",
        show_register_book,
        BROWN
    )

    dashboard_card(
        "Borrow & Return",
        "Borrow books, process returns and view history.",
        "↔",
        show_borrow_return,
        PRIMARY
    )

    dashboard_card(
        "Member Management",
        "Manage library member information.",
        "👥",
        show_member,
        BROWN
    )

    dashboard_card(
        "Fine & Payment",
        "Manage fines and payment records.",
        "💰",
        show_fine_payment,
        PRIMARY
    )

    dashboard_card(
        "Summary & Report",
        "View library summaries and reports.",
        "📊",
        show_report,
        BROWN
    )


# =====================================
# SIDEBAR MENU
# =====================================

sidebar_button("⌂   Dashboard", show_dashboard)

sidebar_button("📚   Register Book", show_register_book)

sidebar_button("↔   Borrow & Return", show_borrow_return)

sidebar_button("👥   Member", show_member)

sidebar_button("💰   Fine & Payment", show_fine_payment)

sidebar_button("▤   Summary & Report", show_report)


# =====================================
# EXIT BUTTON
# =====================================

def exit_system():
    answer = messagebox.askyesno(
        "Exit",
        "Are you sure you want to exit?"
    )
    if answer:
        root.destroy()


tk.Button(
    sidebar,
    text="✕   Exit",
    command=exit_system,
    bg=SIDEBAR,
    fg=CARD,
    activebackground="#8B4D42",
    activeforeground=CARD,
    font=("Segoe UI", 10, "bold"),
    relief="flat",
    bd=0,
    anchor="w",
    padx=18,
    pady=11,
    cursor="hand2"
).pack(side="bottom", fill="x", padx=8, pady=15)

# START PROGRAMME
show_dashboard()
root.mainloop()
