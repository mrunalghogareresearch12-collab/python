import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3


conn = sqlite3.connect("examform.db")
cursor = conn.cursor()


cursor.execute("""
CREATE TABLE IF NOT EXISTS examform(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    course TEXT,
    subject TEXT
)
""")


try:
    cursor.execute("ALTER TABLE examform ADD COLUMN exam_date TEXT")
except:
    pass

cursor.execute("""
CREATE TABLE IF NOT EXISTS users(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
""")

ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin@123"

cursor.execute("SELECT * FROM users WHERE username=?", (ADMIN_USERNAME,))
if not cursor.fetchone():
    cursor.execute(
        "INSERT INTO users(username,password,role) VALUES(?,?,?)",
        (ADMIN_USERNAME, ADMIN_PASSWORD, "admin")
    )

conn.commit()



def open_main_window(role):
    home.withdraw()

    root = tk.Toplevel()
    root.title("Exam Registration System")
    root.geometry("1000x600")
    root.config(bg="#e6f2ff")

    tk.Label(root,
             text=f"Welcome {role.upper()}",
             font=("Arial", 18, "bold"),
             bg="#e6f2ff",
             fg="#003366").pack(pady=15)

    frame = tk.Frame(root, bg="#e6f2ff")
    frame.pack()

    labels = ["Name", "Age", "Course", "Subject", "Exam Date (DD-MM-YYYY)"]
    entries = []

    for i, text in enumerate(labels):
        tk.Label(frame, text=text,
                 bg="#e6f2ff",
                 font=("Arial", 11)).grid(row=i, column=0, padx=10, pady=5)
        entry = tk.Entry(frame, width=25)
        entry.grid(row=i, column=1, pady=5)
        entries.append(entry)

    entry_name, entry_age, entry_course, entry_subject, entry_exam_date = entries

    columns = ("Exam ID", "Name", "Age", "Course", "Subject", "Exam Date")
    tree = ttk.Treeview(root, columns=columns, show="headings")

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, width=150)

    tree.pack(pady=20)

    def view_data():
        for row in tree.get_children():
            tree.delete(row)
        cursor.execute("SELECT * FROM examform")
        for row in cursor.fetchall():
            tree.insert("", tk.END, values=row)

    def insert_data():
        if entry_name.get() == "" or entry_exam_date.get() == "":
            messagebox.showerror("Error", "Name and Exam Date Required")
            return

        cursor.execute(
            "INSERT INTO examform(name,age,course,subject,exam_date) VALUES(?,?,?,?,?)",
            (entry_name.get(),
             entry_age.get(),
             entry_course.get(),
             entry_subject.get(),
             entry_exam_date.get())
        )
        conn.commit()
        view_data()
        clear_entries()

    def update_data():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select Record")
            return

        record_id = tree.item(selected)["values"][0]

        cursor.execute("""
            UPDATE examform
            SET name=?, age=?, course=?, subject=?, exam_date=?
            WHERE id=?""",
            (entry_name.get(),
             entry_age.get(),
             entry_course.get(),
             entry_subject.get(),
             entry_exam_date.get(),
             record_id)
        )
        conn.commit()
        view_data()
        clear_entries()

    def delete_data():
        selected = tree.focus()
        if not selected:
            messagebox.showerror("Error", "Select Record")
            return

        record_id = tree.item(selected)["values"][0]
        cursor.execute("DELETE FROM examform WHERE id=?", (record_id,))
        conn.commit()
        view_data()
        clear_entries()

    def clear_entries():
        for entry in entries:
            entry.delete(0, tk.END)

    def logout():
        root.destroy()
        home.deiconify()

    btn_frame = tk.Frame(root, bg="#e6f2ff")
    btn_frame.pack(pady=10)

    button_style = {
        "font": ("Arial", 10, "bold"),
        "width": 12,
        "bd": 0
    }

    if role == "user":
        tk.Button(btn_frame, text="Insert",
                  bg="#4CAF50", fg="white",
                  command=insert_data, **button_style)\
            .grid(row=0, column=0, padx=8)

    if role == "admin":
        tk.Button(btn_frame, text="Update",
                  bg="#2196F3", fg="white",
                  command=update_data, **button_style)\
            .grid(row=0, column=1, padx=8)

        tk.Button(btn_frame, text="Delete",
                  bg="#f44336", fg="white",
                  command=delete_data, **button_style)\
            .grid(row=0, column=2, padx=8)

    tk.Button(btn_frame, text="View",
              bg="#9C27B0", fg="white",
              command=view_data, **button_style)\
        .grid(row=0, column=3, padx=8)

    tk.Button(btn_frame, text="Logout",
              bg="#555555", fg="white",
              command=logout, **button_style)\
        .grid(row=0, column=4, padx=8)

    view_data()



def user_login():
    username = entry_user.get()
    password = entry_pass.get()

    cursor.execute(
        "SELECT role FROM users WHERE username=? AND password=? AND role='user'",
        (username, password)
    )
    if cursor.fetchone():
        open_main_window("user")
    else:
        messagebox.showerror("Error", "Invalid User Credentials")


def admin_login():
    username = entry_user.get()
    password = entry_pass.get()

    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        open_main_window("admin")
    else:
        messagebox.showerror("Error", "Invalid Admin Credentials")



def open_register_window():
    reg = tk.Toplevel()
    reg.title("Register User")
    reg.geometry("300x200")
    reg.config(bg="#f2f2f2")

    tk.Label(reg, text="Register (User Only)",
             font=("Arial", 14),
             bg="#f2f2f2").pack(pady=10)

    tk.Label(reg, text="Username", bg="#f2f2f2").pack()
    r_user = tk.Entry(reg)
    r_user.pack()

    tk.Label(reg, text="Password", bg="#f2f2f2").pack()
    r_pass = tk.Entry(reg, show="*")
    r_pass.pack()

    def register_user():
        try:
            cursor.execute(
                "INSERT INTO users(username,password,role) VALUES(?,?,?)",
                (r_user.get(), r_pass.get(), "user")
            )
            conn.commit()
            messagebox.showinfo("Success", "User Registered")
            reg.destroy()
        except:
            messagebox.showerror("Error", "Username Exists")

    tk.Button(reg, text="Register",
              bg="#4CAF50", fg="white",
              command=register_user).pack(pady=10)



home = tk.Tk()
home.title("Exam System")
home.geometry("350x320")
home.config(bg="#cce6ff")

tk.Label(home, text="Exam Management System",
         font=("Arial", 16, "bold"),
         bg="#cce6ff",
         fg="#003366").pack(pady=15)

tk.Label(home, text="Username", bg="#cce6ff").pack()
entry_user = tk.Entry(home)
entry_user.pack()

tk.Label(home, text="Password", bg="#cce6ff").pack()
entry_pass = tk.Entry(home, show="*")
entry_pass.pack()

tk.Button(home, text="User Login",
          bg="#4CAF50", fg="white",
          width=18, command=user_login).pack(pady=5)

tk.Button(home, text="Admin Login",
          bg="#2196F3", fg="white",
          width=18, command=admin_login).pack(pady=5)

tk.Button(home, text="Register (User Only)",
          bg="#9C27B0", fg="white",
          width=18, command=open_register_window).pack(pady=5)

home.mainloop()
conn.close()
