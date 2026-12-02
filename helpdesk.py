import hashlib
import json
import os
import secrets
import tkinter as tk
from datetime import datetime
from tkinter import messagebox, simpledialog, ttk

FILE = "tickets.json"
USERS_FILE = "users.json"
TEACHER_CODE = "TEACHER123"  
CATEGORIES = ["Academic", "Examination", "Fees", "Hostel", "IT / Network", "Library", "Transport", "Other"]
PRIORITIES = ["Low", "Medium", "High", "Critical"]
STATUSES = ["Open", "In Progress", "Resolved", "Closed"]
STATUS_COLORS = {"Open": "#fde2e2", "In Progress": "#fff3cd", "Resolved": "#d9f2e3", "Closed": "#e5e7eb"}
HEADER_BG = "#1f3a5f"


def hash_pw(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt), 100_000).hex()


def load_users():
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            messagebox.showwarning("Warning", "Could not read users.json. Starting empty.")
    return {}


def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=2)


class App:
    def __init__(self, root):
        self.root = root
        root.title("College Helpdesk & Ticket Management")
        self.users = load_users()
        self.tickets = self.load()
        self.user = None       
        self.frame = None
        self.show_login()

    def load(self):
        if os.path.exists(FILE):
            try:
                with open(FILE) as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                messagebox.showwarning("Warning", "Could not read tickets.json. Starting empty.")
        return []

    def save(self):
        with open(FILE, "w") as f:
            json.dump(self.tickets, f, indent=2)

    @property
    def role(self):
        return self.users[self.user]["role"]

    def teachers(self):
        return {u: d for u, d in self.users.items() if d["role"] == "teacher"}

    def swap_frame(self):
        if self.frame:
            self.frame.destroy()
        self.frame = tk.Frame(self.root)
        self.frame.pack(fill="both", expand=True)
        return self.frame
    def show_login(self):
        self.user = None
        self.root.geometry("460x470")
        self.root.minsize(460, 470)
        f = self.swap_frame()
        header = tk.Frame(f, bg=HEADER_BG)
        header.pack(fill="x")
        tk.Label(header, text="College Helpdesk System", bg=HEADER_BG, fg="white",
                 font=("Segoe UI", 18, "bold")).pack(padx=15, pady=10)
        box = ttk.LabelFrame(f, text=" Login ", padding=18)
        box.pack(padx=30, pady=25, fill="x")
        ttk.Label(box, text="Username").pack(anchor="w")
        self.l_user = ttk.Entry(box, width=34)
        self.l_user.pack(pady=(0, 8))
        ttk.Label(box, text="Password").pack(anchor="w")
        self.l_pass = ttk.Entry(box, width=34, show="*")
        self.l_pass.pack(pady=(0, 8))
        ttk.Label(box, text="Login as").pack(anchor="w")
        self.l_role = ttk.Combobox(box, values=["Student", "Teacher"], state="readonly", width=31)
        self.l_role.current(0)
        self.l_role.pack(pady=(0, 12))
        ttk.Button(box, text="Login", command=self.do_login).pack(fill="x", pady=2)
        ttk.Button(box, text="Create New Account", command=self.register_dialog).pack(fill="x", pady=2)
        self.l_pass.bind("<Return>", lambda _: self.do_login())
        self.l_user.focus_set()
    def do_login(self):
        username = self.l_user.get().strip().lower()
        password = self.l_pass.get()
        data = self.users.get(username)
        if (not data or hash_pw(password, data["salt"]) != data["hash"]
                or data["role"] != self.l_role.get().lower()):
            messagebox.showerror("Login failed", "Invalid username, password or role.")
            return
        self.user = username
        self.show_main()
    def register_dialog(self):
        win = tk.Toplevel(self.root)
        win.title("Create Account")
        win.geometry("340x430")
        win.resizable(False, False)
        win.grab_set()
        box = ttk.LabelFrame(win, text=" New Account ", padding=15)
        box.pack(padx=15, pady=15, fill="both", expand=True)
        ttk.Label(box, text="Full Name").pack(anchor="w")
        full = ttk.Entry(box, width=32)
        full.pack(pady=(0, 6))
        ttk.Label(box, text="Username").pack(anchor="w")
        uname = ttk.Entry(box, width=32)
        uname.pack(pady=(0, 6))
        ttk.Label(box, text="Password (min 4 characters)").pack(anchor="w")
        pw = ttk.Entry(box, width=32, show="*")
        pw.pack(pady=(0, 6))
        ttk.Label(box, text="Role").pack(anchor="w")
        role = ttk.Combobox(box, values=["Student", "Teacher"], state="readonly", width=29)
        role.current(0)
        role.pack(pady=(0, 6))
        ttk.Label(box, text="Teacher Access Code (teachers only)").pack(anchor="w")
        code = ttk.Entry(box, width=32, show="*")
        code.pack(pady=(0, 10))
        def create():
            n, u, p, r = full.get().strip(), uname.get().strip().lower(), pw.get(), role.get().lower()
            if not n or not u or len(p) < 4:
                messagebox.showerror("Missing details", "Fill every field (password min 4 characters).", parent=win)
                return
            if u in self.users:
                messagebox.showerror("Taken", "That username already exists.", parent=win)
                return
            if r == "teacher" and code.get() != TEACHER_CODE:
                messagebox.showerror("Denied", "Incorrect teacher access code.", parent=win)
                return
            salt = secrets.token_hex(16)
            self.users[u] = {"name": n, "role": r, "salt": salt, "hash": hash_pw(p, salt)}
            save_users(self.users)
            messagebox.showinfo("Success", f"Account '{u}' created. You can log in now.", parent=win)
            win.destroy()
        ttk.Button(box, text="Create Account", command=create).pack(fill="x", pady=2)
        ttk.Button(box, text="Cancel", command=win.destroy).pack(fill="x", pady=2)
    def logout(self):
        self.show_login()
    def show_main(self):
        self.root.geometry("1100x620")
        self.root.minsize(950, 550)
        f = self.swap_frame()
        me = self.users[self.user]
        is_student = me["role"] == "student"
        header = tk.Frame(f, bg=HEADER_BG)
        header.pack(fill="x")
        tk.Label(header, text="College Helpdesk System", bg=HEADER_BG, fg="white",
                 font=("Segoe UI", 18, "bold")).pack(side="left", padx=15, pady=10)
        ttk.Button(header, text="Logout", command=self.logout).pack(side="right", padx=15)
        self.stats = tk.Label(header, bg=HEADER_BG, fg="#cfe0f5", font=("Segoe UI", 10))
        self.stats.pack(side="right", padx=15)
        tk.Label(header, text=f"{me['name']} ({me['role'].title()})", bg=HEADER_BG, fg="white",
                 font=("Segoe UI", 10, "bold")).pack(side="right", padx=15)
        body = tk.Frame(f)
        body.pack(fill="both", expand=True, padx=10, pady=10)
        if is_student:
            self.build_student_form(body, me)
        else:
            self.build_teacher_panel(body)
        right = tk.Frame(body)
        right.pack(side="left", fill="both", expand=True)
        bar = tk.Frame(right)
        bar.pack(fill="x", pady=(0, 6))
        ttk.Label(bar, text="Search:").pack(side="left")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self.refresh())
        ttk.Entry(bar, textvariable=self.search_var, width=28).pack(side="left", padx=6)
        ttk.Label(bar, text="Status:").pack(side="left", padx=(10, 0))
        self.filter_var = tk.StringVar(value="All")
        flt = ttk.Combobox(bar, textvariable=self.filter_var, values=["All"] + STATUSES,
                           state="readonly", width=12)
        flt.pack(side="left", padx=6)
        flt.bind("<<ComboboxSelected>>", lambda _: self.refresh())
        cols = ("id", "name", "category", "priority", "status", "created", "teacher", "issue")
        self.tree = ttk.Treeview(right, columns=cols, show="headings", selectmode="browse")
        widths = {"id": 40, "name": 100, "category": 90, "priority": 65, "status": 85,
                  "created": 115, "teacher": 100, "issue": 220}
        for c in cols:
            self.tree.heading(c, text=c.title())
            self.tree.column(c, width=widths[c], anchor="w")
        for status, color in STATUS_COLORS.items():
            self.tree.tag_configure(status, background=color)
        scroll = ttk.Scrollbar(right, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="top", fill="both", expand=True)
        scroll.place(relx=1.0, rely=0.07, relheight=0.78, anchor="ne")
        self.tree.bind("<Double-1>", lambda _: self.view_details())
        actions = tk.Frame(right)
        actions.pack(fill="x", pady=(8, 0))
        if not is_student:
            ttk.Label(actions, text="Change status to:").pack(side="left")
            self.new_status = ttk.Combobox(actions, values=STATUSES, state="readonly", width=12)
            self.new_status.current(1)
            self.new_status.pack(side="left", padx=6)
            ttk.Button(actions, text="Update", command=self.update_status).pack(side="left")
        ttk.Button(actions, text="View Details", command=self.view_details).pack(side="left", padx=6)
        if is_student:
            ttk.Button(actions, text="Delete", command=self.delete_ticket).pack(side="right")
        self.refresh()
    def build_student_form(self, body, me):
        form = ttk.LabelFrame(body, text=" New Ticket ", padding=12)
        form.pack(side="left", fill="y", padx=(0, 10))
        ttk.Label(form, text="Student Name").pack(anchor="w")
        self.name = ttk.Entry(form, width=30)
        self.name.insert(0, me["name"])
        self.name.config(state="readonly")
        self.name.pack(pady=(0, 8))
        ttk.Label(form, text="Mention Teacher").pack(anchor="w")
        self.teacher_map = {f"{d['name']} ({u})": u for u, d in self.teachers().items()}
        self.teacher = ttk.Combobox(form, values=list(self.teacher_map), state="readonly", width=27)
        if self.teacher_map:
            self.teacher.current(0)
        self.teacher.pack(pady=(0, 8))
        ttk.Label(form, text="Category").pack(anchor="w")
        self.category = ttk.Combobox(form, values=CATEGORIES, state="readonly", width=27)
        self.category.current(0)
        self.category.pack(pady=(0, 8))
        ttk.Label(form, text="Priority").pack(anchor="w")
        self.priority = ttk.Combobox(form, values=PRIORITIES, state="readonly", width=27)
        self.priority.current(1)
        self.priority.pack(pady=(0, 8))
        ttk.Label(form, text="Issue Description").pack(anchor="w")
        self.issue = tk.Text(form, width=30, height=7, wrap="word", font=("Segoe UI", 10))
        self.issue.pack(pady=(0, 10))
        ttk.Button(form, text="Submit Ticket", command=self.add_ticket).pack(fill="x", pady=2)
        ttk.Button(form, text="Clear Form", command=self.clear_form).pack(fill="x", pady=2)
    def build_teacher_panel(self, body):
        panel = ttk.LabelFrame(body, text=" Resolution Remark ", padding=12)
        panel.pack(side="left", fill="y", padx=(0, 10))
        ttk.Label(panel, text="Write a reply for the selected\nticket, then click Update.",
                  justify="left").pack(anchor="w", pady=(0, 8))
        self.remark = tk.Text(panel, width=30, height=14, wrap="word", font=("Segoe UI", 10))
        self.remark.pack(pady=(0, 10))
        ttk.Button(panel, text="Clear Remark", command=lambda: self.remark.delete("1.0", "end")
                   ).pack(fill="x", pady=2)
    def add_ticket(self):
        issue = self.issue.get("1.0", "end").strip()
        if not self.teacher_map:
            messagebox.showerror("No teachers", "No teacher accounts exist yet. Ask a teacher to register first.")
            return
        if len(issue) < 5:
            messagebox.showerror("Missing details", "Please enter a short issue description.")
            return
        ticket = {
            "id": max((t["id"] for t in self.tickets), default=0) + 1,
            "name": self.users[self.user]["name"],
            "student": self.user,
            "teacher": self.teacher_map[self.teacher.get()],
            "category": self.category.get(),
            "priority": self.priority.get(),
            "issue": issue,
            "status": "Open",
            "remark": "",
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }
        self.tickets.append(ticket)
        self.save()
        self.clear_form()
        self.refresh()
        messagebox.showinfo("Success", f"Ticket #{ticket['id']} created.")
    def clear_form(self):
        self.issue.delete("1.0", "end")
        self.category.current(0)
        self.priority.current(1)
    def my_tickets(self):
        key = "student" if self.role == "student" else "teacher"
        return [t for t in self.tickets if t.get(key) == self.user]
    def selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("Select a ticket", "Please click a ticket in the list first.")
            return None
        tid = int(self.tree.item(sel[0])["values"][0])
        return next((t for t in self.my_tickets() if t["id"] == tid), None)
    def update_status(self):
        t = self.selected()
        if t:
            t["status"] = self.new_status.get()
            note = self.remark.get("1.0", "end").strip()
            if note:
                t["remark"] = note
                self.remark.delete("1.0", "end")
            self.save()
            self.refresh()
    def delete_ticket(self):
        t = self.selected()
        if not t:
            return
        if t["status"] != "Open":
            messagebox.showinfo("Cannot delete", "Only tickets that are still Open can be deleted.")
            return
        if messagebox.askyesno("Confirm", f"Delete ticket #{t['id']}?"):
            self.tickets.remove(t)
            self.save()
            self.refresh()
    def view_details(self):
        t = self.selected()
        if t:
            tname = self.users.get(t.get("teacher"), {}).get("name", "-")
            messagebox.showinfo(
                f"Ticket #{t['id']}",
                f"Student : {t['name']}\nTeacher : {tname}\nCategory: {t['category']}\n"
                f"Priority: {t['priority']}\nStatus  : {t['status']}\nCreated : {t['created']}\n\n"
                f"Issue:\n{t['issue']}\n\nTeacher remark:\n{t.get('remark') or '(none yet)'}",
            )
    def refresh(self):
        word = self.search_var.get().lower()
        status = self.filter_var.get()
        mine = self.my_tickets()
        self.tree.delete(*self.tree.get_children())
        for t in reversed(mine):
            if status != "All" and t["status"] != status:
                continue
            if word and word not in json.dumps(t).lower():
                continue
            tname = self.users.get(t.get("teacher"), {}).get("name", "-")
            self.tree.insert("", "end", tags=(t["status"],), values=(
                t["id"], t["name"], t["category"], t["priority"], t["status"], t["created"],
                tname, t["issue"].replace("\n", " ")))
        counts = {s: sum(1 for t in mine if t["status"] == s) for s in STATUSES}
        self.stats.config(text=f"Total: {len(mine)}   |   Open: {counts['Open']}   |   "
                               f"In Progress: {counts['In Progress']}   |   Resolved: {counts['Resolved']}")


if __name__ == "__main__":
    root = tk.Tk()
    ttk.Style().theme_use("clam")
    App(root)
    root.mainloop()