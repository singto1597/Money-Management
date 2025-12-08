import customtkinter as ctk
import db
import db_function as db_func

import customtkinter as ctk
import db
import db_function as db_func
from tkinter import ttk

from tkcalendar import DateEntry
from datetime import datetime

def apply_date_entry_style():
    """สร้าง Style สำหรับ DateEntry ให้เป็น Dark Mode"""
    style = ttk.Style()
    if 'clam' in style.theme_names():
        style.theme_use('clam')
    
    # ตั้งค่าสีของช่องกรอกวันที่ (Entry) และปุ่มลูกศร
    style.configure('my.DateEntry',
                    fieldbackground='#343638', # สีพื้นหลังช่องกรอก (เทาเข้ม)
                    background='#343638',      # สีพื้นหลังปุ่มลูกศร
                    foreground='white',        # สีตัวอักษร
                    arrowcolor='white',        # สีลูกศร
                    borderwidth=0)             # ขอบบางๆ

class PaymentRow(ctk.CTkFrame):
    def __init__(self, master, account_map, default_amount="", **kwargs):
        super().__init__(master, **kwargs)
        self.account_map = account_map
    
        self.all_accounts_data = db.getDB("Accounts") 
        self.account_types = list(set([acc['account_type'] for acc in self.all_accounts_data]))
        self.account_types.sort()

        self.grid_columnconfigure(2, weight=1)

        # 1. Dropdown เลือกประเภท (Type Filter)
        self.type_combo = ctk.CTkComboBox(self, width=100, values=["All"] + self.account_types, 
                                          command=self.filter_accounts)
        self.type_combo.set("All")
        self.type_combo.grid(row=0, column=0, padx=5, pady=5)

        # 2. Dropdown เลือกบัญชี (Account Selection)
        self.acc_combo = ctk.CTkComboBox(self, values=list(account_map.keys()))
        self.acc_combo.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        # 3. ช่องกรอกเงิน
        self.amount_entry = ctk.CTkEntry(self, placeholder_text="0.00", width=100)
        if default_amount:
            self.amount_entry.insert(0, str(default_amount))
        self.amount_entry.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        # 4. ปุ่มลบ
        self.btn_del = ctk.CTkButton(self, text="X", width=30, fg_color="red", command=self.destroy_row)
        self.btn_del.grid(row=0, column=3, padx=5, pady=5)
    def filter_accounts(self, selected_type):
        """ฟังก์ชันกรองรายชื่อบัญชีเมื่อเลือกประเภท"""
        if selected_type == "All":
            filtered_names = list(self.account_map.keys())
        else:
            filtered_names = [acc['account_name'] for acc in self.all_accounts_data if acc['account_type'] == selected_type]
        
        self.acc_combo.configure(values=filtered_names)
        if filtered_names:
            self.acc_combo.set(filtered_names[0])
        else:
            self.acc_combo.set("")
    def destroy_row(self):
        self.destroy()
    def get_data(self):
        acc_name = self.acc_combo.get()
        amount_str = self.amount_entry.get()
        
        try:
            amount = float(amount_str)
        except ValueError:
            amount = 0.0
            
        acc_id = self.account_map.get(acc_name)
        return acc_name, acc_id, amount
    def update_account_map(self, new_map):
        """อัปเดตข้อมูลเมื่อมีการเพิ่มบัญชีใหม่"""
        self.account_map = new_map
        self.all_accounts_data = db.getDB("Accounts") 
        self.account_types = list(set([acc['account_type'] for acc in self.all_accounts_data]))
        self.account_types.sort()
        self.type_combo.configure(values=["All"] + self.account_types)
        
        self.type_combo.set("All")
        self.acc_combo.configure(values=list(new_map.keys()))
class TransactionFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        apply_date_entry_style()

        self.accounts_map = { row["account_name"]: row["account_id"] for row in db.getDB("Accounts") }
        raw_income = db.getDB("Categories", condition="category_type = ?", conditionValues=("income",))
        self.income_map = { row["category_name"]: row["category_id"] for row in raw_income }
        
        raw_expense = db.getDB("Categories", condition="category_type = ?", conditionValues=("expense",))
        self.expense_map = { row["category_name"]: row["category_id"] for row in raw_expense }
        
        self.payment_rows = []

        self.grid_columnconfigure(0, weight=0) 
        self.grid_columnconfigure(1, weight=1) 

        ctk.CTkLabel(self, text="วันที่:").grid(row=0, column=0, padx=20, pady=10, sticky="e")
        self.date_entry = DateEntry(self, width=12, 
                                    style='my.DateEntry', # ใช้ Style ที่เราสร้าง
                                    background='#1F6AA5', # สีหัวปฏิทิน (น้ำเงิน CTk)
                                    foreground='white',   # สีตัวอักษรหัว
                                    borderwidth=2,
                                    date_pattern='yyyy-mm-dd',
                                    # --- สีปฏิทินข้างใน ---
                                    selectbackground='#1F6AA5', # วันที่ถูกเลือก
                                    normalbackground='#2B2B2B', # พื้นหลังวันธรรมดา (เทาดำ)
                                    normalforeground='white',   # ตัวอักษรวันธรรมดา
                                    weekendbackground='#2B2B2B',# พื้นหลังวันหยุด
                                    weekendforeground='#FF6B6B',# ตัวอักษรวันหยุด (แดงอ่อน)
                                    headersbackground='#202020',# แถบชื่อวัน (Mon, Tue)
                                    headersforeground='white')
        self.date_entry.grid(row=0, column=1, padx=20, pady=10, sticky="w")

        
        ctk.CTkLabel(self, text="ประเภท:").grid(row=1, column=0, padx=20, pady=10, sticky="e")
        self.type_seg_btn = ctk.CTkSegmentedButton(self, values=["รายจ่าย", "รายรับ"], command=self.update_category_list)
        self.type_seg_btn.set("รายจ่าย")
        self.type_seg_btn.grid(row=1, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self, text="รายการ:").grid(row=2, column=0, padx=20, pady=10, sticky="e")
        self.desc_entry = ctk.CTkEntry(self, placeholder_text="ซื้ออะไร / รับจากไหน")
        self.desc_entry.grid(row=2, column=1, padx=20, pady=10, sticky="ew")

        ctk.CTkLabel(self, text="หมวดหมู่:").grid(row=3, column=0, padx=20, pady=10, sticky="e")
        self.cat_combo = ctk.CTkComboBox(self, values=list(self.expense_map.keys()))
        self.cat_combo.grid(row=3, column=1, padx=20, pady=10, sticky="ew")

        # --- Row 4: ช่องทางชำระเงิน (ขยับลงมา) ---
        ctk.CTkLabel(self, text="ช่องทางชำระเงิน:").grid(row=4, column=0, padx=20, pady=10, sticky="ne")
        
        self.payments_container = ctk.CTkFrame(self, fg_color="transparent")
        self.payments_container.grid(row=4, column=1, padx=20, pady=10, sticky="ew")
        
        self.btn_add_split = ctk.CTkButton(self, text="+ เพิ่มช่องทางชำระ", 
                                           fg_color="gray", command=self.add_payment_row)
        self.btn_add_split.grid(row=5, column=1, padx=20, pady=0, sticky="w")

        self.submit_btn = ctk.CTkButton(self, text="บันทึกรายการ", height=40, command=self.submit_data)
        self.submit_btn.grid(row=6, column=0, columnspan=2, padx=20, pady=30, sticky="ew")
        
        self.add_payment_row()
    def add_payment_row(self):
        row = PaymentRow(self.payments_container, account_map=self.accounts_map)
        row.pack(fill="x", pady=2)
        self.payment_rows.append(row)
    def update_category_list(self, value):
        if value == "รายรับ":
            new_values = list(self.income_map.keys())
            self.submit_btn.configure(fg_color="green", hover_color="darkgreen")
        else:
            new_values = list(self.expense_map.keys())
            self.submit_btn.configure(fg_color="#3B8ED0", hover_color="#36719F")
        self.cat_combo.configure(values=new_values)
        self.cat_combo.set(new_values[0] if new_values else "-")
    def submit_data(self):
        category_name = self.cat_combo.get()
        transaction_type = self.type_seg_btn.get()
        desc = self.desc_entry.get()
        if not desc: desc = transaction_type

        selected_date = self.date_entry.get_date()
        full_datetime = selected_date.strftime('%Y-%m-%d') + datetime.now().strftime(' %H:%M:%S')

        if transaction_type == "รายรับ":
            category_id = self.income_map.get(category_name)
            multiplier = 1
        else:
            category_id = self.expense_map.get(category_name)
            multiplier = -1

        valid_rows = [r for r in self.payments_container.winfo_children() if isinstance(r, PaymentRow)]

        has_data = False
        for row in valid_rows:
            acc_name, acc_id, amount = row.get_data()
            
            if amount > 0 and acc_id is not None:
                has_data = True
                final_desc = f"{desc} ({acc_name})" 

                db_func.addTransaction(description=final_desc, 
                                       category_id=category_id, 
                                       amount=amount, 
                                       account_id=acc_id,
                                       date_input=full_datetime)
                
                current_acc_data = db.getDB("Accounts", condition=f"account_id={acc_id}")
                if current_acc_data:
                    current_bal = current_acc_data[0]["account_balance"]
                    new_bal = current_bal + (amount * multiplier)
                    
                    db_func.changeBalanceInAccount(balance=new_bal, id=acc_id)

        if has_data:
            print("บันทึกเสร็จสิ้น!")
            self.clear_inputs()
            self.update_view()
    def clear_inputs(self):
        self.desc_entry.delete(0, "end")
        self.date_entry.set_date(datetime.now())
        for widget in self.payments_container.winfo_children():
            widget.destroy()
        self.payment_rows = []
        self.add_payment_row()
    def update_view(self):
        self.accounts_map = { row["account_name"]: row["account_id"] for row in db.getDB("Accounts") }
        raw_income = db.getDB("Categories", condition="category_type = ?", conditionValues=("income",))
        self.income_map = { row["category_name"]: row["category_id"] for row in raw_income }
        
        raw_expense = db.getDB("Categories", condition="category_type = ?", conditionValues=("expense",))
        self.expense_map = { row["category_name"]: row["category_id"] for row in raw_expense }
        for widget in self.payments_container.winfo_children():
            if isinstance(widget, PaymentRow):
                widget.update_account_map(self.accounts_map)
