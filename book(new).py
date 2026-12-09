
import tkinter as tk#thinter is phyton library use to create gui
from tkinter import messagebox, ttk#messagebox is display


# =====================================
# PARENT CLASS - BOOK MODULE
# =====================================

class BookModuleBase:
    """Provides common operations for book management."""

    @staticmethod
    def safe_int(value, default=0):
        # Safely convert values into integers.
        try:
            return int(value)
        except (ValueError, TypeError):#if error return default
            return default

    @staticmethod
    def find_book(books, book_id):
        # Search for a book using its ID.
        target_id = str(book_id).strip().upper()

        for book in books:
            if str(book.get("id", "")).strip().upper() == target_id:#return quantity else return empty
                return book

        return None


# =====================================
# CHILD CLASS - BOOK REGISTRATION
# Inherits from BookModuleBase
# =====================================

class BookRegistrationHelper(BookModuleBase):

    def generate_book_id(self, books, category):
        """Generate a unique ID based on the book category."""

        prefix = category.strip()[:3].upper()
        existing_numbers = []

        for book in books:
            book_id = str(book.get("id", ""))

            if book_id.startswith(prefix) and book_id[3:].isdigit():
                existing_numbers.append(int(book_id[3:]))#boookidstartwith eg:pro com after 3 digits is num then will be stored

        next_number = max(existing_numbers) + 1 if existing_numbers else 1 #if empty start with 1

        return f"{prefix}{next_number:03d}"#auto add 00


# =====================================
# REGISTER BOOK
# =====================================

