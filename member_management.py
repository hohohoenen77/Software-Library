import tkinter as tk    #Import GUI Library as tk
from tkinter import messagebox, ttk
import json
import os   #Check if file exists
import re   #Regular Expression for validating email and phone number

# =====================================
# MEMBER MANAGEMENT 
# =====================================

"""
Member Management Class

Handles loading, saving and generating
member information.
"""
class MemberManager: 

    def __init__(self, member_file):
        self.__member_file = member_file

    def load_members(self):
        if not os.path.exists(self.__member_file):
            return []
        
        try:
            with open(self.__member_file, "r", encoding="utf-8") as file:
                data = json.load(file) #With can be used to open a file and automatically close it after the block of code is executed.

            #Check whether the data is a list
            if not isinstance(data, list):#isinstance() function is used to check if the data is a list or not.
                messagebox.showerror(
                    "File Error",
                    "Member data must be stored as a list."
                )
                return []

            # Check whether every member record is a dictionary
            for member in data:
                if not isinstance(member, dict):
                    messagebox.showerror(
                        "File Error",
                        "Invalid member record found in the file."
                    )
                    return []

            return data
        
        except (json.JSONDecodeError, OSError) as err:
            messagebox.showerror(
                "File Error",
                f"Failed to read member data: {err}"
            )
            return []

    def save_members(self, members):
        try:
            with open(self.__member_file, "w", encoding="utf-8") as file:
                json.dump(members, file, indent=4, ensure_ascii=False)
            return True
        
        except OSError as err:
            messagebox.showerror(
                "Save Error",
                f"Unable to save member information: {err}"
            )
            return False

    def generate_member_id(self, members):
        highest_number = 0

        # Find the highest existing member ID
        for member in members:
            member_id = member.get("id", "")

            if re.fullmatch(r"M\d{3,}", str(member_id), re.IGNORECASE):
                number = int(member_id[1:])
                highest_number = max(highest_number, number)

        # Generate the next member ID
        new_number = highest_number + 1
        new_id = f"M{new_number:03d}"

        # Collect existing member IDs
        existing_ids = []

        for member in members:
            existing_ids.append(
                str(member.get("id", "")).strip().upper()
            )

        # Check whether the generated ID already exists
        while new_id.upper() in existing_ids:
            new_number += 1
            new_id = f"M{new_number:03d}"

        return new_id