class TransferFrame(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        apply_date_entry_style()
        self.accounts_map = {row["account_name"]: row["account_id"] for row in db.getDB("Accounts")}
        self.accounts_map_balance = { row["account_name"]: row["account_balance"] for row in db.getDB("Accounts") }
        # acc_names = list(self.accounts_map.keys())
        self.all_accounts_data = db.getDB("Accounts")

        self.grid_columnconfigure(2, weight=1)

        # --- แถว 0: วันที่ (Date Picker) ---
        self.lbl_date = ctk.CTkLabel(self, text="วันที่:")
        self.lbl_date.grid(row=0, column=0, padx=20, pady=10, sticky="e")
        
        
        self.date_entry = DateEntry(self, width=12, 
                                    style='my.DateEntry', # ใช้ Style
                                    background='#1F6AA5',
                                    foreground='white',
                                    borderwidth=2,
                                    date_pattern='yyyy-mm-dd',
                                    selectbackground='#1F6AA5',
                                    normalbackground='#2B2B2B',
                                    normalforeground='white',
                                    weekendbackground='#2B2B2B',
                                    weekendforeground='#FF6B6B',
                                    headersbackground='#202020',
                                    headersforeground='white')
        self.date_entry.grid(row=0, column=1, padx=20, pady=10, sticky="w")

        # --- แถว 1: จากกระเป๋า ---
        ctk.CTkLabel(self, text="จากกระเป๋า:").grid(row=1, column=0, padx=20, pady=10, sticky="e")
        
        # Filter From
        self.filter_from = ctk.CTkComboBox(self, width=100, values=["All"], command=self.on_filter_from)
        self.filter_from.grid(row=1, column=1, padx=5, pady=10)
        
        # Account From
        self.combo_from = ctk.CTkComboBox(self, values=[], command=self.update_from_account_balance)
        self.combo_from.grid(row=1, column=2, padx=5, pady=10, sticky="ew")
        
        self.lbl_from_balance = ctk.CTkLabel(master=self, text="...")
        self.lbl_from_balance.grid(row=2, column=2, padx=20, pady=0, sticky="w")

        # --- แถว 3: ไปกระเป๋า ---
        ctk.CTkLabel(self, text="ไปกระเป๋า:").grid(row=3, column=0, padx=20, pady=10, sticky="e")
        
        # Filter To
        self.filter_to = ctk.CTkComboBox(self, width=100, values=["All"], command=self.on_filter_to)
        self.filter_to.grid(row=3, column=1, padx=5, pady=10)
        
        # Account To
        self.combo_to = ctk.CTkComboBox(self, values=[], command=self.update_to_account_balance)
        self.combo_to.grid(row=3, column=2, padx=5, pady=10, sticky="ew")
        
        self.lbl_to_balance = ctk.CTkLabel(master=self, text="...")
        self.lbl_to_balance.grid(row=4, column=2, padx=20, pady=0, sticky="w")

        # --- แถว 5: จำนวนเงิน ---
        self.lbl_amt = ctk.CTkLabel(self, text="จำนวนเงิน:")
        self.entry_amt = ctk.CTkEntry(self, placeholder_text="0.00")
        
        self.lbl_amt.grid(row=5, column=0, padx=20, pady=10, sticky="e")
        self.entry_amt.grid(row=5, column=1, padx=20, pady=10, sticky="ew")

        # --- ปุ่ม ---
        self.btn_submit = ctk.CTkButton(self, text="ยืนยันการโอน", command=self.submit_transfer, fg_color="orange")
        self.btn_submit.grid(row=6, column=0, columnspan=2, padx=20, pady=20, sticky="ew")
        
        self.update_view()
    def on_filter_from(self, type_name):
        self.filter_account_combo(type_name, self.combo_from)
        self.update_from_account_balance(self.combo_from.get()) # อัปเดตยอดเงินด้วย

    def on_filter_to(self, type_name):
        self.filter_account_combo(type_name, self.combo_to)
        self.update_to_account_balance(self.combo_to.get())
    def filter_account_combo(self, type_name, combo_widget):
        if type_name == "All":
            filtered = list(self.accounts_map.keys())
        else:
            filtered = [acc['account_name'] for acc in self.all_accounts_data if acc['account_type'] == type_name]
        
        combo_widget.configure(values=filtered)
        if filtered: combo_widget.set(filtered[0])
        else: combo_widget.set("")
    def set_transfer_data(self, from_acc, to_acc, amount):
        """ฟังก์ชันสำหรับรับค่าจากหน้า Settle มากรอกให้อัตโนมัติ"""
        self.update_view()
        self.update_view()
        if from_acc: 
            self.filter_from.set("All") # รีเซ็ตกรองเป็น All เพื่อให้หาเจอแน่ๆ
            self.on_filter_from("All")
            self.combo_from.set(from_acc)
        if to_acc: 
            self.filter_to.set("All")
            self.on_filter_to("All")
            self.combo_to.set(to_acc)

        self.entry_amt.delete(0, "end")
        if amount: self.entry_amt.insert(0, str(amount))
        self.update_from_account_balance(from_acc)
        self.update_to_account_balance(to_acc)

    def submit_transfer(self):
        acc_from_name = self.combo_from.get()
        acc_to_name = self.combo_to.get()
        amount = self.entry_amt.get()
        
        selected_date = self.date_entry.get_date() 
        full_datetime = selected_date.strftime('%Y-%m-%d') + datetime.now().strftime(' %H:%M:%S')

        if not amount: return
        try:
            amount = float(amount)
        except ValueError: return

        if amount == 0 or acc_from_name == acc_to_name: return

        # ส่ง full_datetime ไปบันทึก
        db_func.transferMoney(amount=amount, 
                              from_acc_id=self.accounts_map.get(acc_from_name), 
                              to_acc_id=self.accounts_map.get(acc_to_name),
                              date_input=full_datetime) # <--- ส่งวันที่ไป
        
        self.entry_amt.delete(0, "end")
        self.update_view()
        print("โอนสำเร็จ!")
    def update_from_account_balance(self, choise):
        self.from_balance = self.accounts_map_balance.get(choise, 0)
        self.lbl_from_balance.configure(text=f"มีจำนวนเงิน {self.from_balance}")
    def update_to_account_balance(self, choise):
        self.to_balance = self.accounts_map_balance.get(choise, 0)
        self.lbl_to_balance.configure(text=f"มีจำนวนเงิน {self.to_balance}")
    def reload_from_db(self):
        # โหลดข้อมูลใหม่ทั้งหมด
        self.all_accounts_data = db.getDB("Accounts")
        self.accounts_map = {row["account_name"]: row["account_id"] for row in self.all_accounts_data}
        self.accounts_map_balance = {row["account_name"]: row["account_balance"] for row in self.all_accounts_data}
        
        # อัปเดตตัวกรองประเภท
        types = list(set([acc['account_type'] for acc in self.all_accounts_data]))
        types.sort()
        types = ["All"] + types
        
        # ตั้งค่าตัวกรองใหม่ (แต่พยายามคงค่าเดิมที่เลือกไว้ถ้ามี)
        current_filter_from = self.filter_from.get()
        current_filter_to = self.filter_to.get()
        
        self.filter_from.configure(values=types)
        self.filter_to.configure(values=types)
        
        if current_filter_from not in types: self.filter_from.set("All")
        if current_filter_to not in types: self.filter_to.set("All")
    def update_view(self):
        """เรียกเมื่อสลับมาหน้าโอนเงิน"""
        self.reload_from_db()
        
        # รีเฟรชลิสต์บัญชีตามตัวกรองปัจจุบัน
        self.on_filter_from(self.filter_from.get())
        self.on_filter_to(self.filter_to.get())
        
        self.update_from_account_balance(self.combo_from.get())
        self.update_to_account_balance(self.combo_to.get())
class AddPage(ctk.CTkTabview): 
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)

        self.add("ทั่วไป")
        self.add("โอนเงิน")

        self.general_frame = TransactionFrame(master=self.tab("ทั่วไป"))
        self.general_frame.pack(fill="both", expand=True)

        self.transfer_frame = TransferFrame(master=self.tab("โอนเงิน"))
        self.transfer_frame.pack(fill="both", expand=True)
        self.configure(command=self.refresh_data)
    def refresh_data(self):
        self.general_frame.update_view()
        self.transfer_frame.update_view()
    def switch_to_transfer_and_fill(self, from_acc, to_acc, amount):
        """ฟังก์ชันกระโดดมาแท็บโอนเงินและกรอกข้อมูล"""
        self.set("โอนเงิน") # สลับแท็บ
        self.transfer_frame.set_transfer_data(from_acc, to_acc, amount)