def show_register_book(shared):

    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    data_manager = shared["data_manager"]
    styled_button = shared["styled_button"]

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
    PRIMARY = shared["PRIMARY"]
    BROWN = shared["BROWN"]

    clear_content() #clear all first

    page_header(
        "Book Registration",
        "Register, update, delete, search and display book records."
    )#display title the largest

    # Read book records from the JSON file.
    books = data_manager.read_books()

    # Create an object from the child class.
    book_helper = BookRegistrationHelper()

    main_frame = tk.Frame(content, bg=BG)
    main_frame.pack(fill="both", expand=True)#cretae main_frame in content fill in the remaining screen

    # =====================================
    # LEFT: BOOK FORM
    # =====================================

    form_frame = tk.Frame(#formframe is that one  the left hand side have register borrow and else /tk frame is container use to input field/label,entry and button
        main_frame,#main frame is  frame's parent, form frame put inside main frame
        bg=CARD,#backgound
        highlightbackground=BORDER,#frame colour
        highlightthickness=1,#set frame thickness
        width=310
    )
    form_frame.pack(side="left", fill="y", padx=(0, 18))# y is vertical x is horizontal,(0.18) use to makesure have space
    form_frame.pack_propagate(False)#prevent auto size adjustment

    tk.Label(#tkinter widgetgs used to display text in gui
        form_frame,#label put in form frame
        text="📚  Book Information",#display this
        bg=CARD,#background color
        fg=SIDEBAR,#foreground color,dark green
        font=CARD_TITLE_FONT#set word size and style
    ).pack(anchor="w", padx=20, pady=(16, 3))#at west left hand side align,e=right,n=upstaire,s=down,c=center

    tk.Label(
        form_frame,
        text="Enter book details below.",#display enter bookid
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=20, pady=(0, 10))#padx is left and right have distance 20pixel pady up10 down4

    # FORM VARIABLES
    book_id_var = tk.StringVar()#stringvar is use to save string
    title_var = tk.StringVar()#save book title
    author_var = tk.StringVar()#save author
    category_var = tk.StringVar()
    quantity_var = tk.StringVar()
    search_var = tk.StringVar()#save search keyword

    sort_by_var = tk.StringVar(value="Book ID")#default sorting option to bookid ,can sort by choosing whatever u want eg book tiktle author name
    order_var = tk.StringVar(value="Ascending")

    def create_field(label, variable, readonly=False):

        tk.Label(
            form_frame,#use to input field
            text=label,
            font=("Segoe UI", 10, "bold"),
            bg=CARD,
            fg=TEXT
        ).pack(anchor="w", padx=20, pady=(6, 2))#pack use to arrange widget

        entry = tk.Entry(
            form_frame,
            textvariable=variable,
            font=FONT,
            bg="#EAE6DB" if readonly else FIELD_BG, #readonly only can see cnt change if normal can
            fg=SIDEBAR if readonly else TEXT,
            relief="solid",
            bd=1,
            state="readonly" if readonly else "normal",#y need readonly bcs system auto generate id cnt change it randomly
            readonlybackground="#EAE6DB"
        )

        entry.pack(fill="x", padx=20, ipady=5)
        return entry

    id_entry = create_field(
        "Book ID (Auto Generated)",
        book_id_var,
        readonly=True
    )

    create_field("Book Title", title_var)
    create_field("Author Name", author_var)

    # CATEGORY DROPDOWN
    tk.Label(
        form_frame,
        text="Book Category",
        font=("Segoe UI", 10, "bold"),
        bg=CARD,
        fg=TEXT
    ).pack(anchor="w", padx=20, pady=(6, 2))

    category_options = [
        "Fantasy",
        "Programming",
        "Classic",
        "Comic",
        "Novel",
        "Science",
        "History",
        "Others"
    ]

    category_dropdown = ttk.Combobox(#use to create display dropdown choice
        form_frame,
        textvariable=category_var,
        values=category_options,
        font=FONT,
        state="readonly"#cnt random input
    )
    category_dropdown.pack(fill="x", padx=20, ipady=4)

    create_field("Available Quantity", quantity_var)

    # GENERATE BOOK ID USING THE CHILD CLASS
    def generate_book_id(category):
        return book_helper.generate_book_id(books, category)#system use gbi from book_helper n pass exisiting record n selected category generatebookid

    # =====================================
    # RIGHT: BOOK TABLE
    # =====================================

    table_frame = tk.Frame(
        main_frame,#table frame in main frame
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1
    )
    table_frame.pack(side="left", fill="both", expand=True)

    header = tk.Frame(table_frame, bg=CARD)
    header.pack(fill="x", padx=18, pady=(16, 8))

    tk.Label(#seperate header to grp the table tittle n book count make gui layout
        header,
        text="Book Records",
        font=CARD_TITLE_FONT,
        bg=CARD,
        fg=SIDEBAR
    ).pack(anchor="w")

    count_label = tk.Label(
        header,
        text="Total books: 0",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    )
    count_label.pack(anchor="w", pady=(2, 6))

    # SEARCH BAR
    search_frame = tk.Frame(table_frame, bg=CARD)
    search_frame.pack(fill="x", padx=18, pady=(0, 10))

    # SORT OPTIONS
    sort_frame = tk.Frame(table_frame, bg=CARD)
    sort_frame.pack(fill="x", padx=18, pady=(0, 10))

    tk.Label(
        sort_frame,
        text="Sort By:",
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 9, "bold")
    ).pack(side="left", padx=(0, 5))

    sort_by_dropdown = ttk.Combobox(#choose sort by id category author category
        sort_frame,
        textvariable=sort_by_var,
        values=["Book ID", "Book Title", "Author", "Category"],
        state="readonly",
        width=13,
        font=SMALL_FONT
    )
    sort_by_dropdown.pack(side="left", padx=(0, 12))

    tk.Label(
        sort_frame,
        text="Order:",
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 9, "bold")
    ).pack(side="left", padx=(0, 5))

    order_dropdown = ttk.Combobox(
        sort_frame,
        textvariable=order_var,
        values=["Ascending", "Descending"],
        state="readonly",
        width=13,
        font=SMALL_FONT
    )
    order_dropdown.pack(side="left", padx=(0, 10))

    styled_button(
        sort_frame,#button at whr
        "Sort",#button display word
        lambda: refresh_table(search_var.get())#delay the function call until the user clicks the Sort button
    ).pack(side="left")

    search_entry = tk.Entry(
        search_frame,
        textvariable=search_var,
        font=FONT,
        bg=FIELD_BG,
        fg=TEXT,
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

    # TREEVIEW STYLE
    style = ttk.Style()#customize appearance of ttk，treeview use to display book information
    style.theme_use("clam")#title that provide by tkinter

    style.configure(#configure the appearance of widget
        "Book.Treeview",
        background=CARD,
        foreground=TEXT,
        fieldbackground=CARD,
        rowheight=32,
        font=("Segoe UI", 10),
        borderwidth=0
    )

    style.configure(
        "Book.Treeview.Heading",
        background=SIDEBAR,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=8,
        relief="flat"
    )

    style.map(
        "Book.Treeview.Heading",
        background=[("active", PRIMARY)],#when mouse active 
        foreground=[("active", "white")]#when mouse point that title the background color
    )

    style.map(
        "Book.Treeview",
        background=[("selected", "#DCE6D6")],
        foreground=[("selected", SIDEBAR)]#textcolor
    )

    tree_frame = tk.Frame(table_frame, bg=CARD)
    tree_frame.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=(0, 18)
    )

    columns = (
        "id",
        "title",
        "author",
        "category",
        "quantity",
        "borrowed",
        "status"
    )

    tree = ttk.Treeview(
        tree_frame,
        columns=columns,
        show="headings",
        style="Book.Treeview",
        selectmode="browse"
    )

    headings = {
        "id": ("Book ID", 75, "center"),#title width position
        "title": ("Book Title", 170, "w"),
        "author": ("Author", 130, "w"),
        "category": ("Category", 95, "center"),
        "quantity": ("Available", 75, "center"),
        "borrowed": ("Borrowed", 75, "center"),
        "status": ("Status", 85, "center")
    }

    for col, (heading, width, anchor) in headings.items():
        tree.heading(col, text=heading)
        tree.column(col, width=width, anchor=anchor)#forloop applies heading width and alignment

    scrollbar = ttk.Scrollbar(
        tree_frame,
        orient="vertical",
        command=tree.yview
    )
    tree.configure(yscrollcommand=scrollbar.set)

    tree.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # =====================================
    # REFRESH TABLE
    # =====================================

    def refresh_table(keyword=""):

        tree.delete(*tree.get_children())#delete all row before insert n update,dlt prevent duplicate row
        keyword = keyword.strip().lower()
        shown_count = 0

        # Match the selected sorting option with its dictionary key.
        sort_options = {
            "Book ID": "id",
            "Book Title": "title",
            "Author": "author",
            "Category": "category"
        }

        sort_key = sort_options.get(sort_by_var.get(), "id")

        sorted_books = sorted(
            books,
            key=lambda book: str(book.get(sort_key, "")).lower(),
            reverse=(order_var.get() == "Descending")
        )

        for book in sorted_books:

            book_id = str(book.get("id", ""))
            title = str(book.get("title", ""))
            author = str(book.get("author", ""))
            category = str(book.get("category", ""))

            searchable = f"{book_id} {title} {author} {category}".lower()#combine all into one searchable string

            if keyword and keyword not in searchable:
                continue

            # Use inherited safe_int() to handle invalid quantity values.
            available = book_helper.safe_int(book.get("quantity", 0))#avoid error when convertinmg into int
            borrowed = book_helper.safe_int(book.get("borrowed_quantity", 0))

            status = data_manager.determine_status(available)

            tree.insert(
                "",
                "end",
                values=(
                    book_id,
                    title,
                    author,
                    category,
                    available,
                    borrowed,
                    status
                )
            )

            shown_count += 1

        count_label.config(
            text=f"Total books: {len(books)}  |  Showing: {shown_count}"
        )

    # =====================================
    # VALIDATE FORM
    # =====================================

    def validate_form(allow_zero=False):#check user input is valid before register or update book

        title = " ".join(title_var.get().split())#remove unnecessary space
        author = " ".join(author_var.get().split())
        category = category_var.get().strip()
        quantity_text = quantity_var.get().strip()

        # Check whether all required fields are completed.
        if not all([title, author, category, quantity_text]):

            messagebox.showerror(
                "Missing Information",
                "Please fill in all fields."
            )
            return None

        if len(title) < 2:

            messagebox.showerror(
                "Invalid Title",
                "Book Title must be at least 2 characters long."
            )
            return None

        if not any(ch.isalpha() for ch in author):

            messagebox.showerror(
                "Invalid Author",
                "Author Name must contain alphabetic characters."
            )
            return None

        # Handle invalid quantity input.
        try:
            quantity = int(quantity_text)

        except (ValueError, TypeError):

            messagebox.showerror(
                "Invalid Quantity",
                "Quantity must be a whole number."
            )
            return None

        minimum = 0 if allow_zero else 1

        if quantity < minimum:

            messagebox.showerror(
                "Invalid Quantity",
                f"Quantity must be at least {minimum}."
            )
            return None

        return {
            "title": title,
            "author": author,
            "category": category,
            "quantity": quantity
        }

    # =====================================
    # CLEAR FORM
    # =====================================

    def clear_form():

        book_id_var.set("")
        title_var.set("")
        author_var.set("")
        category_var.set("")
        quantity_var.set("")

        id_entry.config(state="readonly")#read only book id
        category_dropdown.config(state="readonly")#choose from the dropdown

        if tree.selection():
            tree.selection_remove(tree.selection())

    # =====================================
    # REGISTER BOOK
    # =====================================

    def register_book():

        data = validate_form()

        if data is None:
            return

        selected_id = book_id_var.get().strip().upper()

        # Prevent duplicate Book IDs.
        if selected_id and book_helper.find_book(books, selected_id):

            messagebox.showerror(
                "Book ID Already Exists",
                f"Book ID '{selected_id}' already exists.\n"
                "Click 'Clear Form' before registering a new book."
            )
            return

        # Check for duplicate books using title, author and category.
        duplicate_book = next(
            (
                b for b in books
                if str(b.get("title", "")).strip().lower() == data["title"].lower()#check in data it is exist
                and str(b.get("author", "")).strip().lower() == data["author"].lower()
                and str(b.get("category", "")).strip().lower() == data["category"].lower()
            ),
            None
        )

        if duplicate_book is not None:

            messagebox.showerror(
                "Duplicate Book",
                f"'{data['title']}' by {data['author']} "
                f"already exists under ID '{duplicate_book.get('id', '')}'."
            )
            return

        new_id = generate_book_id(data["category"])

        if book_helper.find_book(books, new_id):

            messagebox.showerror(
                "Duplicate Book ID",
                f"Generated Book ID '{new_id}' already exists in records."
            )
            return

        new_book = {
            "id": new_id,
            "title": data["title"],
            "author": data["author"],
            "category": data["category"],
            "quantity": data["quantity"],
            "borrowed_quantity": 0,#book just register
            "borrowers": [],
            "borrow_dates": {},
            "status": data_manager.determine_status(data["quantity"])
        }

        books.append(new_book)

        # Save the new record and roll back if saving fails.
        try:
            if data_manager.save_books(books):

                refresh_table(search_var.get())
                clear_form()

                messagebox.showinfo(
                    "Success",
                    f"Book registered successfully!\n\nBook ID: {new_id}"
                )

            else:
                books.remove(new_book)

        except (OSError, TypeError, ValueError) as err:

            if new_book in books:
                books.remove(new_book)

            messagebox.showerror(
                "Save Error",
                f"Unable to register the book.\n{err}"
            )

    # =====================================
    # SELECT BOOK
    # =====================================

    def select_book(event=None):

        selected = tree.selection()

        if not selected:
            return

        values = tree.item(selected[0], "values")

        book_id_var.set(values[0])
        title_var.set(values[1])
        author_var.set(values[2])
        category_var.set(values[3])
        quantity_var.set(str(values[4]))

        id_entry.config(state="readonly")

    tree.bind("<<TreeviewSelect>>", select_book)#bind to connect

    # =====================================
    # UPDATE BOOK
    # =====================================

    def update_book():

        data = validate_form(allow_zero=True)

        if data is None:
            return

        book_id = book_id_var.get().strip()

        if not book_id:

            messagebox.showerror(
                "Select Book",
                "Please select an existing book first."
            )
            return

        # Find the selected book using the inherited method.
        target_book = book_helper.find_book(books, book_id)

        if target_book is None:

            messagebox.showerror(
                "Not Found",
                "Book ID does not exist."
            )
            return

        old_values = target_book.copy()

        target_book["title"] = data["title"]
        target_book["author"] = data["author"]
        target_book["category"] = data["category"]
        target_book["quantity"] = data["quantity"]
        target_book["status"] = data_manager.determine_status(data["quantity"])

        # Restore old data if the update cannot be saved.
        try:
            if data_manager.save_books(books):

                refresh_table(search_var.get())
                clear_form()

                messagebox.showinfo(
                    "Success",
                    "Book updated successfully!"
                )

            else:
                target_book.clear()
                target_book.update(old_values)

        except (OSError, TypeError, ValueError) as err:

            target_book.clear()
            target_book.update(old_values)

            messagebox.showerror(
                "Update Error",
                f"Unable to update the book.\n{err}"
            )

    # =====================================
    # DELETE BOOK
    # =====================================

    def delete_book():

        book_id = book_id_var.get().strip()

        if not book_id:

            messagebox.showerror(
                "Select Book",
                "Please select a book first."
            )
            return

        # Find the selected book using the inherited method.
        target_book = book_helper.find_book(books, book_id)

        if target_book is None:

            messagebox.showerror(
                "Not Found",
                "Book ID does not exist."
            )
            return

        borrowed = book_helper.safe_int(
            target_book.get("borrowed_quantity", 0)
        )

        borrowers = target_book.get("borrowers", [])

        # Do not delete books with active borrowing records.
        if borrowed > 0 or borrowers:

            messagebox.showerror(
                "Cannot Delete",
                "This book still has active borrowing records.\n"
                "Please return the book first."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete '{target_book.get('title', '')}'?"
        )

        if not confirm:
            return

        index = books.index(target_book)
        books.remove(target_book)

        # Restore the record if saving the deletion fails.
        try:
            if data_manager.save_books(books):

                refresh_table(search_var.get())
                clear_form()

                messagebox.showinfo(
                    "Success",
                    "Book deleted successfully!"
                )

            else:
                books.insert(index, target_book)

        except (OSError, TypeError, ValueError) as err:

            books.insert(index, target_book)

            messagebox.showerror(
                "Delete Error",
                f"Unable to delete the book.\n{err}"
            )

    # =====================================
    # SEARCH BOOK
    # =====================================

    def search_book():

        refresh_table(search_var.get())

        if not tree.get_children():

            messagebox.showinfo(
                "Search Result",
                "No matching book record found."
            )

    # =====================================
    # DISPLAY ALL BOOKS
    # =====================================

    def display_all_books():

        search_var.set("")#clear search entry
        refresh_table()

    search_entry.bind(#bind return to search,user can search by pressing enter
        "<Return>",
        lambda event: search_book()
    )

    styled_button(
        search_frame,
        "Search",
        search_book
    ).pack(side="left", padx=(0, 5))

    styled_button(
        search_frame,
        "Display All",
        display_all_books,
        bg_color=BROWN,
        hover_color="#735A38"#when mouse touch the button
    ).pack(side="left")

    # =====================================
    # FORM BUTTONS
    # =====================================

    button_frame = tk.Frame(form_frame, bg=CARD)
    button_frame.pack(fill="x", padx=20, pady=(16, 10))

    button_frame.grid_columnconfigure(#first row
        0, weight=1, uniform="form_btns"
    )
    button_frame.grid_columnconfigure(
        1, weight=1, uniform="form_btns"
    )

    styled_button(
        button_frame,
        "Register Book",
        register_book
    ).grid(
        row=0, column=0, sticky="ew",
        padx=(0, 4), pady=4
    )

    styled_button(
        button_frame,
        "Update Book",
        update_book,
        bg_color=BROWN,
        hover_color="#735A38"
    ).grid(
        row=0, column=1, sticky="ew",
        padx=(4, 0), pady=4
    )

    styled_button(
        button_frame,
        "Delete Book",
        delete_book,
        bg_color="#8B4D42",
        hover_color="#713C34"
    ).grid(
        row=1, column=0, sticky="ew",
        padx=(0, 4), pady=4
    )

    tk.Button(
        button_frame,
        text="Clear Form",
        command=clear_form,
        bg="#EAE6DB",
        fg=SIDEBAR,
        activebackground=BORDER,
        font=("Segoe UI", 10, "bold"),
        relief="flat",
        bd=0,
        pady=7,
        cursor="hand2"
    ).grid(
        row=1, column=1, sticky="ew",
        padx=(4, 0), pady=4
    )

    # Display all book records when the page opens.
    refresh_table()

