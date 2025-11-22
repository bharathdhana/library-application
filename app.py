import mysql.connector
from tkinter import *
from tkinter import ttk, messagebox

# Database Connection
def connect_db():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="bharath@1",
        database="library"
    )

class LibrarySystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Library Management System")
        self.root.geometry("900x600")


        self.title_var = StringVar()
        self.author_var = StringVar()
        self.qty_var = StringVar()
        self.search_var = StringVar()


        title = Label(root, text="Library Management System", font=("Arial", 20, "bold"))
        title.pack(pady=10)

        form_frame = Frame(root)
        form_frame.pack()

        # Title
        Label(form_frame, text="Title").grid(row=0, column=0, padx=10, pady=10)
        Entry(form_frame, textvariable=self.title_var).grid(row=0, column=1)

        # Author
        Label(form_frame, text="Author").grid(row=1, column=0, padx=10, pady=10)
        Entry(form_frame, textvariable=self.author_var).grid(row=1, column=1)

        # Qty
        Label(form_frame, text="Quantity").grid(row=2, column=0, padx=10, pady=10)
        Entry(form_frame, textvariable=self.qty_var).grid(row=2, column=1)

        # Buttons
        btn_frame = Frame(root)
        btn_frame.pack()

        Button(btn_frame, text="Add Book", width=15, command=self.add_book).grid(row=0, column=0, padx=5)
        Button(btn_frame, text="Update Book", width=15, command=self.update_book).grid(row=0, column=1, padx=5)
        Button(btn_frame, text="Delete Book", width=15, command=self.delete_book).grid(row=0, column=2, padx=5)
        Button(btn_frame, text="Issue Book", width=15, command=self.issue_book).grid(row=1, column=0, padx=5, pady=5)
        Button(btn_frame, text="Return Book", width=15, command=self.return_book).grid(row=1, column=1, padx=5)

        # Search
        Label(btn_frame, text="Search").grid(row=1, column=2)
        Entry(btn_frame, textvariable=self.search_var).grid(row=1, column=3)
        Button(btn_frame, text="Search", command=self.search_books).grid(row=1, column=4, padx=5)

        # Table
        table_frame = Frame(root)
        table_frame.pack(pady=20)

        self.book_table = ttk.Treeview(
            table_frame,
            columns=("id", "title", "author", "quantity", "issued"),
            show="headings"
        )

        for col in ("id", "title", "author", "quantity", "issued"):
            self.book_table.heading(col, text=col.title())
            self.book_table.column(col, width=120)

        self.book_table.pack()
        self.book_table.bind("<ButtonRelease-1>", self.get_selected)

        self.load_data()

    # Load All Books
    def load_data(self):
        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM books")
        rows = cursor.fetchall()
        self.book_table.delete(*self.book_table.get_children())
        for row in rows:
            self.book_table.insert("", END, values=row)
        db.close()

    # Add Book
    def add_book(self):
        if not self.title_var.get() or not self.author_var.get() or not self.qty_var.get():
            messagebox.showerror("Error", "All fields are required!")
            return

        db = connect_db()
        cursor = db.cursor()
        cursor.execute(
            "INSERT INTO books (title, author, quantity) VALUES (%s, %s, %s)",
            (self.title_var.get(), self.author_var.get(), self.qty_var.get())
        )
        db.commit()
        db.close()
        self.load_data()
        messagebox.showinfo("Success", "Book added!")

    #  Update Book
    def update_book(self):
        selected = self.book_table.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book!")
            return

        values = self.book_table.item(selected, "values")
        book_id = values[0]

        db = connect_db()
        cursor = db.cursor()
        cursor.execute(
            "UPDATE books SET title=%s, author=%s, quantity=%s WHERE id=%s",
            (self.title_var.get(), self.author_var.get(), self.qty_var.get(), book_id)
        )
        db.commit()
        db.close()
        self.load_data()
        messagebox.showinfo("Updated", "Book updated!")

    #  Delete Book
    def delete_book(self):
        selected = self.book_table.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book!")
            return

        values = self.book_table.item(selected, "values")
        book_id = values[0]

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("DELETE FROM books WHERE id=%s", (book_id,))
        db.commit()
        db.close()
        self.load_data()
        messagebox.showinfo("Deleted", "Book deleted!")

    #  Issue Book
    def issue_book(self):
        selected = self.book_table.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book!")
            return

        book_id, _, _, qty, issued = self.book_table.item(selected, "values")

        if issued < qty:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute("UPDATE books SET issued = issued + 1 WHERE id=%s", (book_id,))
            db.commit()
            db.close()
            self.load_data()
            messagebox.showinfo("Issued", "Book issued!")
        else:
            messagebox.showerror("Error", "No copies available!")

    #  Return Book
    def return_book(self):
        selected = self.book_table.focus()
        if not selected:
            messagebox.showerror("Error", "Select a book!")
            return

        book_id, _, _, _, issued = self.book_table.item(selected, "values")

        if issued > 0:
            db = connect_db()
            cursor = db.cursor()
            cursor.execute("UPDATE books SET issued = issued - 1 WHERE id=%s", (book_id,))
            db.commit()
            db.close()
            self.load_data()
            messagebox.showinfo("Returned", "Book returned!")
        else:
            messagebox.showerror("Error", "No issued books to return!")

    #  Search Book
    def search_books(self):
        search = "%" + self.search_var.get() + "%"

        db = connect_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM books WHERE title LIKE %s OR author LIKE %s", (search, search))
        rows = cursor.fetchall()
        self.book_table.delete(*self.book_table.get_children())
        for row in rows:
            self.book_table.insert("", END, values=row)
        db.close()


    def get_selected(self, event):
        selected = self.book_table.focus()
        values = self.book_table.item(selected, "values")

        self.title_var.set(values[1])
        self.author_var.set(values[2])
        self.qty_var.set(values[3])

root = Tk()
obj = LibrarySystem(root)
root.mainloop()
