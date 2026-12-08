import tkinter as tk
from tkinter import ttk, messagebox
import json
import os

DATA_FILE = "books.json"


class LibraryManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("850x550")
        self.root.configure(bg="#f4f6f9")

        self.books = []
        self.load_books()

        title = tk.Label(
            root, text="Library Management System",
            font=("Arial", 20, "bold"), bg="#f4f6f9", fg="#243b53"
        )
        title.pack(pady=15)

        form = tk.Frame(root, bg="white", padx=15, pady=12)
        form.pack(fill="x", padx=20)

        tk.Label(form, text="Book Title", bg="white").grid(row=0, column=0, sticky="w")
        tk.Label(form, text="Author", bg="white").grid(row=0, column=1, sticky="w")
        tk.Label(form, text="Book ID", bg="white").grid(row=0, column=2, sticky="w")

        self.title_entry = tk.Entry(form, width=25)
        self.author_entry = tk.Entry(form, width=25)
        self.id_entry = tk.Entry(form, width=18)

        self.title_entry.grid(row=1, column=0, padx=(0, 12), pady=6)
        self.author_entry.grid(row=1, column=1, padx=(0, 12), pady=6)
        self.id_entry.grid(row=1, column=2, padx=(0, 12), pady=6)

        tk.Button(
            form, text="Add Book", command=self.add_book,
            bg="#2563eb", fg="white", width=13
        ).grid(row=1, column=3, padx=5)

        search_frame = tk.Frame(root, bg="#f4f6f9")
        search_frame.pack(fill="x", padx=20, pady=12)

        tk.Label(search_frame, text="Search book:", bg="#f4f6f9").pack(side="left")
        self.search_entry = tk.Entry(search_frame, width=35)
        self.search_entry.pack(side="left", padx=8)
        tk.Button(search_frame, text="Search", command=self.search_books).pack(side="left")
        tk.Button(search_frame, text="Show All", command=self.refresh_table).pack(side="left", padx=6)

        table_frame = tk.Frame(root, bg="white")
        table_frame.pack(fill="both", expand=True, padx=20, pady=5)

        columns = ("book_id", "title", "author", "status")
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=12)
        self.table.heading("book_id", text="Book ID")
        self.table.heading("title", text="Book Title")
        self.table.heading("author", text="Author")
        self.table.heading("status", text="Status")

        self.table.column("book_id", width=110, anchor="center")
        self.table.column("title", width=280)
        self.table.column("author", width=220)
        self.table.column("status", width=120, anchor="center")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True, padx=8, pady=8)
        scrollbar.pack(side="right", fill="y")

        buttons = tk.Frame(root, bg="#f4f6f9")
        buttons.pack(pady=12)

        tk.Button(buttons, text="Issue Book", command=self.issue_book, width=15).pack(side="left", padx=6)
        tk.Button(buttons, text="Return Book", command=self.return_book, width=15).pack(side="left", padx=6)
        tk.Button(buttons, text="Delete Book", command=self.delete_book, width=15).pack(side="left", padx=6)

        self.refresh_table()

    def load_books(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r", encoding="utf-8") as file:
                    self.books = json.load(file)
            except (json.JSONDecodeError, OSError):
                self.books = []

    def save_books(self):
        with open(DATA_FILE, "w", encoding="utf-8") as file:
            json.dump(self.books, file, indent=4)

    def add_book(self):
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        book_id = self.id_entry.get().strip()

        if not title or not author or not book_id:
            messagebox.showwarning("Missing Details", "Please fill in all three fields.")
            return

        if any(book["book_id"].lower() == book_id.lower() for book in self.books):
            messagebox.showerror("Duplicate ID", "This Book ID already exists.")
            return

        self.books.append({
            "book_id": book_id,
            "title": title,
            "author": author,
            "status": "Available"
        })
        self.save_books()
        self.clear_entries()
        self.refresh_table()
        messagebox.showinfo("Success", "Book added successfully.")

    def refresh_table(self):
        self.table.delete(*self.table.get_children())
        for book in self.books:
            self.table.insert("", "end", values=(
                book["book_id"], book["title"], book["author"], book["status"]
            ))

    def search_books(self):
        query = self.search_entry.get().strip().lower()
        self.table.delete(*self.table.get_children())
        for book in self.books:
            if (query in book["book_id"].lower()
                or query in book["title"].lower()
                or query in book["author"].lower()):
                self.table.insert("", "end", values=(
                    book["book_id"], book["title"], book["author"], book["status"]
                ))

    def selected_book(self):
        selected = self.table.selection()
        if not selected:
            messagebox.showwarning("Select Book", "Please select a book from the table.")
            return None
        book_id = self.table.item(selected[0], "values")[0]
        return next((book for book in self.books if book["book_id"] == book_id), None)

    def issue_book(self):
        book = self.selected_book()
        if book is None:
            return
        if book["status"] == "Issued":
            messagebox.showinfo("Book Status", "This book is already issued.")
            return
        book["status"] = "Issued"
        self.save_books()
        self.refresh_table()
        messagebox.showinfo("Success", "Book issued successfully.")

    def return_book(self):
        book = self.selected_book()
        if book is None:
            return
        if book["status"] == "Available":
            messagebox.showinfo("Book Status", "This book is already available.")
            return
        book["status"] = "Available"
        self.save_books()
        self.refresh_table()
        messagebox.showinfo("Success", "Book returned successfully.")

    def delete_book(self):
        book = self.selected_book()
        if book is None:
            return
        if messagebox.askyesno("Confirm Delete", "Are you sure you want to delete this book?"):
            self.books.remove(book)
            self.save_books()
            self.refresh_table()

    def clear_entries(self):
        self.title_entry.delete(0, tk.END)
        self.author_entry.delete(0, tk.END)
        self.id_entry.delete(0, tk.END)


if __name__ == "__main__":
    root = tk.Tk()
    app = LibraryManagementSystem(root)
    root.mainloop()
