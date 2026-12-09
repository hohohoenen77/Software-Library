import tkinter as tk  # Import Tkinter for the GUI
import re  # Import regex to check ID formats
import json  # Import JSON to read member data
import os  # Import os to check file paths
from datetime import datetime  # Import datetime to get and sort dates
from tkinter import messagebox  # Import messagebox for pop-up alerts

# =====================================
# BORROW & RETURN CLASSES (OOP)
# =====================================


class BaseRecordHelper:  # Base class for storing file path and formatting text/dates
    """
    Base helper class providing encapsulated file path storage
    and shared string/date formatting utilities.
    """

    def __init__(self, member_file=""):  # Save member file path privately
        self.__member_file = member_file

    def get_member_file(self):  # Return the saved member file path
        """Return the encapsulated member JSON file path."""
        return self.__member_file

    @staticmethod
    def normalize_text(value):  # Remove extra spaces from text
        """Collapse extra spaces in text values."""
        return " ".join(str(value).split())

    @staticmethod
    def format_date_only(date_val, fallback="-"):  # Keep only the date part (remove time)
        """Extract only the date portion from a date/timestamp string."""
        if not date_val or date_val == "-":
            return fallback
        return str(date_val).split()[0]


class BorrowMemberLookup(BaseRecordHelper):  # Subclass to find members from member_data.json
    """
    Subclass inheriting from BaseRecordHelper to load member data
    and resolve Member IDs and names from member_data.json.
    """

    def __init__(self, member_file, loader_func, parent_widget):  # Set up member loader and parent window
        super().__init__(member_file)
        self.__loader_func = loader_func
        self.__parent_widget = parent_widget

    def get_all_members(self):  # Load all member records from file
        """
        Load all member records using the shared loader function,
        falling back to direct JSON file lookup if needed.
        """
        try:
            data = self.__loader_func()  # Try loading via shared function first
            if isinstance(data, list) and data:
                return data
        except Exception:
            pass

        # Backup paths to look for member_data.json
        candidate_paths = (
            self.get_member_file(),
            os.path.join(os.path.dirname(os.path.abspath(__file__)), "member_data.json"),
            os.path.join(os.getcwd(), "member_data.json"),
        )

        # Check each backup path using a while loop
        idx = 0
        while idx < len(candidate_paths):
            path = candidate_paths[idx]
            idx += 1
            if path and os.path.exists(path):
                try:
                    with open(path, "r", encoding="utf-8") as file:  # Open and read JSON file
                        data = json.load(file)
                        if isinstance(data, list) and data:
                            return data
                except (json.JSONDecodeError, OSError) as err:  # Show error if file cannot be read
                    messagebox.showerror(
                        "Member File Error",
                        f"Found member_data.json at:\n{path}\n\nBut failed to read it:\n{err}",
                        parent=self.__parent_widget
                    )
                    return []
        return []

    def find_member_by_id(self, member_id):  # Find a member using their Member ID
        """Search member records by Member ID using a while loop."""
        target = member_id.strip().upper()
        members = self.get_all_members()
        index = 0
        while index < len(members):  # Loop through all members
            member = members[index]
            if isinstance(member, dict):
                if str(member.get("id", "")).strip().upper() == target:  # Check if ID matches
                    return member
            index += 1
        return None  # Return None if not found

    def lookup_member_id_by_name(self, borrower_name):  # Find Member ID using borrower's name
        """Match a borrower's full name to their Member ID."""
        target_name = self.normalize_text(borrower_name).lower()
        if not target_name:
            return "Not Linked"
        for member in self.get_all_members():  # Loop through members to match name
            if isinstance(member, dict):
                m_name = self.normalize_text(member.get("name", "")).lower()
                if m_name == target_name:
                    return str(member.get("id", "Not Linked")).strip()
        return "Not Linked"


# =====================================
# BORROW & RETURN GUI MODULE
# =====================================


