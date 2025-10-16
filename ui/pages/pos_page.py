import sqlite3
import os
from datetime import datetime
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QLineEdit, QMessageBox,
    QHeaderView, QDoubleSpinBox, QSpinBox, QComboBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QFont
import qtawesome as qta


class POSPage(QWidget):
    def __init__(self):
        super().__init__()

        self.db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "database", "inventory.db"))
        self.cart_items = []

        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # ----------- القسم الأيسر (نقطة البيع) -----------
        left_panel = QVBoxLayout()

        title = QLabel("نقطة البيع")
        title_font = QFont("Cairo", 18, QFont.Weight.Bold)
        title.setFont(title_font)
        title.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        left_panel.addWidget(title)

        # شريط البحث والإضافة
        search_layout = QHBoxLayout()
        search_layout.setDirection(QHBoxLayout.Direction.RightToLeft)
        search_layout.setSpacing(12)
        search_layout.setContentsMargins(8, 8, 8, 8)

        # ====== ملصق الباركود ======
        barcode_label = QLabel("الباركود:")
        barcode_label.setFont(QFont("Cairo", 11, QFont.Weight.Bold))
        barcode_label.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        barcode_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        barcode_label.setFixedWidth(70)  # اضبط حسب الحاجة

        # ====== حقل الباركود ======
        self.barcode_input = QLineEdit()
        self.barcode_input.setPlaceholderText("أدخل الباركود أو ابحث عن منتج...")
        self.barcode_input.setAlignment(Qt.AlignmentFlag.AlignLeft)
        self.barcode_input.setLayoutDirection(Qt.LayoutDirection.LeftToRight)
        barcode_font = QFont("Cairo", 11, QFont.Weight.Bold)
        self.barcode_input.setFont(barcode_font)
        self.barcode_input.setMinimumWidth(220)
        self.barcode_input.setMaxLength(64)
        self.barcode_input.returnPressed.connect(self.add_item_by_barcode)
        self.barcode_input.setStyleSheet("""
            QLineEdit { padding: 6px 8px; border-radius:6px; border:1px solid #3a3a3a; background:#1f1f1f; color:#fff; }
        """)

        # ====== ملصق المنتج ======
        product_label = QLabel("المنتج:")
        product_label.setFont(QFont("Cairo", 11, QFont.Weight.Bold))
        product_label.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        product_label.setAlignment(Qt.AlignmentFlag.AlignRight | Qt.AlignmentFlag.AlignVCenter)
        product_label.setFixedWidth(60)

        # ====== القائمة المنسدلة للمنتجات ======
        self.product_combo = QComboBox()
        self.product_combo.setEditable(True)
        self.product_combo.setMinimumHeight(36)
        self.product_combo.setMinimumWidth(300)   # عرض أكبر لعرض اسم المنتج بالكامل
        self.product_combo.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        combo_font = QFont("Cairo", 11, QFont.Weight.Bold)
        self.product_combo.setFont(combo_font)
        if self.product_combo.lineEdit():
            line_edit = self.product_combo.lineEdit()
            line_edit.setFont(combo_font)
            line_edit.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            line_edit.setAlignment(Qt.AlignmentFlag.AlignCenter)
            line_edit.setStyleSheet("QLineEdit { padding:6px; border:none; background:transparent; color:#fff; }")
        self.product_combo.setStyleSheet("""
            QComboBox { padding:4px 8px; border-radius:6px; border:1px solid #3a3a3a; background:#1f1f1f; color:#fff; }
            QComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: left center; width:28px; border-left:1px solid #2f2f2f; }
            QComboBox QAbstractItemView { text-align: right; background:#2a2a2a; color:#fff; }
        """)
        self.load_products_to_combo()

        # ====== زر الإضافة ======
        add_btn = QPushButton("  إضافة")
        add_btn.setIcon(qta.icon('fa5s.plus', color='white'))
        add_btn.setIconSize(QSize(16, 16))
        add_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        add_btn_font = QFont("Cairo", 11, QFont.Weight.Bold)
        add_btn_font.setBold(True)
        add_btn.setFont(add_btn_font)
        add_btn.setMinimumHeight(36)
        add_btn.clicked.connect(self.add_item_from_combo)
        add_btn.setStyleSheet("QPushButton { background:#0b84ff; color:#fff; border-radius:6px; padding:6px 10px;}")

        # ====== إضافة عناصر الشريط (ترتيب RTL مناسب) ======
        # نضيف الأزرار/المدخلات بالترتيب: زر الإضافة - combo - ملصق المنتج - barcode - ملصق الباركود
        search_layout.addWidget(add_btn)
        search_layout.addWidget(self.product_combo)
        search_layout.addWidget(product_label)
        search_layout.addWidget(self.barcode_input)
        search_layout.addWidget(barcode_label)

        left_panel.addLayout(search_layout)

        # ----------- جدول السلة -----------
        self.cart_table = QTableWidget()
        self.cart_table.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.cart_table.horizontalHeader().setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.cart_table.verticalHeader().setDefaultSectionSize(50)
        self.cart_table.setColumnCount(7)
        self.cart_table.setHorizontalHeaderLabels([
            "الرقم", "المنتج", "سعر البيع", "الكمية", "المجموع", "الربح", "حذف"
        ])

        self.cart_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.cart_table.setFont(QFont("Cairo", 11, QFont.Weight.Bold))
        self.cart_table.horizontalHeader().setFont(QFont("Cairo", 11, QFont.Weight.Bold))
        self.cart_table.setAlternatingRowColors(True)
        self.cart_table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        left_panel.addWidget(self.cart_table)

        main_layout.addLayout(left_panel, 3)

        # ----------- القسم الأيمن (ملخص الفاتورة) -----------
        right_panel = QVBoxLayout()

        summary_label = QLabel("ملخص الفاتورة")
        summary_label.setFont(title_font)
        summary_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_panel.addWidget(summary_label)

        self.total_label = QLabel("الإجمالي: 0.00")
        self.total_label.setFont(QFont("Cairo", 15, QFont.Weight.Bold))
        self.total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.total_label.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        right_panel.addWidget(self.total_label)

        discount_layout = QHBoxLayout()
        discount_layout.setDirection(QHBoxLayout.Direction.LeftToRight)

        discount_label = QLabel("الخصم:")
        discount_label.setFont(QFont("Cairo", 12, QFont.Weight.Bold))
        discount_layout.addWidget(discount_label)

        self.discount_input = QDoubleSpinBox()
        self.discount_input.setMaximum(999999.99)
        self.discount_input.setDecimals(2)
        self.discount_input.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.discount_input.setAlignment(Qt.AlignmentFlag.AlignRight)
        self.discount_input.setFont(QFont("Cairo", 11, QFont.Weight.Bold))
        self.discount_input.valueChanged.connect(self.update_totals)
        discount_layout.addWidget(self.discount_input)
        right_panel.addLayout(discount_layout)

        self.net_total_label = QLabel("الصافي: 0.00")
        self.net_total_label.setFont(QFont("Cairo", 18, QFont.Weight.Bold))
        self.net_total_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_panel.addWidget(self.net_total_label)

        self.profit_label = QLabel("الربح: 0.00")
        self.profit_label.setFont(QFont("Cairo", 15, QFont.Weight.Bold))
        self.profit_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        right_panel.addWidget(self.profit_label)

        right_panel.addStretch()

        complete_btn = QPushButton("إتمام البيع  ")
        complete_btn.setMinimumHeight(55)
        complete_btn.setFont(QFont("Cairo", 15, QFont.Weight.Bold))
        complete_btn.setIcon(qta.icon('fa5s.check-circle', color='white'))
        complete_btn.setIconSize(QSize(24, 24))
        complete_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        complete_btn.clicked.connect(self.complete_sale)
        right_panel.addWidget(complete_btn)

        clear_btn = QPushButton("مسح الكل  ")
        clear_btn.setMinimumHeight(45)
        clear_btn.setIcon(qta.icon('fa5s.eraser', color='white'))
        clear_btn.setIconSize(QSize(18, 18))
        clear_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        clear_btn.clicked.connect(self.clear_cart)
        right_panel.addWidget(clear_btn)

        main_layout.addLayout(right_panel, 1)

    # ---------------- الدوال ----------------

    def load_products_to_combo(self):
        self.product_combo.clear()
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name FROM products ORDER BY name")
            products = cursor.fetchall()
            for pid, name in products:
                self.product_combo.addItem(name, pid)
            conn.close()
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل تحميل المنتجات: {str(e)}")

    def add_item_by_barcode(self):
        barcode = self.barcode_input.text().strip()
        if not barcode:
            return
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, sell_price, buy_price, quantity FROM products WHERE barcode = ?", (barcode,))
            product = cursor.fetchone()
            conn.close()
            if product:
                if product[4] <= 0:
                    QMessageBox.warning(self, "تحذير", "المنتج غير متوفر في المخزون")
                    return
                self.add_to_cart(product[0], product[1], product[2], product[3], product[4])
                self.barcode_input.clear()
            else:
                QMessageBox.warning(self, "تحذير", "المنتج غير موجود")
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل البحث: {str(e)}")

    def add_item_from_combo(self):
        product_id = self.product_combo.currentData()
        if not product_id:
            return
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            cursor.execute("SELECT id, name, sell_price, buy_price, quantity FROM products WHERE id = ?", (product_id,))
            product = cursor.fetchone()
            conn.close()
            if product:
                if product[4] <= 0:
                    QMessageBox.warning(self, "تحذير", "المنتج غير متوفر في المخزون")
                    return
                self.add_to_cart(product[0], product[1], product[2], product[3], product[4])
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل إضافة المنتج: {str(e)}")

    def add_to_cart(self, product_id, name, sell_price, buy_price, available_qty):
        for item in self.cart_items:
            if item['id'] == product_id:
                if item['quantity'] < available_qty:
                    item['quantity'] += 1
                    self.refresh_cart_table()
                    return
                else:
                    QMessageBox.warning(self, "تحذير", "الكمية المطلوبة غير متوفرة في المخزون")
                    return
        self.cart_items.append({
            'id': product_id,
            'name': name,
            'sell_price': sell_price,
            'buy_price': buy_price,
            'quantity': 1,
            'available_qty': available_qty
        })
        self.refresh_cart_table()

    def refresh_cart_table(self):
        self.cart_table.setRowCount(0)
        for item in self.cart_items:
            row = self.cart_table.rowCount()
            self.cart_table.insertRow(row)

            subtotal = item['sell_price'] * item['quantity']
            profit = (item['sell_price'] - item['buy_price']) * item['quantity']

            # الرقم
            id_item = QTableWidgetItem(str(item['id']))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 0, id_item)

            # المنتج
            name_item = QTableWidgetItem(item['name'])
            name_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 1, name_item)

            # سعر البيع
            price_item = QTableWidgetItem(f"{item['sell_price']:.2f}")
            price_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 2, price_item)

            # الكمية
            qty_spinbox = QSpinBox()
            qty_spinbox.setMinimum(1)
            qty_spinbox.setMaximum(item['available_qty'])
            qty_spinbox.setValue(item['quantity'])
            qty_spinbox.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            qty_spinbox.valueChanged.connect(lambda val, idx=row: self.update_quantity(idx, val))
            qty_spinbox.setMinimumWidth(80)
            self.cart_table.setCellWidget(row, 3, qty_spinbox)

            # المجموع
            subtotal_item = QTableWidgetItem(f"{subtotal:.2f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 4, subtotal_item)

            # الربح
            profit_item = QTableWidgetItem(f"{profit:.2f}")
            profit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 5, profit_item)

            # حذف
            del_btn = QPushButton("حذف  ")
            del_btn.setIcon(qta.icon('fa5s.trash', color='#f44336'))
            del_btn.setIconSize(QSize(14, 14))
            del_btn.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
            del_btn.clicked.connect(lambda checked, idx=row: self.remove_from_cart(idx))
            del_btn.setMinimumHeight(30)
            del_btn.setStyleSheet("QPushButton { background:#263238; color:#fff; border-radius:6px; padding:4px 10px; }")
            self.cart_table.setCellWidget(row, 6, del_btn)

        # ضبط محاذاة كل الخلايا (تأمين)
        for r in range(self.cart_table.rowCount()):
            for c in range(self.cart_table.columnCount()):
                item_widget = self.cart_table.item(r, c)
                if item_widget:
                    # إذا كانت الخلية نص (اسم المنتج) نجعلها يمين-منتصف، للأرقام نجعلها وسط-منتصف
                    if c == 1:
                        item_widget.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)
                    else:
                        item_widget.setTextAlignment(Qt.AlignmentFlag.AlignCenter | Qt.AlignmentFlag.AlignVCenter)

        self.update_totals()

    def update_quantity(self, row, quantity):
        if row < len(self.cart_items):
            self.cart_items[row]['quantity'] = quantity
            subtotal = self.cart_items[row]['sell_price'] * quantity
            profit = (self.cart_items[row]['sell_price'] - self.cart_items[row]['buy_price']) * quantity
            subtotal_item = QTableWidgetItem(f"{subtotal:.2f}")
            subtotal_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 4, subtotal_item)
            profit_item = QTableWidgetItem(f"{profit:.2f}")
            profit_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.cart_table.setItem(row, 5, profit_item)
            self.update_totals()

    def remove_from_cart(self, row):
        if row < len(self.cart_items):
            del self.cart_items[row]
            self.refresh_cart_table()

    def update_totals(self):
        total = sum(item['sell_price'] * item['quantity'] for item in self.cart_items)
        discount = self.discount_input.value()
        net_total = max(0, total - discount)
        profit = sum((item['sell_price'] - item['buy_price']) * item['quantity'] for item in self.cart_items)

        self.total_label.setText(f"الإجمالي: {total:.2f}")
        self.net_total_label.setText(f"الصافي: {net_total:.2f}")
        self.profit_label.setText(f"الربح: {profit:.2f}")

    def complete_sale(self):
        if not self.cart_items:
            QMessageBox.warning(self, "تحذير", "السلة فارغة")
            return

        total = sum(item['sell_price'] * item['quantity'] for item in self.cart_items)
        discount = self.discount_input.value()
        net_total = max(0, total - discount)
        profit = sum((item['sell_price'] - item['buy_price']) * item['quantity'] for item in self.cart_items)

        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()

            cursor.execute("""
                INSERT INTO sales (total, discount, net_total, profit)
                VALUES (?, ?, ?, ?)
            """, (total, discount, net_total, profit))

            sale_id = cursor.lastrowid

            for item in self.cart_items:
                item_subtotal = item['sell_price'] * item['quantity']
                item_profit = (item['sell_price'] - item['buy_price']) * item['quantity']

                cursor.execute("""
                    INSERT INTO sale_items (sale_id, product_id, quantity, price, subtotal, profit)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (sale_id, item['id'], item['quantity'], item['sell_price'], item_subtotal, item_profit))

                cursor.execute("""
                    UPDATE products SET quantity = quantity - ? WHERE id = ?
                """, (item['quantity'], item['id']))

            conn.commit()
            conn.close()

            QMessageBox.information(self, "نجح", f"تمت عملية البيع بنجاح\nالإجمالي: {net_total:.2f}")
            self.clear_cart()
        except Exception as e:
            QMessageBox.critical(self, "خطأ", f"فشل إتمام البيع: {str(e)}")

    def clear_cart(self):
        self.cart_items.clear()
        self.discount_input.setValue(0)
        self.refresh_cart_table()

    def showEvent(self, event):
        super().showEvent(event)
        self.load_products_to_combo()
