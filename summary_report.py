import tkinter as tk
from fine_payment import load_json_file, parse_fine_date


def configure(shared):
    global content, clear_content, page_header
    global styled_button, data_manager
    global MEMBER_FILE, FINE_FILE, PAYMENT_HISTORY_FILE
    global BG, CARD, BORDER, SIDEBAR
    global CARD_TITLE_FONT, SUBTEXT, SMALL_FONT, PRIMARY

    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    styled_button = shared["styled_button"]
    data_manager = shared["data_manager"]

    MEMBER_FILE = shared["MEMBER_FILE"]
    FINE_FILE = shared["FINE_FILE"]
    PAYMENT_HISTORY_FILE = shared["PAYMENT_HISTORY_FILE"]

    BG = shared["BG"]
    CARD = shared["CARD"]
    BORDER = shared["BORDER"]
    SIDEBAR = shared["SIDEBAR"]
    CARD_TITLE_FONT = shared["CARD_TITLE_FONT"]
    SUBTEXT = shared["SUBTEXT"]
    SMALL_FONT = shared["SMALL_FONT"]
    PRIMARY = shared["PRIMARY"]

def show_fine_payment(shared):
    root = shared["root"]
    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    styled_button = shared["styled_button"]
    load_members = shared["load_members"]

    FINE_FILE = shared["FINE_FILE"]
    PAYMENT_HISTORY_FILE = shared["PAYMENT_HISTORY_FILE"]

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

    # =====================================
# SUMMARY & REPORT
# =====================================


def show_report(shared):
    configure(shared)

    clear_content()

    page_header(
        "Summary & Report",
        "View library management summaries and reports."
    )

    show_library_summary()

    
    
    
def show_library_summary():
    #load data
    books = data_manager.read_books()
    members = load_json_file(MEMBER_FILE)
    returns = data_manager.view_return_history()
    fines = load_json_file(FINE_FILE)

    """
    calculate useful summary
    books - registered books, available books, borrowed books, returned books
    members - registered members
    fines - issued fines, collected fines, outstanding fines
    """
    total_books = len(books)
    total_available = sum(b.get("quantity",0)for b in books)
    total_borrowed = sum(b.get("borrowed_quantity",0)for b in books)
    total_members = len(members)
    total_returns = len(returns)
    total_fines_issued = sum(f.get("fine_amount",0.00)for f in fines)
    total_fines_collected = sum(f.get("paid_amount",0.00)for f in fines)
    total_fines_outstanding = sum(f.get("balance",0.00)for f in fines)

    collection_rate = (total_fines_collected / total_fines_issued * 100) if total_fines_issued > 0 else 0.0

    clear_content()

    tk.Label(
    content,
    text="Library Summary",
    bg=BG,
    fg=SIDEBAR,
    font=("Segoe UI", 13, "bold")
    ).pack(anchor="w", pady=(10, 4))

    grid_box = tk.Frame(content, bg=BG)
    grid_box.pack(fill="x", pady=10)

    for col in range(4):
        grid_box.grid_columnconfigure(col, weight=1)

    for row in range(3):
        grid_box.grid_rowconfigure(row, weight=1)


    #create small boxes for calculated summary
    create_box(grid_box,str(total_books),"Registered books",0,0)
    create_box(grid_box,str(total_members),"Registered members",1,0)
    create_box(grid_box,str(total_available),"Available books",2,0)
    create_box(grid_box,str(total_borrowed),"Borrowed books",3,0)

    create_box(grid_box,str(total_fines_issued),"Fines issued",0,1)
    create_box(grid_box,str(total_fines_collected),"Fines collected",1,1)
    create_box(grid_box,str(total_fines_outstanding),"Fines outstanding",2,1)

    create_box(grid_box,str(total_returns),"Total returns",0,2)
    create_box(grid_box,str(f"{collection_rate:.2f}"),"Collection rate",1,2)

    #show detailed report button
    styled_button(content,"Show insights / detailed report",show_detailed_report).pack(anchor="w",pady=(20,0))
        

