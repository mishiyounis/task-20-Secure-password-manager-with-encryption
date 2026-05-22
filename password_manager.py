import customtkinter as ctk
from tkinter import messagebox, ttk
import secrets
import string
import sqlite3

from database import *

# ==================== CONFIGURATION ====================
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

# ==================== MAIN GUI APPLICATION ====================
class PasswordManager:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Secure Password Manager")
        self.root.geometry("1200x700")
        
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (1200 // 2)
        y = (self.root.winfo_screenheight() // 2) - (700 // 2)
        self.root.geometry(f"1200x700+{x}+{y}")
        
        # Initialize database
        init_database()
        
        self.main_container = ctk.CTkFrame(self.root, fg_color="#f0f2f5")
        self.main_container.pack(fill="both", expand=True)
        
        # Show master password screen first
        self.show_master_screen()
        self.root.mainloop()
    
    def clear_window(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
    
    def copy_to_clipboard(self, text, button, original_text):
        """Copy text to clipboard using tkinter and show temporary message"""
        self.root.clipboard_clear()
        self.root.clipboard_append(text)
        self.root.update()
        button.configure(text="Copied!")
        self.root.after(2000, lambda: button.configure(text=original_text))
    
    def show_master_screen(self):
        self.clear_window()
        
        # Center card
        center_frame = ctk.CTkFrame(self.main_container, fg_color="transparent")
        center_frame.pack(expand=True, fill="both")
        
        card = ctk.CTkFrame(center_frame, width=900, height=400, corner_radius=20,
                           fg_color="white", border_width=1, border_color="#E0E0E0")
        card.pack(expand=True)
        
        ctk.CTkLabel(card, text="Secure Password Manager", font=ctk.CTkFont(size=28, weight="bold"),
                    text_color="#2C3E50").pack(pady=(30, 10))
        
        ctk.CTkLabel(card, text="Protect your passwords with encryption", font=ctk.CTkFont(size=14),
                    text_color="#7F8C8D").pack(pady=(0, 40))
        
        if is_master_password_set():
            ctk.CTkLabel(card, text="Enter Master Password", font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="#2C3E50").pack(pady=(10, 10))
            
            self.master_entry = ctk.CTkEntry(card, width=300, height=40, show="*",
                                            placeholder_text="Master Password",
                                            fg_color="#F8F9FA", border_color="#E0E0E0")
            self.master_entry.pack(pady=10)
            
            ctk.CTkButton(card, text="Unlock", width=200, height=45,
                         fg_color="#3498DB", hover_color="#2980B9",
                         font=ctk.CTkFont(size=14, weight="bold"),
                         command=self.unlock_app).pack(pady=20)
        else:
            ctk.CTkLabel(card, text="Set Master Password", font=ctk.CTkFont(size=16, weight="bold"),
                        text_color="#2C3E50").pack(pady=(10, 10))
            
            ctk.CTkLabel(card, text="This password will be required to access the app", 
                        font=ctk.CTkFont(size=12), text_color="#7F8C8D").pack()
            
            self.master_entry = ctk.CTkEntry(card, width=300, height=40, show="*",
                                            placeholder_text="Master Password",
                                            fg_color="#F8F9FA", border_color="#E0E0E0")
            self.master_entry.pack(pady=10)
            
            self.confirm_entry = ctk.CTkEntry(card, width=300, height=40, show="*",
                                             placeholder_text="Confirm Password",
                                             fg_color="#F8F9FA", border_color="#E0E0E0")
            self.confirm_entry.pack(pady=10)
            
            ctk.CTkButton(card, text="Set Master Password", width=200, height=45,
                         fg_color="#27AE60", hover_color="#1E8449",
                         font=ctk.CTkFont(size=14, weight="bold"),
                         command=self.set_master).pack(pady=20)
        
        self.master_entry.bind('<Return>', lambda e: self.unlock_app() if is_master_password_set() else self.set_master())
    
    def set_master(self):
        password = self.master_entry.get()
        confirm = self.confirm_entry.get()
        
        if not password:
            messagebox.showerror("Error", "Please enter a master password!")
            return
        
        if password != confirm:
            messagebox.showerror("Error", "Passwords do not match!")
            return
        
        if len(password) < 4:
            messagebox.showerror("Error", "Master password must be at least 4 characters!")
            return
        
        set_master_password(password)
        messagebox.showinfo("Success", "Master password set successfully!")
        self.show_master_screen()
    
    def unlock_app(self):
        password = self.master_entry.get()
        
        if not password:
            messagebox.showerror("Error", "Please enter master password!")
            return
        
        if verify_master_password(password):
            self.show_main_screen()
        else:
            messagebox.showerror("Error", "Invalid master password!")
    
    def show_main_screen(self):
        self.clear_window()
        
        # Sidebar
        sidebar = ctk.CTkFrame(self.main_container, width=260, corner_radius=0, fg_color="white")
        sidebar.pack(side="left", fill="y")
        sidebar.configure(border_width=1, border_color="#E0E0E0")
        
        ctk.CTkLabel(sidebar, text="Password Manager", font=ctk.CTkFont(size=22, weight="bold"),
                    text_color="#3498DB").pack(pady=(30, 20))
        
        nav_buttons = [
            ("Dashboard", self.show_dashboard),
            ("Add New Password", self.show_add_password),
            ("View Passwords", self.show_view_passwords),
            ("Search Credentials", self.show_search),
            ("Password Generator", self.show_generator),
            ("Exit", self.root.quit),
        ]
        
        for text, command in nav_buttons:
            btn = ctk.CTkButton(sidebar, text=text, command=command,
                               fg_color="transparent", text_color="#2C3E50",
                               hover_color="#E8F0FE", anchor="w", height=45,
                               font=ctk.CTkFont(size=13, weight="bold"),
                               corner_radius=10)
            btn.pack(pady=5, padx=15, fill="x")
        
        self.main_content = ctk.CTkFrame(self.main_container, fg_color="#f0f2f5", corner_radius=0)
        self.main_content.pack(side="right", fill="both", expand=True)
        
        self.show_dashboard()
    
    def show_dashboard(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.main_content, height=120, fg_color="#3498DB", corner_radius=0)
        header.pack(fill="x")
        
        ctk.CTkLabel(header, text="Password Manager Dashboard", font=ctk.CTkFont(size=28, weight="bold"),
                    text_color="white").pack(pady=40)
        
        stats = get_stats()
        
        stats_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        stats_frame.pack(pady=30, padx=30, fill="x")
        
        cards = [
            ("Saved Passwords", str(stats['total']), "#3498DB"),
            ("Encryption", "Active", "#27AE60"),
            ("Security", "High", "#E74C3C"),
        ]
        
        for i, (title, value, color) in enumerate(cards):
            card = ctk.CTkFrame(stats_frame, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            stats_frame.grid_columnconfigure(i, weight=1)
            
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=14, weight="bold"),
                        text_color="#7F8C8D").pack(pady=(20, 5))
            ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=32, weight="bold"),
                        text_color=color).pack(pady=(5, 20))
        
        # Info section
        info_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        info_frame.pack(pady=20, padx=30, fill="x")
        
        ctk.CTkLabel(info_frame, text="Security Information", font=ctk.CTkFont(size=18, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=20, pady=(15, 10))
        
        info_text = """
        • All passwords are encrypted using Fernet (symmetric encryption)
        • Master password is required to access the application
        • Encrypted data is stored in SQLite database
        • Encryption key is stored locally (keep it safe!)
        • Copy passwords to clipboard with auto-clear after 2 seconds
        """
        
        ctk.CTkLabel(info_frame, text=info_text, font=ctk.CTkFont(size=12),
                    text_color="#7F8C8D", justify="left").pack(anchor="w", padx=20, pady=(0, 20))
    
    def show_add_password(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.main_content, height=80, fg_color="#27AE60", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Add New Password", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="white").pack(pady=25)
        
        card = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=20, border_width=1, border_color="#E0E0E0")
        card.pack(expand=True, fill="both", padx=40, pady=40)
        
        ctk.CTkLabel(card, text="Website / App Name:", font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=30, pady=(20, 5))
        website_entry = ctk.CTkEntry(card, width=400, height=40, placeholder_text="e.g., Google, Facebook, Bank App",
                                    fg_color="#F8F9FA", border_color="#E0E0E0")
        website_entry.pack(anchor="w", padx=30, pady=5)
        
        ctk.CTkLabel(card, text="Username / Email:", font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=30, pady=(15, 5))
        username_entry = ctk.CTkEntry(card, width=400, height=40, placeholder_text="username@example.com",
                                     fg_color="#F8F9FA", border_color="#E0E0E0")
        username_entry.pack(anchor="w", padx=30, pady=5)
        
        ctk.CTkLabel(card, text="Password:", font=ctk.CTkFont(size=14, weight="bold"),
                    text_color="#2C3E50").pack(anchor="w", padx=30, pady=(15, 5))
        
        password_frame = ctk.CTkFrame(card, fg_color="transparent")
        password_frame.pack(anchor="w", padx=30, pady=5)
        
        password_entry = ctk.CTkEntry(password_frame, width=350, height=40, show="*",
                                     fg_color="#F8F9FA", border_color="#E0E0E0")
        password_entry.pack(side="left")
        
        def toggle_password():
            if password_entry.cget("show") == "*":
                password_entry.configure(show="")
                toggle_btn.configure(text="Hide")
            else:
                password_entry.configure(show="*")
                toggle_btn.configure(text="Show")
        
        toggle_btn = ctk.CTkButton(password_frame, text="Show", width=50, height=40,
                                  fg_color="#95A5A6", hover_color="#7F8C8D",
                                  command=toggle_password)
        toggle_btn.pack(side="left", padx=5)
        
        def generate_random_password():
            chars = string.ascii_letters + string.digits + "!@#$%^&*"
            password = ''.join(secrets.choice(chars) for _ in range(12))
            password_entry.delete(0, 'end')
            password_entry.insert(0, password)
        
        ctk.CTkButton(card, text="Generate Strong Password", width=200, height=35,
                     fg_color="#9B59B6", hover_color="#8E44AD",
                     font=ctk.CTkFont(size=12),
                     command=generate_random_password).pack(anchor="w", padx=30, pady=5)
        
        def save_password():
            website = website_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get()
            
            if not all([website, username, password]):
                messagebox.showerror("Error", "All fields are required!")
                return
            
            try:
                add_password(website, username, password)
                messagebox.showinfo("Success", "Password saved securely!")
                website_entry.delete(0, 'end')
                username_entry.delete(0, 'end')
                password_entry.delete(0, 'end')
            except sqlite3.IntegrityError:
                messagebox.showerror("Error", "Entry already exists for this website and username!")
        
        ctk.CTkButton(card, text="Save Password", width=300, height=45,
                     fg_color="#27AE60", hover_color="#1E8449",
                     font=ctk.CTkFont(size=14, weight="bold"),
                     command=save_password).pack(pady=30)
    
    def show_view_passwords(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.main_content, height=80, fg_color="#3498DB", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Saved Passwords", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="white").pack(pady=25)
        
        table_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        table_frame.pack(expand=True, fill="both", padx=30, pady=20)
        
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background="white", foreground="#2C3E50", rowheight=40, fieldbackground="white")
        style.configure("Treeview.Heading", background="#F8F9FA", foreground="#2C3E50", font=('Segoe UI', 11, 'bold'))
        style.map('Treeview', background=[('selected', '#3498DB')])
        
        columns = ('ID', 'Website', 'Username', 'Created', 'Actions')
        tree = ttk.Treeview(table_frame, columns=columns, show='headings', height=18)
        
        tree.heading('ID', text='ID')
        tree.heading('Website', text='Website')
        tree.heading('Username', text='Username')
        tree.heading('Created', text='Created')
        tree.heading('Actions', text='Actions')
        
        tree.column('ID', width=50, anchor='center')
        tree.column('Website', width=200, anchor='center')
        tree.column('Username', width=250, anchor='center')
        tree.column('Created', width=150, anchor='center')
        tree.column('Actions', width=200, anchor='center')
        
        scrollbar = ttk.Scrollbar(table_frame, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        scrollbar.pack(side='right', fill='y', pady=10)
        
        buttons_frame = ctk.CTkFrame(self.main_content, fg_color="transparent")
        buttons_frame.pack(pady=10)
        
        def refresh_table():
            for item in tree.get_children():
                tree.delete(item)
            
            passwords = get_all_passwords()
            for p in passwords:
                tree.insert('', 'end', values=(
                    p['id'], p['website'], p['username'], p['created_at'][:10], "View | Copy | Delete"
                ))
        
        def on_item_select(event):
            selected = tree.selection()
            if not selected:
                return
            
            item = tree.item(selected[0])
            password_id = item['values'][0]
            
            # Create popup menu 
            popup = ctk.CTkToplevel(self.root)
            popup.title("Password Options")
            popup.geometry("400x300")
            popup.resizable(False, False)
            
            # Make popup stay on top of main window
            popup.transient(self.root)
            popup.grab_set()
            popup.focus_force()
            
            # Center popup
            popup.update_idletasks()
            x = (popup.winfo_screenwidth() // 2) - (400 // 2)
            y = (popup.winfo_screenheight() // 2) - (300 // 2)
            popup.geometry(f"400x300+{x}+{y}")
            
            decrypted = get_decrypted_password(password_id)
            
            ctk.CTkLabel(popup, text="Password Details", font=ctk.CTkFont(size=18, weight="bold"),
                        text_color="#2C3E50").pack(pady=20)
            
            ctk.CTkLabel(popup, text=f"Website: {item['values'][1]}", font=ctk.CTkFont(size=13)).pack(pady=5)
            ctk.CTkLabel(popup, text=f"Username: {item['values'][2]}", font=ctk.CTkFont(size=13)).pack(pady=5)
            
            pass_frame = ctk.CTkFrame(popup, fg_color="transparent")
            pass_frame.pack(pady=10)
            
            ctk.CTkLabel(pass_frame, text="Password:", font=ctk.CTkFont(size=13, weight="bold")).pack(side="left")
            pass_label = ctk.CTkLabel(pass_frame, text="*" * 10, font=ctk.CTkFont(size=13), text_color="#3498DB")
            pass_label.pack(side="left", padx=10)
            
            def toggle_show_password():
                if pass_label.cget("text") == "*" * 10:
                    pass_label.configure(text=decrypted)
                    show_btn.configure(text="Hide")
                else:
                    pass_label.configure(text="*" * 10)
                    show_btn.configure(text="Show")
            
            show_btn = ctk.CTkButton(pass_frame, text="Show", width=50, height=25,
                                    fg_color="#3498DB", command=toggle_show_password)
            show_btn.pack(side="left", padx=5)
            
            def copy_password():
                self.copy_to_clipboard(decrypted, copy_btn, "Copy")
            
            copy_btn = ctk.CTkButton(popup, text="Copy to Clipboard", width=200, height=35,
                                    fg_color="#27AE60", hover_color="#1E8449",
                                    command=copy_password)
            copy_btn.pack(pady=10)
            
            def delete_entry():
                if messagebox.askyesno("Confirm Delete", "Delete this password entry?"):
                    delete_password(password_id)
                    popup.destroy()
                    refresh_table()
                    messagebox.showinfo("Success", "Entry deleted!")
            
            ctk.CTkButton(popup, text="Delete Entry", width=200, height=35,
                         fg_color="#E74C3C", hover_color="#C0392B",
                         command=delete_entry).pack(pady=5)
            
            def update_password():
                dialog = ctk.CTkInputDialog(text="Enter new password:", title="Update Password")
                new_password = dialog.get_input()
                if new_password:
                    update_password(password_id, new_password)
                    messagebox.showinfo("Success", "Password updated!")
                    popup.destroy()
                    refresh_table()
            
            ctk.CTkButton(popup, text="Update Password", width=200, height=35,
                         fg_color="#F39C12", hover_color="#D68910",
                         command=update_password).pack(pady=5)
        
        tree.bind('<Double-1>', on_item_select)
        refresh_table()
        
        ctk.CTkButton(buttons_frame, text="Refresh List", width=150, height=35,
                     fg_color="#3498DB", hover_color="#2980B9",
                     command=refresh_table).pack(side="left", padx=10)
    
    def show_search(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.main_content, height=80, fg_color="#9B59B6", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Search Credentials", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="white").pack(pady=25)
        
        card = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=20, border_width=1, border_color="#E0E0E0")
        card.pack(pady=20, padx=40, fill="x")
        
        search_frame = ctk.CTkFrame(card, fg_color="transparent")
        search_frame.pack(pady=20, padx=20, fill="x")
        
        ctk.CTkLabel(search_frame, text="Search:", font=ctk.CTkFont(size=14, weight="bold")).pack(side="left", padx=5)
        search_entry = ctk.CTkEntry(search_frame, width=400, height=40, placeholder_text="Website name or username...",
                                   fg_color="#F8F9FA", border_color="#E0E0E0")
        search_entry.pack(side="left", padx=10)
        
        results_frame = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=15, border_width=1, border_color="#E0E0E0")
        results_frame.pack(expand=True, fill="both", padx=40, pady=20)
        
        results_scroll = ctk.CTkScrollableFrame(results_frame, fg_color="transparent")
        results_scroll.pack(expand=True, fill="both", padx=10, pady=10)
        
        def do_search():
            for widget in results_scroll.winfo_children():
                widget.destroy()
            
            keyword = search_entry.get().strip()
            if not keyword:
                messagebox.showwarning("Warning", "Please enter search keyword!")
                return
            
            results = search_passwords(keyword)
            
            if not results:
                ctk.CTkLabel(results_scroll, text="No results found!", font=ctk.CTkFont(size=14),
                            text_color="#7F8C8D").pack(pady=50)
                return
            
            for result in results:
                result_card = ctk.CTkFrame(results_scroll, fg_color="#F8F9FA", corner_radius=10, border_width=1, border_color="#E0E0E0")
                result_card.pack(fill="x", pady=5)
                
                ctk.CTkLabel(result_card, text=f"Website: {result['website']}", font=ctk.CTkFont(size=14, weight="bold"),
                            text_color="#2C3E50").pack(anchor="w", padx=15, pady=(10, 2))
                ctk.CTkLabel(result_card, text=f"Username: {result['username']}", font=ctk.CTkFont(size=12),
                            text_color="#7F8C8D").pack(anchor="w", padx=15)
                ctk.CTkLabel(result_card, text=f"Added: {result['created_at'][:10]}", font=ctk.CTkFont(size=11),
                            text_color="#95A5A6").pack(anchor="w", padx=15, pady=(0, 10))
                
                def view_password(pid=result['id']):
                    decrypted = get_decrypted_password(pid)
                    popup = ctk.CTkToplevel(self.root)
                    popup.title("Password")
                    popup.geometry("350x200")
                    popup.resizable(False, False)
                    
                    # Make popup stay on top
                    popup.transient(self.root)
                    popup.grab_set()
                    popup.focus_force()
                    
                    popup.update_idletasks()
                    x = (popup.winfo_screenwidth() // 2) - (350 // 2)
                    y = (popup.winfo_screenheight() // 2) - (200 // 2)
                    popup.geometry(f"350x200+{x}+{y}")
                    
                    ctk.CTkLabel(popup, text="Decrypted Password", font=ctk.CTkFont(size=16, weight="bold"),
                                text_color="#2C3E50").pack(pady=20)
                    
                    pass_label = ctk.CTkLabel(popup, text="*" * 10, font=ctk.CTkFont(size=14, weight="bold"),
                                             text_color="#3498DB")
                    pass_label.pack(pady=10)
                    
                    def toggle():
                        if pass_label.cget("text") == "*" * 10:
                            pass_label.configure(text=decrypted)
                            toggle_btn.configure(text="Hide")
                        else:
                            pass_label.configure(text="*" * 10)
                            toggle_btn.configure(text="Show")
                    
                    toggle_btn = ctk.CTkButton(popup, text="Show", width=100, height=35,
                                              fg_color="#3498DB", command=toggle)
                    toggle_btn.pack(pady=5)
                    
                    def copy():
                        self.copy_to_clipboard(decrypted, copy_btn, "Copy")
                    
                    copy_btn = ctk.CTkButton(popup, text="Copy to Clipboard", width=150, height=35,
                                            fg_color="#27AE60", command=copy)
                    copy_btn.pack(pady=10)
                
                btn_frame = ctk.CTkFrame(result_card, fg_color="transparent")
                btn_frame.pack(anchor="e", padx=15, pady=(0, 10))
                
                ctk.CTkButton(btn_frame, text="View Password", width=100, height=30,
                             fg_color="#3498DB", command=view_password).pack(side="left", padx=5)
        
        ctk.CTkButton(search_frame, text="Search", width=100, command=do_search,
                     fg_color="#9B59B6", hover_color="#8E44AD").pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="Clear", width=100, command=lambda: [search_entry.delete(0, 'end'), do_search()],
                     fg_color="#95A5A6", hover_color="#7F8C8D").pack(side="left", padx=5)
    
    def show_generator(self):
        self.clear_content()
        
        header = ctk.CTkFrame(self.main_content, height=80, fg_color="#E74C3C", corner_radius=0)
        header.pack(fill="x")
        ctk.CTkLabel(header, text="Password Generator", font=ctk.CTkFont(size=24, weight="bold"),
                    text_color="white").pack(pady=25)
        
        card = ctk.CTkFrame(self.main_content, fg_color="white", corner_radius=20, border_width=1, border_color="#E0E0E0")
        card.pack(expand=True, fill="both", padx=40, pady=40)
        
        ctk.CTkLabel(card, text="Generate Strong Passwords", font=ctk.CTkFont(size=20, weight="bold"),
                    text_color="#2C3E50").pack(pady=20)
        
        length_frame = ctk.CTkFrame(card, fg_color="transparent")
        length_frame.pack(pady=10)
        
        ctk.CTkLabel(length_frame, text="Password Length:", font=ctk.CTkFont(size=14)).pack(side="left", padx=10)
        length_var = ctk.IntVar(value=12)
        length_slider = ctk.CTkSlider(length_frame, from_=6, to=24, number_of_steps=18, variable=length_var, width=200)
        length_slider.pack(side="left", padx=10)
        length_label = ctk.CTkLabel(length_frame, text="12", font=ctk.CTkFont(size=14))
        length_label.pack(side="left", padx=10)
        
        def update_length(value):
            length_label.configure(text=str(int(value)))
        
        length_slider.configure(command=update_length)
        
        options_frame = ctk.CTkFrame(card, fg_color="transparent")
        options_frame.pack(pady=10)
        
        use_upper = ctk.BooleanVar(value=True)
        use_lower = ctk.BooleanVar(value=True)
        use_digits = ctk.BooleanVar(value=True)
        use_symbols = ctk.BooleanVar(value=True)
        
        ctk.CTkCheckBox(options_frame, text="Uppercase (A-Z)", variable=use_upper,
                       fg_color="#27AE60").pack(side="left", padx=10)
        ctk.CTkCheckBox(options_frame, text="Lowercase (a-z)", variable=use_lower,
                       fg_color="#27AE60").pack(side="left", padx=10)
        ctk.CTkCheckBox(options_frame, text="Digits (0-9)", variable=use_digits,
                       fg_color="#27AE60").pack(side="left", padx=10)
        ctk.CTkCheckBox(options_frame, text="Symbols (!@#$%)", variable=use_symbols,
                       fg_color="#27AE60").pack(side="left", padx=10)
        
        result_frame = ctk.CTkFrame(card, fg_color="#F8F9FA", corner_radius=10)
        result_frame.pack(fill="x", padx=30, pady=20)
        
        generated_password = ctk.CTkLabel(result_frame, text="Click Generate to create a password", 
                                         font=ctk.CTkFont(size=16, weight="bold"),
                                         text_color="#3498DB")
        generated_password.pack(pady=20)
        
        def generate():
            length = int(length_var.get())
            
            chars = ""
            if use_upper.get():
                chars += string.ascii_uppercase
            if use_lower.get():
                chars += string.ascii_lowercase
            if use_digits.get():
                chars += string.digits
            if use_symbols.get():
                chars += "!@#$%^&*"
            
            if not chars:
                messagebox.showerror("Error", "Select at least one character type!")
                return
            
            password = ''.join(secrets.choice(chars) for _ in range(length))
            generated_password.configure(text=password)
        
        def copy_generated():
            self.copy_to_clipboard(generated_password.cget("text"), copy_btn, "Copy to Clipboard")
        
        ctk.CTkButton(card, text="Generate Password", width=200, height=40,
                     fg_color="#E74C3C", hover_color="#C0392B",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     command=generate).pack(pady=10)
        
        copy_btn = ctk.CTkButton(card, text="Copy to Clipboard", width=200, height=40,
                                fg_color="#27AE60", hover_color="#1E8449",
                                font=ctk.CTkFont(size=13, weight="bold"),
                                command=copy_generated)
        copy_btn.pack(pady=10)
    
    def clear_content(self):
        for widget in self.main_content.winfo_children():
            widget.destroy()

# ==================== RUN ====================
if __name__ == "__main__":
    app = PasswordManager()