def show_borrow_return(shared):  # Build and show the Borrow & Return page
    """
    Build and display the Borrow & Return screen, including
    input forms, details panel, and interactive book tables.
    """
    # Get shared tools and functions
    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    data_manager = shared["data_manager"]
    load_members = shared["load_members"]
    member_file = shared.get("MEMBER_FILE", "")

    # Get shared colors and fonts
    BG = shared["BG"]
    CARD = shared["CARD"]
    BORDER = shared["BORDER"]
    SIDEBAR = shared["SIDEBAR"]
    CARD_TITLE_FONT = shared["CARD_TITLE_FONT"]
    SUBTEXT = shared["SUBTEXT"]
    SMALL_FONT = shared["SMALL_FONT"]
    TEXT = shared["TEXT"]
    FIELD_BG = shared["FIELD_BG"]
    FONT = shared["FONT"]
    BROWN = shared["BROWN"]
    PRIMARY = shared["PRIMARY"]
    PRIMARY_HOVER = shared["PRIMARY_HOVER"]

    member_helper = BorrowMemberLookup(member_file, load_members, content)  # Create member lookup helper

    clear_content()  # Clear old screen widgets

    page_header(  # Show page title and description
        "Borrow & Return Book",
        "Select a book or history row from the table to borrow, return, or view details."
    )

    # Create left and right column layout
    main_columns = tk.Frame(content, bg=BG)
    main_columns.pack(fill="both", expand=True)

    left_col = tk.Frame(main_columns, bg=BG, width=350)  # Fixed-width left column
    left_col.pack(side="left", fill="y", padx=(0, 18))
    left_col.pack_propagate(False)

    right_col = tk.Frame(main_columns, bg=BG)  # Expanding right column
    right_col.pack(side="left", fill="both", expand=True)

    # ---------------------------------
    # TOP LEFT CARD: BORROW & RETURN
    # ---------------------------------
    action_card = tk.Frame(  # Input form card
        left_col,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    action_card.pack(fill="x", pady=(0, 14), ipady=8)

    tk.Label(  # Card title
        action_card,
        text="↔  Borrow & Return",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    ).pack(anchor="w", padx=18, pady=(12, 2))

    tk.Label(  # Helper text
        action_card,
        text="Enter Book ID and Member ID (e.g., M001)",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT,
        wraplength=310,
        justify="left"
    ).pack(anchor="w", padx=18, pady=(0, 10))

    # Book ID label and input box
    tk.Label(
        action_card,
        text="Book ID:",
        bg=CARD,
        fg=TEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=18)

    entry_book_id = tk.Entry(
        action_card,
        bg=FIELD_BG,
        fg=TEXT,
        font=FONT,
        relief="solid",
        bd=1
    )
    entry_book_id.pack(fill="x", padx=18, ipady=5, pady=(2, 10))

    # Member ID label and input box
    tk.Label(
        action_card,
        text="Member ID:",
        bg=CARD,
        fg=TEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=18)

    entry_member_id = tk.Entry(
        action_card,
        bg=FIELD_BG,
        fg=TEXT,
        font=FONT,
        relief="solid",
        bd=1
    )
    entry_member_id.pack(fill="x", padx=18, ipady=5, pady=(2, 14))

    action_btn_row = tk.Frame(action_card, bg=CARD)  # Frame for Borrow and Return buttons
    action_btn_row.pack(fill="x", padx=18, pady=(0, 6))

    # ---------------------------------
    # BOTTOM LEFT CARD: BOOK / HISTORY DETAILS
    # ---------------------------------
    details_card = tk.Frame(  # Card to show details of clicked row
        left_col,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    details_card.pack(fill="both", expand=True)

    lbl_details_heading = tk.Label(  # Details title
        details_card,
        text="📋  Book Details",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    )
    lbl_details_heading.pack(anchor="w", padx=18, pady=(12, 6))

    details_box = tk.Frame(  # Inner box for details text
        details_card,
        bg=FIELD_BG,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    details_box.pack(fill="both", expand=True, padx=18, pady=(0, 16))

    lbl_details = tk.Label(  # Label showing selected book or history info
        details_box,
        text="No record selected.\n\nClick any row in the table on the right\nto inspect full book or history details.",
        bg=FIELD_BG,
        fg=SUBTEXT,
        font=("Segoe UI", 10),
        justify="left",
        anchor="nw",
        padx=12,
        pady=12,
        wraplength=285
    )
    lbl_details.pack(fill="both", expand=True)

    # ---------------------------------
    # RIGHT CARD: STRICTLY ALIGNED TABLE
    # ---------------------------------
    list_card = tk.Frame(  # Right card for book table and tabs
        right_col,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    list_card.pack(fill="both", expand=True)

    header_bar = tk.Frame(list_card, bg=CARD)  # Top bar inside right card
    header_bar.pack(fill="x", padx=18, pady=(14, 8))

    title_left = tk.Frame(header_bar, bg=CARD)
    title_left.pack(side="left", fill="x", expand=True)

    lbl_list_title = tk.Label(  # Table title
        title_left,
        text="📚  Available & Registered Books (Ordered by Category)",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    )
    lbl_list_title.pack(anchor="w")

    lbl_count = tk.Label(  # Item count subtitle
        title_left,
        text="Click any row to view details & auto-fill Book ID",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    )
    lbl_count.pack(anchor="w", pady=(2, 0))

    filter_bar = tk.Frame(header_bar, bg=CARD)  # Frame for tab buttons
    filter_bar.pack(side="right", pady=4)

    table_outer = tk.Frame(  # Table border frame
        list_card,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    table_outer.pack(fill="both", expand=True, padx=18, pady=(4, 16))

    # Fixed table header bar with spacer matching scrollbar width
    table_header_wrap = tk.Frame(table_outer, bg=SIDEBAR)
    table_header_wrap.pack(fill="x")

    table_header = tk.Frame(table_header_wrap, bg=SIDEBAR, height=36)
    table_header.pack(side="left", fill="x", expand=True)
    table_header.pack_propagate(False)

    tk.Frame(table_header_wrap, bg=SIDEBAR, width=18, height=36).pack(side="right")  # Scrollbar spacer

    # Scrollable canvas for table rows
    canvas = tk.Canvas(table_outer, bg=CARD, highlightthickness=0)
    scrollbar = tk.Scrollbar(table_outer, orient="vertical", command=canvas.yview, width=18)
    books_container = tk.Frame(canvas, bg=CARD)

    books_container.bind(  # Update scroll area when rows change
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas_window = canvas.create_window((0, 0), window=books_container, anchor="nw")
    canvas.bind(  # Resize inner container width to match canvas
        "<Configure>",
        lambda e: canvas.itemconfig(canvas_window, width=e.width)
    )
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Track active tab and selected row
    valid_modes = {"all", "borrowed", "history"}
    selected_row_frame = {"widget": None, "default_bg": CARD}
    current_view_mode = {"mode": "all"}

    def apply_grid_columns(grid_frame, specs):  # Set column widths so header and rows align
        """Set uniform column weights and minimum widths for table alignment."""
        for col_idx in range(8):
            grid_frame.grid_columnconfigure(col_idx, weight=0, minsize=0, uniform="")
        for col_idx, (_, weight_val, min_w, _) in enumerate(specs):
            grid_frame.grid_columnconfigure(
                col_idx,
                weight=weight_val,
                minsize=min_w,
                uniform="table_cols"
            )

    def build_table_header(specs):  # Create column titles at the top of the table
        """Create header labels matching the active view's column layout."""
        for w in table_header.winfo_children():
            w.destroy()
        apply_grid_columns(table_header, specs)
        for col_idx, (col_name, _, _, anchor) in enumerate(specs):
            tk.Label(
                table_header,
                text=col_name,
                bg=SIDEBAR,
                fg=CARD,
                font=("Segoe UI", 9, "bold"),
                anchor=anchor,
                padx=8
            ).grid(row=0, column=col_idx, sticky="nsew", pady=7)

    def truncate_text(text, max_len):  # Shorten long text with "..."
        """Shorten long text values with ellipsis to prevent overflow."""
        text = str(text)
        return text if len(text) <= max_len else text[:max_len - 3] + "..."

    def parse_date_sort_key(date_val):  # Convert date string to date object for sorting
        """Parse DD/MM/YYYY or YYYY-MM-DD strings into date objects for sorting."""
        clean_str = member_helper.format_date_only(date_val, "")
        for fmt in ("%d/%m/%Y", "%Y-%m-%d"):
            try:
                return datetime.strptime(clean_str, fmt).date()
            except ValueError:
                continue
        return datetime.min.date()

    def get_borrowers_for_book(item_data):  # Get list of people currently borrowing this book
        """Return a cleaned list of active borrower names for a book."""
        raw_list = item_data.get("borrowers")
        if isinstance(raw_list, list) and raw_list:
            return [str(b).strip() for b in raw_list if str(b).strip()]
        raw_dates = item_data.get("borrow_dates")
        if isinstance(raw_dates, dict) and raw_dates:
            return [str(b).strip() for b in raw_dates.keys() if str(b).strip()]
        return []

    def update_book_details(item_data, mode="all"):  # Update bottom-left details card
        """
        Display selected book, borrowed book, or return history details
        in the bottom-left inspection card using match-case selection.
        """
        active_mode = mode if mode in valid_modes else "all"

        if item_data is None:  # Reset text when nothing is selected
            match active_mode:
                case "borrowed":
                    lbl_details_heading.config(text="📖  Borrowed Book Details")
                case "history":
                    lbl_details_heading.config(text="🕒  Return History Details")
                case _:
                    lbl_details_heading.config(text="📋  Book Details")

            lbl_details.config(
                text="No record selected.\n\nClick any row in the table on the right\nto inspect full book or history details.",
                fg=SUBTEXT
            )
            return

        match active_mode:
            case "history":  # Show return history details
                lbl_details_heading.config(text="🕒  Return History Details")
                return_dt = member_helper.format_date_only(item_data.get("return_date", "-"), "-")
                borrow_dt = member_helper.format_date_only(item_data.get("borrow_date", "-"), return_dt)
                borrower_who = item_data.get("borrower", "-")
                mem_id = item_data.get("member_id") or member_helper.lookup_member_id_by_name(borrower_who)

                lbl_details.config(
                    text=(
                        f"Book ID:          {item_data.get('id', '')}\n"
                        f"Title:               {item_data.get('title', '')}\n"
                        f"Author:           {item_data.get('author', '')}\n"
                        f"Category:       {item_data.get('category', '')}\n"
                        f"Member ID:     {mem_id}\n"
                        f"Borrowed By:   {borrower_who}\n"
                        f"Borrow Date:   {borrow_dt}\n"
                        f"Return Date:   {return_dt}"
                    ),
                    fg=TEXT
                )
            case "borrowed":  # Show borrowed book details + borrower names & dates
                lbl_details_heading.config(text="📖  Borrowed Book Details")
                qty = data_manager.get_book_qty(item_data)
                borrowed_qty = int(item_data.get("borrowed_quantity", 0))
                status = item_data.get("status", "Available")
                borrowers_list = get_borrowers_for_book(item_data)
                borrow_dates_map = item_data.get("borrow_dates") if isinstance(item_data.get("borrow_dates"), dict) else {}

                if borrowers_list:
                    borrower_lines = []
                    for name in borrowers_list:
                        mem_id = member_helper.lookup_member_id_by_name(name)
                        raw_date = borrow_dates_map.get(name, "-")
                        b_date = member_helper.format_date_only(raw_date, "-")
                        date_suffix = f" ({b_date})" if b_date and b_date != "-" else ""

                        if mem_id and mem_id != "Not Linked":
                            borrower_lines.append(f"  • {mem_id} - {name}\n{date_suffix}")
                        else:
                            borrower_lines.append(f"  • {name}\n{date_suffix}")

                    borrowers_block = "Borrower:\n" + "\n".join(borrower_lines)
                else:
                    borrowers_block = "Borrower:\n  • None"

                lbl_details.config(
                    text=(
                        f"Book ID:          {item_data.get('id', '')}\n"
                        f"Title:               {item_data.get('title', '')}\n"
                        f"Author:           {item_data.get('author', '')}\n"
                        f"Category:       {item_data.get('category', '')}\n"
                        f"Available:        {qty} copy/copies\n"
                        f"Borrowed:        {borrowed_qty} copy/copies\n"
                        f"Status:            {status}\n"
                        f"{borrowers_block}"
                    ),
                    fg=TEXT
                )
            case _:  # Show general book details
                qty = data_manager.get_book_qty(item_data)
                borrowed_qty = int(item_data.get("borrowed_quantity", 0))
                status = item_data.get("status", "Available")

                lbl_details_heading.config(text="📋  Book Details")
                lbl_details.config(
                    text=(
                        f"Book ID:          {item_data.get('id', '')}\n"
                        f"Title:               {item_data.get('title', '')}\n"
                        f"Author:           {item_data.get('author', '')}\n"
                        f"Category:       {item_data.get('category', '')}\n"
                        f"Available:        {qty} copy/copies\n"
                        f"Borrowed:        {borrowed_qty} copy/copies\n"
                        f"Status:            {status}"
                    ),
                    fg=TEXT
                )

    def select_row(row_frame, orig_bg, item_data, mode=None):  # Highlight clicked row and fill Book ID
        """Highlight the clicked table row and auto-fill the Book ID input."""
        active_mode = mode if mode is not None else current_view_mode["mode"]

        # Reset previous selected row color
        if selected_row_frame["widget"] is not None and selected_row_frame["widget"].winfo_exists():
            prev = selected_row_frame["widget"]
            prev_bg = selected_row_frame["default_bg"]
            prev.config(bg=prev_bg)
            for child in prev.winfo_children():
                child.config(bg=prev_bg)

        # Highlight new selected row
        highlight_bg = "#E3EAD9"
        row_frame.config(bg=highlight_bg)
        for child in row_frame.winfo_children():
            child.config(bg=highlight_bg)

        selected_row_frame["widget"] = row_frame
        selected_row_frame["default_bg"] = orig_bg

        if active_mode != "history":  # Auto-fill Book ID input box
            entry_book_id.delete(0, tk.END)
            entry_book_id.insert(0, item_data.get("id", ""))

        update_book_details(item_data, mode=active_mode)

    def create_book_row(idx, item_data, col_specs, mode):  # Build one clickable table row
        """Build a clickable row widget inside the scrollable table body."""
        row_bg = CARD if idx % 2 == 0 else FIELD_BG  # Alternate row colors
        book_id = item_data.get("id", "")

        row_frame = tk.Frame(books_container, bg=row_bg, cursor="hand2")
        row_frame.pack(fill="x")
        apply_grid_columns(row_frame, col_specs)

        if mode == "history":  # Columns for return history view
            ret_date = member_helper.format_date_only(item_data.get("return_date", "-"), "-")
            bor_date = member_helper.format_date_only(item_data.get("borrow_date", "-"), ret_date)
            b_name = item_data.get("borrower", "-")
            b_id = item_data.get("member_id") or member_helper.lookup_member_id_by_name(b_name)
            borrower_display = f"{b_id} - {b_name}" if b_id and b_id != "Not Linked" else b_name

            row_cells = [
                (book_id, "center", SIDEBAR, ("Segoe UI", 9, "bold")),
                (truncate_text(item_data.get("title", ""), 25), "w", TEXT, ("Segoe UI", 9)),
                (truncate_text(borrower_display, 18), "w", SIDEBAR, ("Segoe UI", 9, "bold")),
                (bor_date, "center", SUBTEXT, ("Segoe UI", 9)),
                (ret_date, "center", BROWN, ("Segoe UI", 9, "bold"))
            ]
        else:  # Columns for book list views
            qty = data_manager.get_book_qty(item_data)
            status_col = item_data.get("status", "Available")
            status_color = PRIMARY if status_col.lower() == "available" and qty > 0 else "#8B4D42"

            row_cells = [
                (book_id, "center", SIDEBAR, ("Segoe UI", 9, "bold")),
                (truncate_text(item_data.get("title", ""), 26), "w", TEXT, ("Segoe UI", 9)),
                (truncate_text(item_data.get("author", ""), 18), "w", SUBTEXT, ("Segoe UI", 9)),
                (truncate_text(item_data.get("category", ""), 13), "w", SUBTEXT, ("Segoe UI", 9)),
                (str(qty), "center", TEXT, ("Segoe UI", 9, "bold")),
                (status_col, "center", status_color, ("Segoe UI", 9, "bold"))
            ]

        # Create cell labels and bind click events
        for col_idx, (val, anchor, fg_col, fnt) in enumerate(row_cells):
            cell = tk.Label(
                row_frame,
                text=val,
                bg=row_bg,
                fg=fg_col,
                font=fnt,
                anchor=anchor,
                padx=8,
                pady=9
            )
            cell.grid(row=0, column=col_idx, sticky="nsew")
            cell.bind(
                "<Button-1>",
                lambda e, rf=row_frame, bg=row_bg, bk=item_data, m=mode: select_row(rf, bg, bk, m)
            )

        row_frame.bind(
            "<Button-1>",
            lambda e, rf=row_frame, bg=row_bg, bk=item_data, m=mode: select_row(rf, bg, bk, m)
        )

        tk.Frame(books_container, bg=BORDER, height=1).pack(fill="x")  # Row divider line

    def render_table(records_list, mode="all"):  # Clear and redraw table rows
        """Clear existing rows and render the table for the active tab."""
        current_view_mode["mode"] = mode
        selected_row_frame["widget"] = None
        for widget in books_container.winfo_children():
            widget.destroy()

        is_history = (mode == "history")

        if is_history:  # History column layout
            col_specs = [
                ("ID", 1, 55, "center"),
                ("Title", 4, 175, "w"),
                ("Borrower", 2, 105, "w"),
                ("Borrow Date", 2, 105, "center"),
                ("Return Date", 2, 105, "center")
            ]
        else:  # Books column layout
            col_specs = [
                ("ID", 1, 55, "center"),
                ("Title", 4, 185, "w"),
                ("Author", 3, 125, "w"),
                ("Category", 2, 95, "w"),
                ("Qty", 1, 50, "center"),
                ("Status", 2, 85, "center")
            ]

        build_table_header(col_specs)

        label_word = "return record(s)" if is_history else "book(s)"
        lbl_count.config(text=f"Showing {len(records_list)} {label_word}  •  Click any row for details")

        if not records_list:  # Show message if list is empty
            tk.Label(
                books_container,
                text="No records available.",
                bg=CARD,
                fg=SUBTEXT,
                font=FONT
            ).pack(pady=35)
            return

        for idx, item_data in enumerate(records_list):
            create_book_row(idx, item_data, col_specs, mode)

        canvas.yview_moveto(0)  # Scroll back to top

    # ---------------------------------
    # ACTIVE TAB BUTTON STYLE
    # ---------------------------------
    tab_buttons = {}

    def set_active_tab(active_name):  # Style active tab button as sunken
        """Highlight the selected filter tab button."""
        for name, button in tab_buttons.items():
            if name == active_name:
                button.config(
                    relief="sunken",
                    bd=3,
                    highlightthickness=2,
                    highlightbackground="#C8D2C8",
                    highlightcolor="#C8D2C8",
                    pady=3
                )
            else:
                button.config(
                    relief="flat",
                    bd=0,
                    highlightthickness=0,
                    pady=4
                )

    # ---------------------------------
    # TABLE VIEW SWITCHERS
    # ---------------------------------
    def load_all_books():  # Show all books sorted by category and ID
        """Load all books sorted by category and Book ID."""
        set_active_tab("All Books")
        lbl_list_title.config(text="📚  Available & Registered Books (Ordered by Category)")
        books = data_manager.read_books()
        sorted_books = sorted(
            books,
            key=lambda b: (
                str(b.get("category", "")).strip().lower(),
                str(b.get("id", "")).strip().lower()
            )
        )
        render_table(sorted_books, mode="all")
        update_book_details(None, mode="all")

    def show_borrowed_books():  # Show only books currently borrowed out, ordered by category
        """Filter and display currently borrowed books sorted by category and Book ID."""
        set_active_tab("Borrowed")
        lbl_list_title.config(text="📖  Currently Borrowed Books (Ordered by Category)")
        books = data_manager.read_books()
        borrowed = [
            b for b in books
            if int(b.get("borrowed_quantity", 0)) > 0 or len(get_borrowers_for_book(b)) > 0
        ]
        sorted_borrowed = sorted(
            borrowed,
            key=lambda b: (
                str(b.get("category", "")).strip().lower(),
                str(b.get("id", "")).strip().lower()
            )
        )
        render_table(sorted_borrowed, mode="borrowed")
        if sorted_borrowed:
            update_book_details(sorted_borrowed[0], mode="borrowed")
        else:
            update_book_details(None, mode="borrowed")
            messagebox.showinfo("Borrowed Books", "There are currently no borrowed books!", parent=content)

    def show_return_history():  # Show past return records sorted newest first
        """Load and display return history sorted from newest to oldest."""
        set_active_tab("History")
        lbl_list_title.config(text="🕒  Book Return History (Newest to Oldest)")
        history = data_manager.view_return_history()
        sorted_history = sorted(
            history,
            key=lambda r: (
                parse_date_sort_key(r.get("return_date")),
                parse_date_sort_key(r.get("borrow_date"))
            ),
            reverse=True
        )
        render_table(sorted_history, mode="history")
        if sorted_history:
            update_book_details(sorted_history[0], mode="history")
        else:
            update_book_details(None, mode="history")
            messagebox.showinfo("Return History", "No return history available!", parent=content)

    # ---------------------------------
    # BORROW & RETURN ACTIONS (BY MEMBER ID)
    # ---------------------------------
    def perform_borrow():  # Borrow a book after checking IDs and stock
        """
        Validate Book ID and Member ID, check book availability and
        duplicate loans, then save the updated borrow record.
        """
        book_id = entry_book_id.get().strip().upper()
        member_id = entry_member_id.get().strip().upper()

        # Check if Book ID is empty
        if not book_id:
            messagebox.showerror(
                "Missing Information",
                "Please enter or select a Book ID first.",
                parent=content
            )
            entry_book_id.focus()
            return

        # Check Book ID format (e.g., CLA001 or CO001)
        if not re.fullmatch(r"[A-Z]{2,3}\d{3}", book_id):
            messagebox.showerror(
                "Invalid Book ID",
                "Book ID must follow the format like 'CLA001' or 'CO001' (2-3 letters followed by 3 digits).",
                parent=content
            )
            entry_book_id.focus()
            return

        # Check if Book ID exists in library_data.json
        books = data_manager.read_books()
        book = data_manager.find_book_by_id(books, book_id)

        if book is None:
            messagebox.showerror(
                "Book ID Does Not Exist",
                f"Book ID '{book_id}' does not exist in library_data.json.",
                parent=content
            )
            entry_book_id.focus()
            return

        # Check if Member ID is empty
        if not member_id:
            messagebox.showerror(
                "Missing Information",
                "Please enter a Member ID (e.g., M001).",
                parent=content
            )
            entry_member_id.focus()
            return

        # Check Member ID format (e.g., M001)
        if not re.fullmatch(r"M\d{3}", member_id):
            messagebox.showerror(
                "Invalid Member ID",
                "Member ID must follow the format 'M001' (letter 'M' followed by 3 digits).",
                parent=content
            )
            entry_member_id.focus()
            return

        # Check if Member ID exists in member_data.json
        member = member_helper.find_member_by_id(member_id)
        if member is None:
            messagebox.showerror(
                "Member ID Does Not Exist",
                f"Member ID '{member_id}' does not exist in member_data.json.",
                parent=content
            )
            entry_member_id.focus()
            return

        # Check if book has available copies
        current_qty = data_manager.get_book_qty(book)
        status_text = str(book.get("status", "")).strip().lower()
        if current_qty <= 0 or status_text == "borrowed":
            messagebox.showerror(
                "Book Out of Stock",
                f"Cannot borrow '{book.get('title', '')}' ({book_id}).\n\n"
                "All copies have been borrowed out (0 copies available).",
                parent=content
            )
            return

        member_name = member_helper.normalize_text(member.get("name", ""))
        if not member_name:
            messagebox.showerror(
                "Invalid Member Record",
                f"Member '{member_id}' does not have a valid name saved.",
                parent=content
            )
            return

        # Create borrowers list and borrow_dates dict if missing
        if "borrowers" not in book or not isinstance(book["borrowers"], list):
            book["borrowers"] = []

        if "borrow_dates" not in book or not isinstance(book["borrow_dates"], dict):
            book["borrow_dates"] = {}

        # Stop if member already borrowed this book
        if member_name.lower() in [b.lower() for b in book["borrowers"]]:
            messagebox.showerror(
                "Duplicate Borrow",
                f"{member_name} ({member_id}) has already borrowed a copy of '{book['title']}'.",
                parent=content
            )
            return

        # Update stock, borrowed count, borrower name, date, and status
        today_date = datetime.now().strftime("%d/%m/%Y")
        new_qty = current_qty - 1
        book["quantity"] = new_qty
        book["borrowed_quantity"] = int(book.get("borrowed_quantity", 0)) + 1
        book["borrowers"].append(member_name)
        book["borrow_dates"][member_name] = today_date
        book["status"] = data_manager.determine_status(new_qty)

        # Save to file and refresh screen
        if data_manager.save_books(books):
            messagebox.showinfo(
                "Borrow Successful",
                f"Book '{book['title']}' borrowed successfully!\n\n"
                f"Member ID: {member_id}\n"
                f"Member Name: {member_name}\n"
                f"Borrow Date: {today_date}\n"
                f"Available copies left: {new_qty}",
                parent=content
            )
            entry_book_id.delete(0, tk.END)
            entry_member_id.delete(0, tk.END)
            if current_view_mode["mode"] == "borrowed":
                show_borrowed_books()
                update_book_details(book, mode="borrowed")
            else:
                load_all_books()
                update_book_details(book, mode="all")

    def perform_return():  # Return a borrowed book and save return history
        """
        Validate Book ID and Member ID, confirm return,
        restore book stock, and record return history.
        """
        book_id = entry_book_id.get().strip().upper()
        member_id = entry_member_id.get().strip().upper()

        # Check if Book ID is empty
        if not book_id:
            messagebox.showerror(
                "Missing Information",
                "Please select a book or enter the Book ID to return.",
                parent=content
            )
            entry_book_id.focus()
            return

        # Check Book ID format
        if not re.fullmatch(r"[A-Z]{2,3}\d{3}", book_id):
            messagebox.showerror(
                "Invalid Book ID",
                "Book ID must follow the format like 'CLA001' or 'CO001' (2-3 letters followed by 3 digits).",
                parent=content
            )
            entry_book_id.focus()
            return

        # Check if book exists and has borrowed copies
        books = data_manager.read_books()
        book = data_manager.find_book_by_id(books, book_id)

        if book is None:
            messagebox.showerror(
                "Book ID Does Not Exist",
                f"Book ID '{book_id}' does not exist in the library records.",
                parent=content
            )
            entry_book_id.focus()
            return

        borrowed_qty = int(book.get("borrowed_quantity", 0))
        if borrowed_qty <= 0:
            messagebox.showerror(
                "Return Error",
                f"'{book['title']}' ({book_id}) has no borrowed copies to return.",
                parent=content
            )
            return

        # Check if Member ID is empty
        if not member_id:
            messagebox.showerror(
                "Missing Information",
                "Please enter a Member ID (e.g., M001) to return the book.",
                parent=content
            )
            entry_member_id.focus()
            return

        # Check Member ID format (e.g., M001)
        if not re.fullmatch(r"M\d{3}", member_id):
            messagebox.showerror(
                "Invalid Member ID",
                "Member ID must follow the format 'M001' (letter 'M' followed by 3 digits).",
                parent=content
            )
            entry_member_id.focus()
            return

        # Check if Member ID exists in member_data.json
        member = member_helper.find_member_by_id(member_id)
        if member is None:
            messagebox.showerror(
                "Member ID Does Not Exist",
                f"Member ID '{member_id}' does not exist in member_data.json.",
                parent=content
            )
            entry_member_id.focus()
            return

        borrowers_list = book.get("borrowers", [])
        borrow_dates = book.get("borrow_dates", {})
        resolved_member_id = member_id

        # Match member against the book's borrower list
        member_name = member_helper.normalize_text(member.get("name", ""))
        found_idx = next(
            (i for i, b in enumerate(borrowers_list) if b.lower() == member_name.lower()),
            None
        )
        if found_idx is None:
            messagebox.showerror(
                "Borrower Not Found",
                f"{member_name} ({member_id}) is not listed as a borrower for '{book['title']}'.",
                parent=content
            )
            return

        matched_borrower = borrowers_list.pop(found_idx)

        # Get original borrow date for this borrower
        today_date = datetime.now().strftime("%d/%m/%Y")
        matched_borrow_date = today_date
        if isinstance(borrow_dates, dict) and matched_borrower in borrow_dates:
            matched_borrow_date = member_helper.format_date_only(
                borrow_dates.pop(matched_borrower),
                today_date
            )

        # Ask user to confirm return
        confirm = messagebox.askyesno(
            "Confirm Return",
            f"Book: '{book['title']}' ({book_id})\n"
            f"Borrower: {matched_borrower}"
            f"{f' ({resolved_member_id})' if resolved_member_id and resolved_member_id != 'Not Linked' else ''}\n\n"
            "Are you sure you want to return this book?",
            parent=content
        )
        if not confirm:
            return

        # Add 1 back to stock and reduce borrowed count
        new_qty = data_manager.get_book_qty(book) + 1
        book["quantity"] = new_qty
        book["borrowed_quantity"] = borrowed_qty - 1
        book["status"] = data_manager.determine_status(new_qty)

        # Save updated book data and log return history
        if data_manager.save_books(books):
            data_manager.save_return_history(book, matched_borrower, matched_borrow_date, resolved_member_id)
            messagebox.showinfo(
                "Return Successful",
                f"Book '{book['title']}' returned successfully!\n\n"
                f"Returned By: {matched_borrower}"
                f"{f' ({resolved_member_id})' if resolved_member_id and resolved_member_id != 'Not Linked' else ''}\n"
                f"Available copies left: {new_qty}",
                parent=content
            )
            entry_book_id.delete(0, tk.END)
            entry_member_id.delete(0, tk.END)
            load_all_books()
            update_book_details(book, mode="all")

    # Borrow and Return buttons
    btn_borrow = tk.Button(
        action_btn_row,
        text="Borrow Book",
        command=perform_borrow,
        bg=PRIMARY,
        fg=CARD,
        activebackground=PRIMARY_HOVER,
        activeforeground=CARD,
        font=("Segoe UI", 10, "bold"),
        relief="raised",
        bd=1,
        pady=7,
        cursor="hand2"
    )
    btn_borrow.pack(side="left", expand=True, fill="x", padx=(0, 5))

    btn_return = tk.Button(
        action_btn_row,
        text="Return Book",
        command=perform_return,
        bg=BROWN,
        fg=CARD,
        activebackground="#735A38",
        activeforeground=CARD,
        font=("Segoe UI", 10, "bold"),
        relief="raised",
        bd=1,
        pady=7,
        cursor="hand2"
    )
    btn_return.pack(side="left", expand=True, fill="x", padx=(5, 0))

    # ---------------------------------
    # TABLE VIEW SWITCHERS
    # ---------------------------------
    for label, cmd, col in [  # Create top-right filter buttons
        ("All Books", load_all_books, PRIMARY),
        ("Borrowed", show_borrowed_books, BROWN),
        ("History", show_return_history, SIDEBAR)
    ]:
        btn = tk.Button(
            filter_bar,
            text=label,
            command=cmd,
            bg=col,
            fg=CARD,
            activebackground=PRIMARY_HOVER,
            activeforeground=CARD,
            font=("Segoe UI", 8, "bold"),
            relief="flat",
            bd=0,
            highlightthickness=0,
            padx=10,
            pady=4,
            cursor="hand2"
        )
        btn.pack(side="left", padx=(4, 0))
        tab_buttons[label] = btn

    # Load all books when the page first opens
    load_all_books()