def show_detailed_report():
    #load data
    books = data_manager.read_books()
    members = load_json_file(MEMBER_FILE)
    returns = data_manager.view_return_history()
    fines = load_json_file(FINE_FILE)
    payments = load_json_file(PAYMENT_HISTORY_FILE)

    """
    Useful insights
    Most borrowed 3 books
    Longest borrowed duration for 3 books
    Out of stock books
    Outstanding members
    Most popular 3 category
    Top 3 booksworms
    """

    
    borrow_counts = {}
    for r in returns:
        title = r.get("title", "")
        if title:
            borrow_counts[title] = borrow_counts.get(title, 0) + 1

    most_borrowed_books = sorted(
        borrow_counts.items(),
        key=lambda item: item[1],
        reverse=True)[:3]


    outstanding_by_member = {}
    for f in fines:
        balance = float(f.get("balance", 0))
        if balance > 0:
            member_id = f.get("member_id", "")
            outstanding_by_member[member_id] = outstanding_by_member.get(member_id, 0) + balance

    outstanding_members = sorted(
        outstanding_by_member.items(),
        key=lambda item: item[1],
        reverse=True
        )

    
    out_of_stock = [b for b in books if data_manager.get_book_qty(b) == 0]

    durations = []
    for r in returns:
        b = parse_fine_date(r.get("borrow_date"))
        e = parse_fine_date(r.get("return_date"))
        if b and e:
            days = (e - b).days
            durations.append((r.get("title", ""), days))

    longest_durations = sorted(durations, key=lambda x: x[1], reverse=True)[:3]

    category_counts = {}
    for r in returns:
        cat = r.get("category", "")
        if cat:
            category_counts[cat] = category_counts.get(cat, 0) + 1
    
    if category_counts:
        top_categories = sorted(category_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    else:
        top_categories = ("None", 0)


    borrow_counts = {}
    for r in returns:
        name = r.get("borrower", "").strip()
        if name and name != "-":
            borrow_counts[name] = borrow_counts.get(name, 0) + 1

    top_borrowers = sorted(borrow_counts.items(), key=lambda x: x[1], reverse=True)[:3]
    # [("Ali", 8), ("Siti", 6), ("John", 4)]

    clear_content()
    page_header("Detailed Report","Library Insights")

    grid_frame = tk.Frame(content, bg=BG)
    grid_frame.pack(fill="x", pady=10)
    grid_frame.grid_columnconfigure(0, weight=1)
    grid_frame.grid_columnconfigure(1, weight=1)

    if most_borrowed_books:
        text_borrowed = "\n".join(f"{i+1}. {title} — {count} borrow(s)" for i, (title, count) in enumerate(most_borrowed_books))
    else:
        text_borrowed = "No borrow records yet."

    if longest_durations:
        text_durations = "\n".join(f"{i+1}. {title} — {days} day(s)" for i, (title, days) in enumerate(longest_durations))
    else:
        text_durations = "No completed borrows yet."

    if top_categories:
        text_categories = "\n".join(f"{i+1}. {cat} — {count} borrow(s)" for i, (cat, count) in enumerate(top_categories))
    else:
        text_categories = "No category data yet."

    if top_borrowers:
        text_borrowers = "\n".join(f"{i+1}. {name} — {count} borrow(s)" for i, (name, count) in enumerate(top_borrowers))
    else:
        text_borrowers = "No borrow records yet."

    if out_of_stock:
        text_stock = "\n".join(f"• {b.get('title', '')} ({b.get('id', '')})" for b in out_of_stock)
    else:
        text_stock = "All books are in stock."


    create_small_card("Most Borrowed Books (Top 3)", text_borrowed, parent=grid_frame).grid(row=0, column=0, sticky="nsew", padx=6, pady=6)
    create_small_card("Longest Borrow Durations (Top 3)", text_durations, parent=grid_frame).grid(row=0, column=1, sticky="nsew", padx=6, pady=6)
    create_small_card("Most Popular Categories (Top 3)", text_categories, parent=grid_frame).grid(row=1, column=0, sticky="nsew", padx=6, pady=6)
    create_small_card("Top 3 Bookworms", text_borrowers, parent=grid_frame).grid(row=1, column=1, sticky="nsew", padx=6, pady=6)
    create_small_card("Out of Stock Books", text_stock, parent=grid_frame).grid(row=2, column=0, columnspan=2, sticky="nsew", padx=6, pady=6)

    #show detailed report button
    styled_button(content,"Show summary",show_library_summary).pack(anchor="w",pady=(20,0))

class BaseCard(tk.Frame):
    def __init__(self, parent):
        super().__init__(
            parent, 
            bg=CARD, 
            highlightbackground=BORDER, 
            highlightthickness=1, 
        )

class StatCard(BaseCard):
    def __init__(self, parent, value, label):
        super().__init__(parent)  
        
        tk.Label(self, text=str(value), bg=CARD, fg=PRIMARY, font=("Segoe UI", 40, "bold")).pack(anchor="w", padx=18, pady=(18,4))
        tk.Label(self, text=label, bg=CARD, fg=SUBTEXT, font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=18, pady=(0,18))

class InfoCard(BaseCard):
    def __init__(self, parent, title, description):
        super().__init__(parent)  
        
        tk.Label(self, text=title, bg=CARD, fg=SIDEBAR, font=CARD_TITLE_FONT).pack(anchor="w", padx=20, pady=(12, 4))
        tk.Label(self, text=description, bg=CARD, fg=SUBTEXT, font=SMALL_FONT, justify="left").pack(anchor="w", padx=20, pady=(0, 15))


def create_small_card(title, description, parent=None):
    target = parent if parent is not None else content
    card = InfoCard(target, title, description)
    return card

def create_box(parent, value, label, columnNo, rowNo):
    card = StatCard(parent, value, label)
    card.grid(row=rowNo, column=columnNo, sticky="nsew", pady=15, ipady=15)

