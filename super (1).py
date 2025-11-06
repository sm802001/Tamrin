import customtkinter as ctk
from tkinter import messagebox

# تنظیمات ظاهری برنامه
ctk.set_appearance_mode("system")
ctk.set_default_color_theme("green")

# تنظیمات سیستم
DATA_PATH = "products.txt"
MASTER_KEY = "1234"


class MarketManager(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.setup_window()
        self.inventory = self.retrieve_inventory()
        self.order_list = {}
        self.display_home_screen()

    def setup_window(self):
        self.title("SuperMarket")
        self.geometry("700x600+550+150")
        self.resizable(False, False)

    def retrieve_inventory(self):
        stock = {}
        try:
            with open(DATA_PATH, "r", encoding="utf-8") as file:
                for record in file:
                    if "," in record:
                        item, cost = record.strip().split(",", 1)
                        stock[item] = float(cost)
        except FileNotFoundError:
            pass
        return stock

    def persist_inventory(self):
        with open(DATA_PATH, "w", encoding="utf-8") as file:
            for item, cost in self.inventory.items():
                file.write(f"{item},{cost}\n")

    def display_home_screen(self):
        self.clear_interface()
        header = ctk.CTkLabel(self, text="Welcome to our Super Market", font=("Arial", 32, "bold"))
        header.pack(pady=40)
        subtitle = ctk.CTkLabel(self, text="Enjoy Shopping", font=("Arial", 28, "bold"))
        subtitle.pack(pady=40)
        ctk.CTkButton(self, text="Customer Login", width=200, height=50,
                      font=("Arial", 16, "bold"), command=self.render_shopping_view,
                      fg_color="#3676A9").pack(pady=20)
        ctk.CTkButton(self, text="Admin Login", width=200, height=50,
                      fg_color="#156CB3", command=self.request_admin_access).pack(pady=10)

    def render_shopping_view(self):
        self.clear_interface()
        ctk.CTkLabel(self, text="Available Products", font=("Arial", 24, "bold")).pack(pady=20)
        scroll_zone = ctk.CTkScrollableFrame(self, width=450, height=350)
        scroll_zone.pack(pady=10)
        self.input_fields = {}

        for product, unit_price in self.inventory.items():
            item_row = ctk.CTkFrame(scroll_zone)
            item_row.pack(fill="x", pady=5, padx=10)
            ctk.CTkLabel(item_row, text=f"{product} - {unit_price}$", font=("Arial", 16)).pack(side="left", padx=10)
            qty_box = ctk.CTkEntry(item_row, width=60, placeholder_text="0")
            qty_box.pack(side="right", padx=10)
            self.input_fields[product] = qty_box

        ctk.CTkButton(self, text="View Invoice", fg_color="#156CB3", font=("Arial", 16),
                      command=self.generate_invoice).pack(pady=20)
        ctk.CTkButton(self, text="Back", fg_color="#156CB3", font=("Arial", 16),
                      command=self.display_home_screen).pack()

    def request_admin_access(self):
        self.clear_interface()
        ctk.CTkLabel(self, text="Admin Authentication", font=("Arial", 24, "bold")).pack(pady=20)
        ctk.CTkLabel(self, text="Enter Password:", font=("Arial", 16)).pack(pady=10)
        pwd_field = ctk.CTkEntry(self, show="*", width=180)
        pwd_field.pack(pady=5)

        def validate_credentials():
            if pwd_field.get() == MASTER_KEY:
                self.open_admin_dashboard()
            else:
                messagebox.showerror("Access Denied", "Incorrect password!")

        ctk.CTkButton(self, text="Submit", fg_color="#156CB3", font=("Arial", 16),
                      command=validate_credentials).pack(pady=15)
        ctk.CTkButton(self, text="Back", fg_color="#156CB3", font=("Arial", 16),
                      command=self.display_home_screen).pack()

    def generate_invoice(self):
        self.order_list.clear()
        for item, field in self.input_fields.items():
            try:
                amount = int(field.get() or 0)
                if amount > 0:
                    self.order_list[item] = (amount, self.inventory[item])
            except ValueError:
                messagebox.showerror("Input Error", f"Invalid quantity for '{item}'!")
                return

        if not self.order_list:
            messagebox.showwarning("Empty Cart", "No items selected for purchase.")
            return

        self.clear_interface()
        ctk.CTkLabel(self, text="Shopping Invoice", font=("Arial", 24, "bold")).pack(pady=20)
        receipt_frame = ctk.CTkScrollableFrame(self, width=450, height=350)
        receipt_frame.pack(pady=10)

        total_cost = 0.0
        for item, (count, price) in self.order_list.items():
            line_total = count * price
            display_text = f"{item} × {count} = {line_total:.2f} $"
            ctk.CTkLabel(receipt_frame, text=display_text, font=("Arial", 16)).pack(anchor="w", pady=3)
            total_cost += line_total

        ctk.CTkLabel(receipt_frame, text=f"\n💰 Total Payable: {total_cost:.2f} $",
                     font=("Arial", 18, "bold")).pack(pady=10)
        ctk.CTkButton(self, text="Confirm Payment", fg_color="#3676A9", font=("Arial", 16),
                      command=self.finalize_transaction).pack(pady=10)
        ctk.CTkButton(self, text="Continue Shopping", fg_color="green", font=("Arial", 16),
                      command=self.render_shopping_view).pack()

    def finalize_transaction(self):
        messagebox.showinfo("Success", "Your order has been successfully processed!")
        self.display_home_screen()

    def open_admin_dashboard(self):
        self.clear_interface()
        ctk.CTkLabel(self, text="Admin Dashboard", font=("Arial", 24, "bold")).pack(pady=20)
        scroll_area = ctk.CTkScrollableFrame(self, width=450, height=350)
        scroll_area.pack(pady=10)
        self.admin_inputs = {}

        for product, price in self.inventory.items():
            entry_row = ctk.CTkFrame(scroll_area)
            entry_row.pack(fill="x", pady=5, padx=10)
            name_input = ctk.CTkEntry(entry_row, width=150)
            name_input.insert(0, product)
            name_input.pack(side="left", padx=5)
            price_input = ctk.CTkEntry(entry_row, width=80)
            price_input.insert(0, str(price))
            price_input.pack(side="left", padx=5)
            ctk.CTkButton(entry_row, text="Delete", width=50, fg_color="#3676A9",
                          command=lambda p=product: self.remove_item(p)).pack(side="right", padx=5)
            self.admin_inputs[product] = (name_input, price_input)

        ctk.CTkButton(self, text="Add New Product", font=("Arial", 16),
                      command=self.add_new_item).pack(pady=10)
        ctk.CTkButton(self, text="Save Changes", font=("Arial", 16),
                      command=self.apply_admin_updates).pack(pady=5)
        ctk.CTkButton(self, text="Back", font=("Arial", 16),
                      command=self.display_home_screen).pack(pady=10)

    def add_new_item(self):
        self.clear_interface()
        ctk.CTkLabel(self, text="Add Product", font=("Arial", 24, "bold")).pack(pady=20)
        ctk.CTkLabel(self, text="Product Name:", font=("Arial", 14)).pack(pady=10)
        name_box = ctk.CTkEntry(self, width=200)
        name_box.pack()
        ctk.CTkLabel(self, text="Unit Price:", font=("Arial", 14)).pack(pady=10)
        price_box = ctk.CTkEntry(self, width=200)
        price_box.pack()

        def register_product():
            try:
                item_name = name_box.get().strip()
                item_price = float(price_box.get())
                if item_name:
                    self.inventory[item_name] = item_price
                    self.persist_inventory()
                    messagebox.showinfo("Success", f"'{item_name}' added to inventory.")
                    self.open_admin_dashboard()
                else:
                    messagebox.showwarning("Invalid Input", "Product name cannot be empty.")
            except ValueError:
                messagebox.showerror("Error", "Price must be a valid number.")

        ctk.CTkButton(self, text="Confirm", font=("Arial", 16), fg_color="#3676A9",
                      command=register_product).pack(pady=20)
        ctk.CTkButton(self, text="Back", fg_color="#156CB3", font=("Arial", 16),
                      command=self.display_home_screen).pack()

    def remove_item(self, item_name):
        if messagebox.askyesno("Confirm Deletion", f"Remove '{item_name}' from inventory?"):
            self.inventory.pop(item_name, None)
            self.persist_inventory()
            self.open_admin_dashboard()

    def apply_admin_updates(self):
        updated_stock = {}
        for original_name, (name_widget, price_widget) in self.admin_inputs.items():
            new_name = name_widget.get().strip()
            try:
                new_price = float(price_widget.get())
                if new_name:
                    updated_stock[new_name] = new_price
                else:
                    messagebox.showwarning("Warning", f"Skipped empty product name (was '{original_name}').")
            except ValueError:
                messagebox.showerror("Error", f"Invalid price for '{new_name or original_name}'!")
                return

        self.inventory = updated_stock
        self.persist_inventory()
        messagebox.showinfo("Saved", "Inventory changes saved successfully!")

    def clear_interface(self):
        for widget in self.winfo_children():
            widget.destroy()


if __name__ == "__main__":
    application = MarketManager()
    application.mainloop()
