import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
from bs4 import BeautifulSoup
import csv

class BookScraperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Books to Scrape")
        self.root.geometry("900x600")
        self.root.configure(bg="green")
        self.setup_ui()

    def setup_ui(self):
        search_frame = tk.Frame(self.root, bg="blue", pady=10)
        search_frame.pack(fill=tk.X)

        tk.Label(search_frame, text="Search Category:", font=("Helvetica", 14), bg="green").pack(side=tk.LEFT, padx=10)
        self.search_entry = tk.Entry(search_frame, font=("Helvetica", 14), width=40)
        self.search_entry.pack(side=tk.LEFT, padx=10)
        tk.Button(search_frame, text="Scrape", font=("Helvetica", 12), command=self.scrape).pack(side=tk.LEFT, padx=10)

        table_frame = tk.Frame(self.root)
        table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Title", "Price", "Rating")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, anchor=tk.CENTER, width=250)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        export_frame = tk.Frame(self.root, bg="blue")
        export_frame.pack(fill=tk.X, pady=10)
        tk.Button(export_frame, text="Export to CSV", font=("Helvetica", 12), command=self.export_csv).pack()

    def scrape(self):
        category = self.search_entry.get().strip().lower()
        base_url = "http://books.toscrape.com/catalogue/category/books/"
        category_map = {
            "travel": "travel_2",
            "mystery": "mystery_3",
            "historical fiction": "historical-fiction_4",
            "science": "science_22",
            "poetry": "poetry_23"
        }

        if category not in category_map:
            messagebox.showinfo("Invalid Category", "Try: travel, mystery, science, poetry, historical fiction")
            return

        url = f"{base_url}{category_map[category]}/index.html"
        headers = {"User-Agent": "Mozilla/5.0"}

        try:
            response = requests.get(url, headers=headers)
            soup = BeautifulSoup(response.text, "html.parser")
            books = soup.select("article.product_pod")

            self.tree.delete(*self.tree.get_children())

            for book in books:
                title = book.h3.a["title"]
                price = book.select_one("p.price_color").text
                rating = book.select_one("p.star-rating")["class"][1]

                self.tree.insert("", tk.END, values=(title, price, rating))

            if not self.tree.get_children():
                messagebox.showinfo("No Results", "No books found.")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to fetch data:\n{e}")

    def export_csv(self):
        if not self.tree.get_children():
            messagebox.showwarning("No Data", "No data to export.")
            return

        file_path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(["Title", "Price", "Rating"])
                for row_id in self.tree.get_children():
                    writer.writerow(self.tree.item(row_id)["values"])
            messagebox.showinfo("Success", "Data exported successfully.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save file:\n{e}")

# Run the app
if __name__ == "__main__":
    root = tk.Tk()
    app = BookScraperApp(root)
    root.mainloop()
