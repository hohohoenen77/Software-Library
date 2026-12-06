import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime
import json
import os
import re

# =====================================
# FINE & PAYMENT MODULE (HLE)
# =====================================

def load_json_file(filepath):
    if not os.path.exists(filepath):
        return []

    try:
        with open(filepath, "r", encoding="utf-8") as file:
            data = json.load(file)

        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError) as err:
        messagebox.showerror(
            "File Error",
            f"Unable to read {os.path.basename(filepath)}:\n{err}"
        )
        return []


def save_json_file(filepath, data):
    try:
        with open(filepath, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)
        return True

    except OSError as err:
        messagebox.showerror(
            "Save Error",
            f"Unable to save data:\n{err}"
        )
        return False


# =====================================
# FINE MANAGER CLASS (ENCAPSULATION)
# =====================================

class JSONFileManager:

    def __init__(self, file_path):
        self._file_path = file_path

    def load_data(self):
        return load_json_file(self._file_path)

    def save_data(self, data):
        return save_json_file(self._file_path, data)


class FineManager(JSONFileManager):

    def load_fines(self):
        return self.load_data()

    def save_fines(self, fines):
        return self.save_data(fines)
    
def parse_fine_date(date_value):
    if not date_value or date_value == "-":
        return None

    date_text = str(date_value).split()[0]

    for date_format in ("%d/%m/%Y", "%Y-%m-%d"):
        try:
            return datetime.strptime(
                date_text, date_format
            ).date()
        except ValueError:
            continue

    return None


def calculate_fine(total_days):
    """
    Calculate fine based on total borrowing days.

    First 7 days       : Free
    Day 8 to Day 14    : RM0.50 per day
    Day 15 onwards     : RM1.00 per day
    """

    if total_days <= 7:
        return 0.00

    elif total_days <= 14:
        return round((total_days - 7) * 0.50, 2)

    else:
        return round(
            3.50 + (total_days - 14) * 1.00,
            2
        )



def generate_fine_id(records):

    existing_ids = {
        str(record.get("fine_id", ""))
        for record in records
    }

    number = 1

    while True:

        fine_id = f"F{number:03d}"

        if fine_id not in existing_ids:
            return fine_id

        number += 1


def sync_fine_records(shared):
    FINE_FILE = shared["FINE_FILE"]
    data_manager = shared["data_manager"]
    find_member_id = shared["find_member_id"]

    fine_manager = FineManager(FINE_FILE)
    fines = fine_manager.load_fines()
    books = data_manager.read_books()
    return_history = data_manager.view_return_history()

    today = datetime.now().date()

    def update_fine_record(
        book_id,
        title,
        borrower,
        borrow_date,
        end_date,
        is_returned=False
    ):
        borrow_dt = parse_fine_date(borrow_date)
        end_dt = parse_fine_date(end_date)

        if not borrow_dt or not end_dt:
            return

        total_days = max(0, (end_dt - borrow_dt).days)
        fine_amount = calculate_fine(total_days)

        if fine_amount <= 0:
            return

        date_key = borrow_dt.strftime("%d/%m/%Y")

        record_key = (
            f"{book_id}|{borrower.lower()}|{date_key}"
        )

        existing = next(
            (
                item for item in fines
                if item.get("record_key") == record_key
            ),
            None
        )

        if existing:
            existing["fine_amount"] = fine_amount
            existing["total_days"] = total_days
            existing["return_date"] = (
                end_dt.strftime("%d/%m/%Y")
                if is_returned else "Not Returned"
            )

            existing["balance"] = round(
                max(
                    0,
                    fine_amount - float(existing.get("paid_amount", 0))
                ),
                2
            )

            existing["status"] = (
                "Paid" if existing["balance"] <= 0
                else "Partially Paid"
                if float(existing.get("paid_amount", 0)) > 0
                else "Unpaid"
            )

        else:
            fine_id = generate_fine_id(fines)

            fines.append({
                "fine_id": fine_id,
                "record_key": record_key,
                "member_id": find_member_id(borrower),
                "borrower": borrower,
                "book_id": book_id,
                "title": title,
                "borrow_date": date_key,
                "return_date": (
                    end_dt.strftime("%d/%m/%Y")
                    if is_returned else "Not Returned"
                ),
                "total_days": total_days,
                "fine_amount": fine_amount,
                "paid_amount": 0.00,
                "balance": fine_amount,
                "status": "Unpaid"
            })

    # 1. Process returned books
    for record in return_history:
        update_fine_record(
            record.get("id", ""),
            record.get("title", ""),
            record.get("borrower", ""),
            record.get("borrow_date", ""),
            record.get("return_date", ""),
            True
        )

    # 2. Process books that are still borrowed
    for book in books:

        borrowers = book.get("borrowers", [])
        borrow_dates = book.get("borrow_dates", {})

        if not isinstance(borrowers, list):
            continue

        if not isinstance(borrow_dates, dict):
            continue

        for borrower in borrowers:
            borrow_date = borrow_dates.get(borrower)

            if borrow_date:
                update_fine_record(
                    book.get("id", ""),
                    book.get("title", ""),
                    borrower,
                    borrow_date,
                    today.strftime("%d/%m/%Y"),
                    False
                )

    if not fine_manager.save_fines(fines):
        return []

    return fines