#shared is a dictionary that contains various shared resources and configurations used in the member management interface.
def show_member(shared):
    content = shared["content"]
    clear_content = shared["clear_content"]
    page_header = shared["page_header"]
    styled_button = shared["styled_button"]

    MEMBER_FILE = shared["MEMBER_FILE"]
    member_manager = MemberManager(MEMBER_FILE)

    # Define color and font variables from the shared dictionary
    # For consistency in the UI design.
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

    clear_content()

    page_header(
        "Member Management",
        "Register, Update, Delete and Search Library Members."
    )

    # Load existing members from the JSON file
    members = member_manager.load_members()

    main_frame = tk.Frame(content, bg=BG)
    main_frame.pack(fill="both", expand=True)

    # LEFT: MEMBER FORM
    left_frame = tk.Frame(
        main_frame,
        bg=CARD,
        highlightbackground=BORDER,
        highlightthickness=1,
        width=310
    )
    left_frame.pack(side="left", fill="y", padx=(0, 18))
    left_frame.pack_propagate(False) #Close the function automatically adjust 

    tk.Label(
        left_frame,
        text="👤  Member Information",
        bg=CARD,
        fg=SIDEBAR, #Text Colour
        font=CARD_TITLE_FONT
    ).pack(anchor="w", padx=20, pady=(20, 5)) #anchor="w"-->文字靠左   padx左右留白  pady上面留白，下面留白 

    tk.Label(
        left_frame,
        text="Enter the member details below.",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    ).pack(anchor="w", padx=20, pady=(0, 20))

    form_fields = {}

    def create_field(label_text, key):
        tk.Label(
            left_frame,
            text=label_text,
            bg=CARD,
            fg=TEXT,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=20, pady=(8, 3))

        entry = tk.Entry(
            left_frame,
            bg=FIELD_BG,
            fg=TEXT,
            font=FONT,
            relief="solid", #实线边
            bd=1,
            insertbackground=TEXT
        )

        entry.pack(fill="x", padx=20, ipady=7)

        form_fields[key] = entry

    # MEMBER ID
    tk.Label(
        left_frame,
        text="Member ID",
        bg=CARD,
        fg=TEXT,
        font=("Segoe UI", 10, "bold")
    ).pack(anchor="w", padx=20, pady=(8, 3))

    id_entry = tk.Entry(
        left_frame,
        bg="#EAE6DB",
        fg=SIDEBAR,
        font=FONT,
        relief="solid",
        bd=1,
        state="readonly", #不可以输入
        readonlybackground="#EAE6DB" 
    )
    id_entry.pack(fill="x", padx=20, ipady=7)

    create_field("Member Name", "name")
    create_field("Phone Number", "phone")
    create_field("Email Address", "email")

    def set_member_id(member_id):
        id_entry.config(state="normal")#normal --> can edit
        id_entry.delete(0, tk.END)
        id_entry.insert(0, member_id)
        id_entry.config(state="readonly")

    def get_member_id():
        return id_entry.get().strip() #strip --> 去掉空格

    def clear_form():
        set_member_id("")

        for entry in form_fields.values():
            entry.delete(0, tk.END)

        search_entry.delete(0, tk.END)

        member_table.selection_remove(
            member_table.selection()
        )

    def get_form_data():
        return {
            "name": " ".join(
                form_fields["name"].get().split()
            ),
            "phone": form_fields["phone"].get().strip(),
            "email": form_fields["email"].get().strip()
        }

    def validate_member(data):
        if not data["name"] or not data["phone"] or not data["email"]:
            messagebox.showerror(
                "Missing Information",
                "Please fill in all member information."
            )
            return False

        if not re.fullmatch(r"[A-Za-z ]+", data["name"]):
            messagebox.showerror(
                "Invalid Name",
                "Member Name must contain letters only."
            )
            return False

        if not re.fullmatch(r"\+?[0-9]{8,15}", data["phone"]): #\+?-->can have + infront
            messagebox.showerror(
                "Invalid Phone Number",
                "Please enter a valid phone number (8-15 digits)."
            )
            return False

        if not re.fullmatch(
            r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",
            data["email"]
        ):
            messagebox.showerror(
                "Invalid Email",
                "Please enter a valid email address."
            )
            return False

        return True

    # RIGHT: MEMBER TABLE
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
        text="Registered Members",
        bg=CARD,
        fg=SIDEBAR,
        font=CARD_TITLE_FONT
    ).pack(anchor="w")

    count_label = tk.Label(
        header,
        text="Total members: 0",
        bg=CARD,
        fg=SUBTEXT,
        font=SMALL_FONT
    )
    count_label.pack(anchor="w", pady=(3, 10))

    # SEARCH BAR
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
        ipady=7,
        padx=(0, 8)
    )

    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Member.Treeview",
        background=CARD,
        foreground=TEXT,
        fieldbackground=CARD,
        rowheight=34,
        font=("Segoe UI", 10),
        borderwidth=0
    )

    style.configure(
        "Member.Treeview.Heading",
        background=SIDEBAR,
        foreground="white",
        font=("Segoe UI", 10, "bold"),
        padding=9,
        relief="flat"
    )

    style.map(
        "Member.Treeview.Heading",
        background=[("active", PRIMARY)],
        foreground=[("active", "white")],
    )

    style.map(
        "Member.Treeview",
        background=[("selected", "#DCE6D6")],
        foreground=[("selected", SIDEBAR)]
    )

    table_frame = tk.Frame(right_frame, bg=CARD)
    table_frame.pack(
        fill="both",
        expand=True,
        padx=18,
        pady=(0, 18)
    )

    columns = ("id", "name", "phone", "email")

    member_table = ttk.Treeview(
        table_frame,
        columns=columns,
        show="headings",
        style="Member.Treeview",
        selectmode="browse" #only can choose 1 row to update or delete
    )

    member_table.heading("id", text="Member ID")
    member_table.heading("name", text="Member Name")
    member_table.heading("phone", text="Phone Number")
    member_table.heading("email", text="Email Address")

    member_table.column("id", width=85, anchor="center")
    member_table.column("name", width=130, anchor="w")
    member_table.column("phone", width=120, anchor="center")
    member_table.column("email", width=190, anchor="w")

    scrollbar = ttk.Scrollbar(
        table_frame,
        orient="vertical",
        command=member_table.yview
    )

    member_table.configure(yscrollcommand=scrollbar.set)

    member_table.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    def refresh_table(records=None):
        for item in member_table.get_children():
            member_table.delete(item)

        display_records = members if records is None else records

        for member in display_records:
            member_table.insert(
                "",
                tk.END,
                values=(
                    member.get("id", ""),
                    member.get("name", ""),
                    member.get("phone", ""),
                    member.get("email", "")
                )
            )

        count_label.config(
            text=f"Total members: {len(members)}  |  Showing: {len(display_records)}"
        )

    def select_member(event=None):
        selected = member_table.selection()

        if not selected:
            return

        values = member_table.item(
            selected[0],
            "values"
        )

        set_member_id(values[0])

        form_fields["name"].delete(0, tk.END)
        form_fields["name"].insert(0, values[1])

        form_fields["phone"].delete(0, tk.END)
        form_fields["phone"].insert(0, values[2])

        form_fields["email"].delete(0, tk.END)
        form_fields["email"].insert(0, values[3])

    member_table.bind( #Connect Event & Function
        "<<TreeviewSelect>>",
        select_member
    )

    def add_member():
        data = get_form_data()

        if not validate_member(data):
            return

        for member in members:
            existing_email = str(member.get("email", "")).lower()
            if existing_email == data["email"].lower():
                messagebox.showerror(
                    "Duplicate Email",
                    "This email address is already registered."
                )
                return

        new_member = {
            "id": member_manager.generate_member_id(members),
            "name": data["name"],
            "phone": data["phone"],
            "email": data["email"]
        }

        members.append(new_member)

        if member_manager.save_members(members):
            messagebox.showinfo(
                "Registration Successful",
                f"Member {new_member['id']} has been registered successfully!"
            )

            clear_form()
            refresh_table()

    def update_member():
        member_id = get_member_id()

        if not member_id:
            messagebox.showerror(
                "No Selection",
                "Please select a member from the table first."
            )
            return

        data = get_form_data()

        if not validate_member(data):
            return

        for member in members:
            existing_id = str(member.get("id", ""))
            existing_email = str(member.get("email", "")).lower()

            if (
                existing_id != member_id
                and existing_email == data["email"].lower()
            ):
                messagebox.showerror(
                    "Duplicate Email",
                    "This email address belongs to another member."
                )
                return

        for member in members:
            if member["id"] == member_id:
                member.update(data)

                if member_manager.save_members(members):
                    messagebox.showinfo(
                        "Update Successful",
                        f"Member {member_id} has been updated."
                    )

                    clear_form()
                    refresh_table()
                return

        messagebox.showerror(
            "Member Not Found",
            "The selected member could not be found."
        )

    def delete_member():
        member_id = get_member_id()

        if not member_id:
            messagebox.showerror(
                "No Selection",
                "Please select a member to delete."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete member {member_id}?"
        )

        if not confirm:
            return

        for member in members:
            if member["id"] == member_id:
                members.remove(member)

                if member_manager.save_members(members):
                    messagebox.showinfo(
                        "Delete Successful",
                        f"Member {member_id} has been deleted."
                    )

                    clear_form()
                    refresh_table()
                return

        messagebox.showerror(
            "Member Not Found",
            "Member record does not exist."
        )

    def search_member():
        keyword = search_entry.get().strip().lower()

        if not keyword:
            refresh_table()
            messagebox.showerror(
                "Search","Please Enter a Member ID or Name."
            )

        else:
            results = []    

            for member in members:
                member_id = str(member.get("id", "")).lower()
                member_name = str(member.get("name", "")).lower()

                if (
                    keyword in member_id
                    or keyword in member_name
                ):
                    results.append(member)

            refresh_table(results)

            if not results:
                messagebox.showerror(
                    "Search Result",
                    "No matching member found."
                )
            else:
                messagebox.showinfo(
                    "Search Result",
                    f"Found {len(results)} matching member(s)."
                )    

    search_entry.bind(
        "<Return>", #Enter
        lambda event: search_member()
    )

    styled_button(
        search_frame,
        "Search",
        search_member
    ).pack(side="left")

    button_frame = tk.Frame(left_frame, bg=CARD)
    button_frame.pack(fill="x", padx=20, pady=(25, 8))

    styled_button(
        button_frame,
        "Add Member",
        add_member
    ).pack(fill="x", pady=4)

    styled_button(
        button_frame,
        "Update Member",
        update_member,
        bg_color=BROWN,
        hover_color="#735A38"
    ).pack(fill="x", pady=4)

    styled_button(
        button_frame,
        "Delete Member",
        delete_member,
        bg_color="#8B4D42",
        hover_color="#713C34"
    ).pack(fill="x", pady=4)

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
        pady=8,
        cursor="hand2"
    ).pack(fill="x", pady=4)

    refresh_table()