# =====================================
# FINE & PAYMENT GUI
# =====================================
def show_fine_payment(shared):
    root = shared["root"]
    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    styled_button = shared["styled_button"]
    load_members = shared["load_members"]

    FINE_FILE = shared["FINE_FILE"]
    PAYMENT_HISTORY_FILE = shared["PAYMENT_HISTORY_FILE"]
    fine_manager = FineManager(FINE_FILE)

    BG = shared["BG"]
    CARD = shared["CARD"]
    BORDER = shared["BORDER"]
    SIDEBAR = shared["SIDEBAR"]
    CARD_TITLE_FONT = shared["CARD_TITLE_FONT"]
    TITLE_FONT = shared["TITLE_FONT"]
    SUBTEXT = shared["SUBTEXT"]
    SMALL_FONT = shared["SMALL_FONT"]
    TEXT = shared["TEXT"]
    FIELD_BG = shared["FIELD_BG"]
    FONT = shared["FONT"]
    BROWN = shared["BROWN"]
    PRIMARY = shared["PRIMARY"]
    PRIMARY_HOVER = shared["PRIMARY_HOVER"]

    clear_content()

    page_header(
        "Fine & Payment",
        "Calculate outstanding fines and manage member payments."
    )

    fines = sync_fine_records(shared)
    payment_history = load_json_file(PAYMENT_HISTORY_FILE)

    main_frame = tk.Frame(content, bg=BG)
    main_frame.pack(fill="both", expand=True)

    # LEFT: PAYMENT FORM
    left_frame = tk.Frame(
        main_frame,
        bg=CARD,
        width=310,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    left_frame.pack(side="left", fill="y", padx=(0, 18))
    left_frame.pack_propagate(False)

    tk.Label(
        left_frame,
        text="💰  Payment Information",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    ).pack(anchor="w", padx=20, pady=(20, 5))

    tk.Label(
        left_frame,
        text="Select a fine record to process payment.",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=20, pady=(0, 15))

    form_fields = {}

    def create_payment_field(label_text, key, readonly=False):

        tk.Label(
            left_frame,
            text=label_text,
            bg=CARD,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(8, 3))

        entry = tk.Entry(
            left_frame,
            bg="#EAE6DB" if readonly else FIELD_BG,
            fg=SIDEBAR if readonly else TEXT,
            font=FONT,
            relief="solid",
            bd=1,
            state="readonly" if readonly else "normal"
        )

        entry.pack(fill="x", padx=20, ipady=6)

        form_fields[key] = entry

        return entry

    create_payment_field("Fine ID", "fine_id", True)
    create_payment_field("Member ID", "member_id", True)
    create_payment_field("Member Name", "borrower", True)
    create_payment_field("Book ID", "book_id", True)
    create_payment_field("Outstanding Balance (RM)", "balance", True)

    tk.Label(
        left_frame,
        text="Payment Amount (RM)",
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 10, "bold")
    ).pack(anchor="w", padx=20, pady=(12, 3))

    amount_entry = tk.Entry(
        left_frame,
        bg=FIELD_BG,
        fg=TEXT,
        font=FONT,
        relief="solid",
        bd=1
    )
    amount_entry.pack(fill="x", padx=20, ipady=6)

    tk.Label(
        left_frame,
        text="Payment Method",
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 10, "bold")
    ).pack(anchor="w", padx=20, pady=(12, 3))

    method_combo = ttk.Combobox(
        left_frame,
        values=["Cash", "Online Banking"],
        state="readonly",
        font=FONT
    )
    method_combo.pack(fill="x", padx=20, ipady=4)
    method_combo.set("Cash")

    selected_fine = {"id": None}

    def set_readonly_value(key, value):

        entry = form_fields[key]

        entry.config(state="normal")
        entry.delete(0, tk.END)
        entry.insert(0, str(value))
        entry.config(state="readonly")

    def clear_payment_form():

        selected_fine["id"] = None

        for key in form_fields:
            set_readonly_value(key, "")

        amount_entry.delete(0, tk.END)
        method_combo.set("Cash")

        fine_table.selection_remove(
            fine_table.selection()
        )

    # RIGHT: FINE RECORD TABLE
    right_frame = tk.Frame(
        main_frame,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )

    right_frame.pack(side="left", fill="both", expand=True)

    header = tk.Frame(right_frame, bg=CARD)
    header.pack(fill="x", padx=18, pady=(18, 10))

    tk.Label(
        header,
        text="Outstanding Fine Records",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    ).pack(anchor="w")

    count_label = tk.Label(
        header,
        text="Total fine records: 0",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    )
    count_label.pack(anchor="w", pady=(3, 8))

    # MEMBER FINE SUMMARY
    member_summary_frame = tk.Frame(
        right_frame,
        bg=FIELD_BG,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    member_summary_frame.pack(
        fill="x",
        padx=18,
        pady=(0, 12)
    )

    tk.Label(
        member_summary_frame,
        text="👤 Member Fine Summary",
        bg=FIELD_BG,
        fg=SIDEBAR,
        font=("Segoe UI", 12, "bold")
    ).pack(anchor="w", padx=12, pady=(10, 6))

    member_search_frame = tk.Frame(
        member_summary_frame,
        bg=FIELD_BG
    )
    member_search_frame.pack(
        fill="x",
        padx=12,
        pady=(0, 8)
    )

    member_search_entry = tk.Entry(
        member_search_frame,
        bg=CARD,
        fg=TEXT,
        font=FONT,
        relief="solid",
        bd=1
    )
    member_search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=5,
        padx=(0, 8)
    )

    member_summary_labels = tk.Frame(
        member_summary_frame,
        bg=FIELD_BG
    )
    member_summary_labels.pack(
        fill="x",
        padx=12,
        pady=(0, 10)
    )

    member_name_label = tk.Label(
        member_summary_labels,
        text="Member: -",
        bg=FIELD_BG,
        fg=SIDEBAR,
        font=("Segoe UI", 9, "bold")
    )
    member_name_label.pack(side="left", padx=(0, 15))
    member_fine_label = tk.Label(
        member_summary_labels,
        text="Total Fine: RM0.00",
        bg=FIELD_BG,
        fg=SIDEBAR,
        font=("Segoe UI", 9, "bold")
    )
    member_fine_label.pack(side="left", padx=(0, 15))
    member_paid_label = tk.Label(
        member_summary_labels,
        text="Total Paid: RM0.00",
        bg=FIELD_BG,
        fg=PRIMARY,
        font=("Segoe UI", 9, "bold")
    )
    member_paid_label.pack(side="left", padx=(0, 15))
    member_balance_label = tk.Label(
        member_summary_labels,
        text="Outstanding: RM0.00",
        bg=FIELD_BG,
        fg="#A34D42",
        font=("Segoe UI", 9, "bold")
    )
    member_balance_label.pack(side="left")

    search_frame = tk.Frame(right_frame, bg=CARD)
    search_frame.pack(fill="x", padx=18, pady=(0, 12))

    search_entry = tk.Entry(
        search_frame,
        bg=FIELD_BG,
        fg=TEXT,
        font=FONT,
        relief="solid",
        bd=1
    )

    search_entry.pack(
        side="left",
        fill="x",
        expand=True,
        ipady=6,
        padx=(0, 8)
    )

    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Fine.Treeview",
        background=CARD,
        foreground=TEXT,
        fieldbackground=CARD,
        rowheight=34,
        font=("Segoe UI", 9),
        borderwidth=0
    )

    style.configure(
        "Fine.Treeview.Heading",
        background=SIDEBAR,
        foreground="white",
        font=("Segoe UI", 9, "bold"),
        padding=8,
        relief="flat"
    )

    style.map(
        "Fine.Treeview",
        background=[("selected", "#DCE6D6")],
        foreground=[("selected", SIDEBAR)]
    )

    table_frame = tk.Frame(right_frame, bg=CARD)
    table_frame.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=(0, 10)
    )

    columns = (
        "fine_id",
        "member_id",
        "borrower",
        "book_id",
        "fine",
        "paid",
        "balance",
        "status"
    )

    fine_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Fine.Treeview",
        selectmode="browse"
    )

    headings = {
        "fine_id": ("Fine ID", 65, "center"),
        "member_id": ("Member ID", 75, "center"),
        "borrower": ("Member Name", 105, "w"),
        "book_id": ("Book ID", 65, "center"),
        "fine": ("Fine (RM)", 75, "center"),
        "paid": ("Paid (RM)", 75, "center"),
        "balance": ("Balance (RM)", 85, "center"),
        "status": ("Status", 100, "center")
    }

    for column, (heading, width, anchor) in headings.items():
        fine_table.heading(column, text=heading)
        fine_table.column(
            column,
            width=width,
            minwidth=55,
            anchor=anchor
        )

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=fine_table.yview
    )

    fine_table.configure(yscrollcommand=scrollbar.set)

    fine_table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    fine_table.tag_configure(
        "unpaid",
        foreground="#A34D42"
    )

    fine_table.tag_configure(
        "paid",
        foreground=PRIMARY
    )

    # SUMMARY
    summary_frame = tk.Frame(right_frame, bg=FIELD_BG)
    summary_frame.pack(fill="x", padx=18, pady=(0, 15))

    total_fine_label = tk.Label(
        summary_frame,
        text="Total Fines: RM0.00",
        bg=FIELD_BG,
        fg=SIDEBAR,
        font=("Segoe UI", 10, "bold")
    )
    total_fine_label.pack(side="left", padx=12, pady=12)

    outstanding_label = tk.Label(
        summary_frame,
        text="Outstanding: RM0.00",
        bg=FIELD_BG,
        fg="#A34D42",
        font=("Segoe UI", 10, "bold")
    )
    outstanding_label.pack(side="right", padx=12, pady=12)

    def refresh_fine_table(records=None):

        for item in fine_table.get_children():
            fine_table.delete(item)

        display_records = fines if records is None else records

        total_fines = sum(
            float(item.get("fine_amount", 0))
            for item in fines
        )

        total_outstanding = sum(
            float(item.get("balance", 0))
            for item in fines
        )

        for record in display_records:

            status = record.get("status", "Unpaid")

            fine_table.insert(
                "",
                tk.END,
                values=(
                    record.get("fine_id", ""),
                    record.get("member_id", ""),
                    record.get("borrower", ""),
                    record.get("book_id", ""),
                    f"{float(record.get('fine_amount', 0)):.2f}",
                    f"{float(record.get('paid_amount', 0)):.2f}",
                    f"{float(record.get('balance', 0)):.2f}",
                    status
                ),
                tags=("paid" if status == "Paid" else "unpaid",)
            )

        count_label.config(
            text=f"Total fine records: {len(fines)} | Showing: {len(display_records)}"
        )

        total_fine_label.config(
            text=f"Total Fines: RM{total_fines:.2f}"
        )

        outstanding_label.config(
            text=f"Outstanding: RM{total_outstanding:.2f}"
        )

    def search_member_summary():

        keyword = member_search_entry.get().strip().lower()

        if not keyword:
            messagebox.showerror(
                "Missing Information",
                "Please enter a Member ID or Member Name."
            )
            return

        members = load_members()

        matched_member = next(
            (
                member for member in members
                if keyword == str(member.get("id", "")).lower()
                or keyword == str(member.get("name", "")).lower()
            ),
            None
        )

        if matched_member:
            member_id = matched_member.get("id", "")
            member_name = matched_member.get("name", "")

            member_records = [
                record for record in fines
                if str(record.get("member_id", "")).lower()
                == member_id.lower()
            ]

        else:
            member_records = [
                record for record in fines
                if keyword == str(record.get("borrower", "")).lower()
                or keyword == str(record.get("member_id", "")).lower()
            ]

            if member_records:
                member_id = member_records[0].get("member_id", "")
                member_name = member_records[0].get("borrower", "")
            else:
                messagebox.showerror(
                    "Member Not Found",
                    "No matching member or fine record found."
                )
                return

        total_fine = sum(
            float(record.get("fine_amount", 0))
            for record in member_records
        )

        total_paid = sum(
            float(record.get("paid_amount", 0))
            for record in member_records
        )

        total_balance = sum(
            float(record.get("balance", 0))
            for record in member_records
        )

        member_name_label.config(
            text=f"Member: {member_name} ({member_id})"
        )

        member_fine_label.config(
            text=f"Total Fine: RM{total_fine:.2f}"
        )

        member_paid_label.config(
            text=f"Total Paid: RM{total_paid:.2f}"
        )

        member_balance_label.config(
            text=f"Outstanding: RM{total_balance:.2f}"
        )

        refresh_fine_table(member_records)

        if not member_records:
            messagebox.showerror(
                "No Fine Records",
                f"{member_name} currently has no fine records."
            )

    def clear_member_summary():

        member_search_entry.delete(0, tk.END)

        member_name_label.config(text="Member: -")
        member_fine_label.config(text="Total Fine: RM0.00")
        member_paid_label.config(text="Total Paid: RM0.00")
        member_balance_label.config(text="Outstanding: RM0.00")

        refresh_fine_table()

    styled_button(
        member_search_frame,
        "Search Member",
        search_member_summary
    ).pack(side="left")

    tk.Button(
        member_search_frame,
        text="Clear",
        command=clear_member_summary,
        bg="#EAE6DB",
        fg=SIDEBAR,
        activebackground=BORDER,
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        bd=0,
        padx=10,
        pady=7,
        cursor="hand2"
    ).pack(side="left", padx=(5, 0))

    member_search_entry.bind(
        "<Return>",
        lambda event: search_member_summary()
    )

    def select_fine(event=None):

        selected = fine_table.selection()

        if not selected:
            return

        values = fine_table.item(
            selected[0], "values"
        )

        fine_id = values[0]

        record = next(
            (
                item for item in fines
                if item.get("fine_id") == fine_id
            ),
            None
        )

        if not record:
            return

        selected_fine["id"] = fine_id

        set_readonly_value("fine_id", fine_id)
        set_readonly_value("member_id", record.get("member_id", ""))
        set_readonly_value("borrower", record.get("borrower", ""))
        set_readonly_value("book_id", record.get("book_id", ""))
        set_readonly_value(
            "balance",
            f"{float(record.get('balance', 0)):.2f}"
        )

        amount_entry.delete(0, tk.END)
        amount_entry.insert(
            0,
            f"{float(record.get('balance', 0)):.2f}"
        )

    fine_table.bind(
        "<<TreeviewSelect>>",
        select_fine
    )

    def search_fine():

        keyword = search_entry.get().strip().lower()

        if not keyword:
            refresh_fine_table()
            return

        results = [
            record for record in fines
            if keyword in str(record.get("fine_id", "")).lower()
            or keyword in str(record.get("member_id", "")).lower()
            or keyword in str(record.get("borrower", "")).lower()
            or keyword in str(record.get("book_id", "")).lower()
        ]

        refresh_fine_table(results)

        if not results:
            messagebox.showerror(
                "Search Result",
                "No matching fine record found."
            )

    search_entry.bind(
        "<Return>",
        lambda event: search_fine()
    )

    def record_payment():

        fine_id = selected_fine["id"]

        if not fine_id:
            messagebox.showerror(
                "No Selection",
                "Please select a fine record first."
            )
            return

        record = next(
            (
                item for item in fines
                if item.get("fine_id") == fine_id
            ),
            None
        )

        if not record:
            messagebox.showerror(
                "Record Not Found",
                "Fine record could not be found."
            )
            return

        try:
            amount = round(float(amount_entry.get().strip()), 2)

        except ValueError:
            messagebox.showerror(
                "Invalid Amount",
                "Please enter a valid payment amount."
            )
            return

        balance = round(float(record.get("balance", 0)), 2)

        if amount <= 0:
            messagebox.showerror(
                "Invalid Amount",
                "Payment amount must be greater than RM0.00."
            )
            return

        if amount > balance:
            messagebox.showerror(
                "Excess Payment",
                f"Payment cannot exceed the outstanding balance of RM{balance:.2f}."
            )
            return

        method = method_combo.get()

        match method:

            case "Cash":
                payment_method = "Cash"

            case "Online Banking":
                payment_method = "Online Banking"

            case _:
                messagebox.showerror(
                    "Payment Method",
                    "Please select a valid payment method."
                )
                return

        confirm = messagebox.askyesno(
            "Confirm Payment",
            f"Fine ID: {fine_id}\n"
            f"Member: {record.get('borrower', '')}\n"
            f"Payment: RM{amount:.2f}\n"
            f"Method: {method}\n\n"
            "Confirm this payment?"
        )

        if not confirm:
            return

        old_paid = float(record.get("paid_amount", 0))

        record["paid_amount"] = round(
            old_paid + amount, 2
        )

        record["balance"] = round(
            max(
                0,
                float(record["fine_amount"]) - record["paid_amount"]
            ),
            2
        )

        record["status"] = (
            "Paid" if record["balance"] <= 0
            else "Partially Paid"
        )

        transaction = {
            "payment_id": f"P{len(payment_history) + 1:03d}",
            "fine_id": fine_id,
            "member_id": record.get("member_id", ""),
            "borrower": record.get("borrower", ""),
            "book_id": record.get("book_id", ""),
            "amount": amount,
            "method": payment_method,
            "payment_date": datetime.now().strftime("%d/%m/%Y"),
            "payment_time": datetime.now().strftime("%H:%M:%S")
        }

        if not fine_manager.save_fines(fines):
            record["paid_amount"] = old_paid
            record["balance"] = balance
            record["status"] = (
                "Paid" if balance <= 0 else "Unpaid"
            )
            return

        payment_history.append(transaction)

        if not save_json_file(PAYMENT_HISTORY_FILE, payment_history):
            payment_history.pop()
            record["paid_amount"] = old_paid
            record["balance"] = balance
            record["status"] = (
                "Paid" if balance <= 0 else "Unpaid"
            )
            fine_manager.save_fines(fines)
            return

        messagebox.showinfo(
            "Payment Successful",
            f"Payment recorded successfully!\n\n"
            f"Payment ID: {transaction['payment_id']}\n"
            f"Amount: RM{amount:.2f}\n"
            f"Remaining Balance: RM{record['balance']:.2f}\n"
            f"Status: {record['status']}"
        )

        clear_payment_form()
        refresh_fine_table()

    def show_payment_history():

        history = load_json_file(PAYMENT_HISTORY_FILE)

        history_window = tk.Toplevel(root)
        history_window.title("Payment History")
        history_window.geometry("900x480")
        history_window.configure(bg=BG)
        history_window.transient(root)

        tk.Label(
            history_window,
            text="Payment History",
            bg=BG,
            fg=SIDEBAR,
            font=TITLE_FONT
        ).pack(anchor="w", padx=25, pady=(20, 5))

        tk.Label(
            history_window,
            text="View all completed payment transactions.",
            bg=BG,
            fg=SUBTEXT,
            font=SMALL_FONT
        ).pack(anchor="w", padx=25, pady=(0, 15))

        history_frame = tk.Frame(
            history_window,
            bg=CARD,
            highlightbackground=BORDER,
            highlightthickness=1
        )
        history_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 25)
        )

        history_columns = (
            "payment_id",
            "fine_id",
            "member_id",
            "borrower",
            "amount",
            "method",
            "date",
            "time"
        )

        history_table = ttk.Treeview(
            history_frame,
            columns=history_columns,
            show="headings",
            style="Fine.Treeview"
        )

        history_headings = {
            "payment_id": ("Payment ID", 85),
            "fine_id": ("Fine ID", 75),
            "member_id": ("Member ID", 80),
            "borrower": ("Member Name", 120),
            "amount": ("Amount (RM)", 95),
            "method": ("Method", 110),
            "date": ("Date", 100),
            "time": ("Time", 85)
        }

        for col, (heading, width) in history_headings.items():
            history_table.heading(col, text=heading)
            history_table.column(
                col,
                width=width,
                anchor="center"
            )

        history_scroll = ttk.Scrollbar(
            history_frame,
            orient="vertical",
            command=history_table.yview
        )

        history_table.configure(
            yscrollcommand=history_scroll.set
        )

        history_table.pack(
            side="left",
            fill="both",
            expand=True,
            padx=(10, 0),
            pady=10
        )

        history_scroll.pack(
            side="right",
            fill="y",
            padx=(0, 10),
            pady=10
        )

        for payment in reversed(history):

            history_table.insert(
                "",
                tk.END,
                values=(
                    payment.get("payment_id", ""),
                    payment.get("fine_id", ""),
                    payment.get("member_id", ""),
                    payment.get("borrower", ""),
                    f"{float(payment.get('amount', 0)):.2f}",
                    payment.get("method", ""),
                    payment.get("payment_date", ""),
                    payment.get("payment_time", "")
                )
            )

        if not history:
            messagebox.showinfo(
                "Payment History",
                "No payment records available.",
                parent=history_window
            )

    button_frame = tk.Frame(left_frame, bg=CARD)
    button_frame.pack(
        fill="x",
        padx=20,
        pady=(22, 8)
    )

    styled_button(
        button_frame,
        "Record Payment",
        record_payment
    ).pack(fill="x", pady=4)

    styled_button(
        button_frame,
        "Payment History",
        show_payment_history,
        bg_color=BROWN,
        hover_color="#735A38"
    ).pack(fill="x", pady=4)

    styled_button(
        button_frame,
        "Search Fine",
        search_fine,
        bg_color=SIDEBAR,
        hover_color=PRIMARY_HOVER
    ).pack(fill="x", pady=4)

    tk.Button(
        button_frame,
        text="Refresh Records",
        command=lambda: refresh_all_records(),
        bg="#EAE6DB",
        fg=SIDEBAR,
        activebackground=BORDER,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        pady=8,
        cursor="hand2"
    ).pack(fill="x", pady=4)

    tk.Button(
        button_frame,
        text="Clear Form",
        command=clear_payment_form,
        bg="#EAE6DB",
        fg=SIDEBAR,
        activebackground=BORDER,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        pady=8,
        cursor="hand2"
    ).pack(fill="x", pady=4)

    def refresh_all_records():

        nonlocal fines, payment_history

        fines = sync_fine_records(shared)
        payment_history = load_json_file(PAYMENT_HISTORY_FILE)

        clear_payment_form()
        refresh_fine_table()

    refresh_fine_table()

