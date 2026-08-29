"""
Main POS Cashier Transaction Dashboard Window
Modern Red & White UI, Product Grid, Barcode Search, Live Cart, Calculations, and Payment Trigger.
"""

import customtkinter as ctk
from datetime import datetime
from typing import Dict, Any, Optional, Callable

import config
from core.products import product_service
from core.cart import cart_service
from core.auth import auth_service
from ui.components.product_card import ProductCard
from ui.payment_modal import PaymentModal
from ui.printer_settings_modal import PrinterSettingsModal

class POSDashboardWindow(ctk.CTkToplevel):
    def __init__(self, master, current_user: Dict[str, Any], on_logout_callback: Callable[[], None]):
        super().__init__(master)
        
        self.current_user = current_user
        self.on_logout = on_logout_callback
        
        # Window setup
        self.title(f"{config.APP_NAME} - Layar Kasir Transaksi Penjualan")
        self.geometry("1240x780")
        self.minsize(1050, 700)
        self.configure(fg_color=config.COLORS["bg_main"])
        
        self._center_window()

        # State variables
        self.selected_category = "Semua Kategori"
        self.customer_name = "Pelanggan Umum"
        self.product_cards = []

        # Build UI
        self._setup_layout()
        self._build_header()
        self._build_catalog_panel()
        self._build_cart_panel()
        self._build_status_bar()
        self._start_clock()

        # Initial Load
        self._render_products()
        self._refresh_cart_ui()

        # Keyboard Shortcuts
        self.bind("<F12>", lambda e: self._open_payment_modal())
        self.bind("<F2>", lambda e: self.search_entry.focus_set())
        
        # Handle Close
        self.protocol("WM_DELETE_WINDOW", self._handle_logout)

    def _center_window(self):
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - 1240) // 2
        y = (screen_height - 780) // 2
        self.geometry(f"1240x780+{max(0, x)}+{max(0, y)}")

    def _setup_layout(self):
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=6, minsize=650) # Catalog (Left & Center)
        self.grid_columnconfigure(1, weight=4, minsize=420) # Cart (Right)

    # -------------------------------------------------------------
    # 1. HEADER BAR
    # -------------------------------------------------------------
    def _build_header(self):
        header = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["bg_sidebar"],
            corner_radius=0,
            height=64
        )
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        # Brand / Store Info
        left_box = ctk.CTkFrame(header, fg_color="transparent")
        left_box.pack(side="left", padx=20, pady=10)

        ctk.CTkLabel(
            left_box,
            text=f"🔴 {config.APP_NAME}",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=18, weight="bold"),
            text_color=config.COLORS["text_light"]
        ).pack(side="left", padx=(0, 12))

        ctk.CTkLabel(
            left_box,
            text=f"|  {config.STORE_NAME}  •  {config.TERMINAL_ID}",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            text_color="#FECDD3"
        ).pack(side="left")

        # Right Controls: Cashier Info & Actions
        right_box = ctk.CTkFrame(header, fg_color="transparent")
        right_box.pack(side="right", padx=20, pady=10)

        # Live Clock
        self.clock_lbl = ctk.CTkLabel(
            right_box,
            text="00:00:00",
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            text_color=config.COLORS["text_light"]
        )
        self.clock_lbl.pack(side="left", padx=(0, 16))

        # Cashier Profile Pill
        cashier_pill = ctk.CTkFrame(
            right_box,
            fg_color="#7F1D1D",
            corner_radius=20,
            border_width=1,
            border_color="#B91C1C"
        )
        cashier_pill.pack(side="left", padx=(0, 12))

        avatar = self.current_user.get("avatar_icon", "👤")
        name = self.current_user.get("name", "Kasir")
        role = self.current_user.get("role", "Kasir")

        ctk.CTkLabel(
            cashier_pill,
            text=f"{avatar}  {name} ({role})",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_light"]
        ).pack(padx=14, pady=4)

        # Printer Settings Button
        btn_printer = ctk.CTkButton(
            right_box,
            text="⚙️ Setting Printer",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#7F1D1D",
            hover_color="#991B1B",
            text_color="#FEE2E2",
            border_width=1,
            border_color="#B91C1C",
            corner_radius=8,
            height=32,
            command=self._open_printer_settings
        )
        btn_printer.pack(side="left", padx=(0, 8))

        # Logout / End Shift Button
        btn_logout = ctk.CTkButton(
            right_box,
            text="Tutup Shift / Logout 🚪",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#B91C1C",
            hover_color="#991B1B",
            text_color="#FFFFFF",
            corner_radius=8,
            height=32,
            command=self._handle_logout
        )
        btn_logout.pack(side="left")

    # -------------------------------------------------------------
    # 2. CATALOG & SEARCH PANEL (LEFT)
    # -------------------------------------------------------------
    def _build_catalog_panel(self):
        catalog_container = ctk.CTkFrame(self, fg_color="transparent")
        catalog_container.grid(row=1, column=0, sticky="nsew", padx=(16, 8), pady=12)
        catalog_container.grid_rowconfigure(2, weight=1)
        catalog_container.grid_columnconfigure(0, weight=1)

        # Top Bar: Search Box & Barcode Scanner Input
        search_box = ctk.CTkFrame(
            catalog_container,
            fg_color=config.COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        search_box.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        search_icon = ctk.CTkLabel(
            search_box,
            text="🔍",
            font=ctk.CTkFont(size=14)
        )
        search_icon.pack(side="left", padx=(12, 6), pady=8)

        self.search_entry = ctk.CTkEntry(
            search_box,
            placeholder_text="Ketik nama produk, SKU, atau scan barcode... (F2)",
            font=ctk.CTkFont(size=13),
            border_width=0,
            fg_color="transparent",
            height=36
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=4, pady=6)
        self.search_entry.bind("<KeyRelease>", lambda e: self._on_search_change())
        self.search_entry.bind("<Return>", lambda e: self._on_barcode_scan())

        # Category Filter Pills
        cat_scroll = ctk.CTkScrollableFrame(
            catalog_container,
            fg_color="transparent",
            orientation="horizontal",
            height=44
        )
        cat_scroll.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        self.cat_buttons = {}
        categories = product_service.get_categories()

        for cat in categories:
            is_active = (cat == self.selected_category)
            btn = ctk.CTkButton(
                cat_scroll,
                text=cat,
                font=ctk.CTkFont(size=12, weight="bold" if is_active else "normal"),
                fg_color=config.COLORS["primary"] if is_active else config.COLORS["bg_card"],
                text_color=config.COLORS["text_light"] if is_active else config.COLORS["text_dark"],
                hover_color=config.COLORS["primary_hover"] if is_active else config.COLORS["primary_subtle"],
                border_width=1,
                border_color=config.COLORS["primary"] if is_active else config.COLORS["border_light"],
                corner_radius=20,
                height=32,
                command=lambda c=cat: self._on_category_select(c)
            )
            btn.pack(side="left", padx=4)
            self.cat_buttons[cat] = btn

        # Product Cards Grid (Scrollable)
        self.grid_scroll = ctk.CTkScrollableFrame(
            catalog_container,
            fg_color=config.COLORS["bg_card"],
            corner_radius=14,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        self.grid_scroll.grid(row=2, column=0, sticky="nsew")

        # Responsive grid columns (3 or 4 columns)
        for col in range(4):
            self.grid_scroll.grid_columnconfigure(col, weight=1, uniform="col")

    def _render_products(self):
        # Clear existing cards
        for widget in self.grid_scroll.winfo_children():
            widget.destroy()

        query = self.search_entry.get()
        products = product_service.filter_products(query, self.selected_category)

        if not products:
            empty_lbl = ctk.CTkLabel(
                self.grid_scroll,
                text="📦 Produk tidak ditemukan.\nCoba kata kunci lain atau pilih kategori Semua.",
                font=ctk.CTkFont(size=13),
                text_color=config.COLORS["text_muted"]
            )
            empty_lbl.grid(row=0, column=0, columnspan=4, pady=60)
            return

        columns_count = 4
        for idx, prod in enumerate(products):
            r = idx // columns_count
            c = idx % columns_count
            card = ProductCard(
                self.grid_scroll,
                product=prod,
                on_add_callback=self._add_product_to_cart
            )
            card.grid(row=r, column=c, padx=6, pady=6, sticky="nsew")

    def _on_search_change(self):
        self._render_products()

    def _on_barcode_scan(self):
        code = self.search_entry.get().strip()
        if not code:
            return
        
        prod = product_service.find_by_barcode(code)
        if prod:
            self._add_product_to_cart(prod)
            self.search_entry.delete(0, "end")
            self._render_products()

    def _on_category_select(self, cat: str):
        self.selected_category = cat
        for c_name, btn in self.cat_buttons.items():
            if c_name == cat:
                btn.configure(
                    fg_color=config.COLORS["primary"],
                    text_color=config.COLORS["text_light"],
                    border_color=config.COLORS["primary"]
                )
            else:
                btn.configure(
                    fg_color=config.COLORS["bg_card"],
                    text_color=config.COLORS["text_dark"],
                    border_color=config.COLORS["border_light"]
                )
        self._render_products()

    # -------------------------------------------------------------
    # 3. CART & TRANSACTION PANEL (RIGHT)
    # -------------------------------------------------------------
    def _build_cart_panel(self):
        cart_panel = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        cart_panel.grid(row=1, column=1, sticky="nsew", padx=(8, 16), pady=12)
        cart_panel.grid_rowconfigure(1, weight=1)
        cart_panel.grid_columnconfigure(0, weight=1)

        # Cart Header
        header_box = ctk.CTkFrame(cart_panel, fg_color="transparent")
        header_box.grid(row=0, column=0, sticky="ew", padx=16, pady=(16, 8))

        top_row = ctk.CTkFrame(header_box, fg_color="transparent")
        top_row.pack(fill="x")

        self.trx_id_lbl = ctk.CTkLabel(
            top_row,
            text=cart_service.get_transaction_id(),
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            text_color=config.COLORS["primary"]
        )
        self.trx_id_lbl.pack(side="left")

        btn_clear = ctk.CTkButton(
            top_row,
            text="🗑️ Reset",
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            hover_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["error"],
            width=65,
            height=26,
            command=self._clear_cart
        )
        btn_clear.pack(side="right")

        # Customer Selector Row
        cust_row = ctk.CTkFrame(header_box, fg_color="transparent")
        cust_row.pack(fill="x", pady=(6, 0))

        ctk.CTkLabel(
            cust_row,
            text="Pelanggan:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config.COLORS["text_muted"]
        ).pack(side="left", padx=(0, 6))

        self.cust_menu = ctk.CTkOptionMenu(
            cust_row,
            values=["Pelanggan Umum", "Member VIP (Diskon 5%)", "Karyawan Toko (Diskon 10%)"],
            font=ctk.CTkFont(size=11),
            fg_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["text_dark"],
            button_color=config.COLORS["primary"],
            button_hover_color=config.COLORS["primary_hover"],
            corner_radius=6,
            height=26,
            command=self._on_customer_change
        )
        self.cust_menu.pack(side="left", fill="x", expand=True)

        # Scrollable Cart Items List
        self.cart_items_scroll = ctk.CTkScrollableFrame(
            cart_panel,
            fg_color=config.COLORS["bg_main"],
            corner_radius=10,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        self.cart_items_scroll.grid(row=1, column=0, sticky="nsew", padx=16, pady=6)
        self.cart_items_scroll.grid_columnconfigure(0, weight=1)

        # Summary & Checkout Bottom Section
        summary_box = ctk.CTkFrame(cart_panel, fg_color="transparent")
        summary_box.grid(row=2, column=0, sticky="ew", padx=16, pady=(8, 16))

        # Subtotal, Diskon, PPN breakdown
        calc_card = ctk.CTkFrame(
            summary_box,
            fg_color=config.COLORS["bg_main"],
            corner_radius=10,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        calc_card.pack(fill="x", pady=(0, 10))

        def make_calc_row(label, default_val):
            row = ctk.CTkFrame(calc_card, fg_color="transparent")
            row.pack(fill="x", padx=12, pady=3)
            lbl = ctk.CTkLabel(row, text=label, font=ctk.CTkFont(size=11), text_color=config.COLORS["text_muted"])
            lbl.pack(side="left")
            val = ctk.CTkLabel(row, text=default_val, font=ctk.CTkFont(size=11, weight="bold"), text_color=config.COLORS["text_dark"])
            val.pack(side="right")
            return val

        self.lbl_subtotal = make_calc_row("Subtotal Belanja:", "Rp 0")
        self.lbl_discount = make_calc_row("Potongan Diskon:", "Rp 0")
        self.lbl_tax = make_calc_row("PPN (11%):", "Rp 0")

        # Grand Total Highlight Banner
        grand_total_card = ctk.CTkFrame(
            summary_box,
            fg_color=config.COLORS["primary"],
            corner_radius=12
        )
        grand_total_card.pack(fill="x", pady=(0, 10))

        gt_row = ctk.CTkFrame(grand_total_card, fg_color="transparent")
        gt_row.pack(fill="x", padx=14, pady=10)

        ctk.CTkLabel(
            gt_row,
            text="TOTAL AKHIR",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            text_color="#FEE2E2"
        ).pack(side="left")

        self.lbl_grand_total = ctk.CTkLabel(
            gt_row,
            text="Rp 0",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=22, weight="bold"),
            text_color=config.COLORS["text_light"]
        )
        self.lbl_grand_total.pack(side="right")

        # Pay Now Button
        self.btn_pay = ctk.CTkButton(
            summary_box,
            text="💳  BAYAR SEKARANG (F12)",
            font=ctk.CTkFont(family=config.FONTS["family"], size=14, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=10,
            height=48,
            command=self._open_payment_modal
        )
        self.btn_pay.pack(fill="x")

    def _refresh_cart_ui(self):
        # Clear items list
        for w in self.cart_items_scroll.winfo_children():
            w.destroy()

        items = cart_service.get_items_list()

        if not items:
            empty = ctk.CTkLabel(
                self.cart_items_scroll,
                text="🛒 Keranjang Masih Kosong\nKlik produk di sebelah kiri untuk menambahkan.",
                font=ctk.CTkFont(size=12),
                text_color=config.COLORS["text_muted"]
            )
            empty.pack(pady=40)
            self.btn_pay.configure(state="disabled")
        else:
            self.btn_pay.configure(state="normal")
            for item in items:
                self._create_cart_item_row(item)

        # Update Summary Labels
        subtotal = cart_service.get_subtotal()
        disc = cart_service.get_discount_amount()
        tax = cart_service.get_tax_amount()
        grand_total = cart_service.get_grand_total()

        self.lbl_subtotal.configure(text=f"Rp {subtotal:,}")
        self.lbl_discount.configure(text=f"-Rp {disc:,}" if disc > 0 else "Rp 0")
        self.lbl_tax.configure(text=f"Rp {tax:,}")
        self.lbl_grand_total.configure(text=f"Rp {grand_total:,}")
        self.trx_id_lbl.configure(text=cart_service.get_transaction_id())

    def _create_cart_item_row(self, item: Dict[str, Any]):
        card = ctk.CTkFrame(
            self.cart_items_scroll,
            fg_color=config.COLORS["bg_card"],
            corner_radius=8,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        card.pack(fill="x", pady=4, padx=4)

        # Row 1: Icon + Title + Remove button
        r1 = ctk.CTkFrame(card, fg_color="transparent")
        r1.pack(fill="x", padx=10, pady=(8, 2))

        ctk.CTkLabel(
            r1,
            text=f"{item['icon']} {item['name']}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"],
            anchor="w",
            wraplength=230,
            justify="left"
        ).pack(side="left", fill="x", expand=True)

        btn_del = ctk.CTkButton(
            r1,
            text="✕",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="transparent",
            hover_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["error"],
            width=22,
            height=22,
            corner_radius=4,
            command=lambda p_id=item["id"]: self._remove_item_from_cart(p_id)
        )
        btn_del.pack(side="right")

        # Row 2: Price x Qty adjuster ... Subtotal
        r2 = ctk.CTkFrame(card, fg_color="transparent")
        r2.pack(fill="x", padx=10, pady=(0, 8))

        ctk.CTkLabel(
            r2,
            text=f"@ Rp {item['price']:,}",
            font=ctk.CTkFont(size=11),
            text_color=config.COLORS["text_muted"]
        ).pack(side="left", padx=(0, 8))

        # Adjuster `[-] [qty] [+]`
        adj_box = ctk.CTkFrame(r2, fg_color="transparent")
        adj_box.pack(side="left")

        btn_minus = ctk.CTkButton(
            adj_box,
            text="-",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=24,
            height=24,
            corner_radius=4,
            fg_color=config.COLORS["bg_main"],
            hover_color=config.COLORS["primary_light"],
            text_color=config.COLORS["text_dark"],
            command=lambda p_id=item["id"], q=item["qty"]: self._update_item_qty(p_id, q - 1)
        )
        btn_minus.pack(side="left", padx=1)

        qty_lbl = ctk.CTkLabel(
            adj_box,
            text=str(item["qty"]),
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config.COLORS["text_dark"],
            width=28
        )
        qty_lbl.pack(side="left", padx=2)

        btn_plus = ctk.CTkButton(
            adj_box,
            text="+",
            font=ctk.CTkFont(size=12, weight="bold"),
            width=24,
            height=24,
            corner_radius=4,
            fg_color=config.COLORS["bg_main"],
            hover_color=config.COLORS["primary_light"],
            text_color=config.COLORS["text_dark"],
            command=lambda p_id=item["id"], q=item["qty"]: self._update_item_qty(p_id, q + 1)
        )
        btn_plus.pack(side="left", padx=1)

        # Subtotal
        ctk.CTkLabel(
            r2,
            text=f"Rp {item['subtotal']:,}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["primary"]
        ).pack(side="right")

    def _add_product_to_cart(self, product: Dict[str, Any]):
        cart_service.add_item(product, qty=1)
        self._refresh_cart_ui()

    def _update_item_qty(self, product_id: str, new_qty: int):
        cart_service.update_qty(product_id, new_qty)
        self._refresh_cart_ui()

    def _remove_item_from_cart(self, product_id: str):
        cart_service.remove_item(product_id)
        self._refresh_cart_ui()

    def _clear_cart(self):
        cart_service.clear_cart()
        self._refresh_cart_ui()

    def _on_customer_change(self, val: str):
        self.customer_name = val
        if "VIP" in val:
            cart_service.set_discount_percent(5.0)
        elif "Karyawan" in val:
            cart_service.set_discount_percent(10.0)
        else:
            cart_service.set_discount_percent(0.0)
        self._refresh_cart_ui()

    def _open_payment_modal(self):
        grand_total = cart_service.get_grand_total()
        if grand_total <= 0:
            return

        PaymentModal(
            master=self,
            grand_total=grand_total,
            cashier_name=self.current_user.get("name", "Kasir"),
            customer_name=self.customer_name,
            on_success_callback=self._on_payment_success
        )

    def _on_payment_success(self, trx_record: Dict[str, Any]):
        # Refresh product stock in grid & cart
        self._render_products()
        self._refresh_cart_ui()

    # -------------------------------------------------------------
    # 4. STATUS BAR & CLOCK
    # -------------------------------------------------------------
    def _build_status_bar(self):
        status_bar = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["bg_card"],
            corner_radius=0,
            height=28,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        status_bar.grid(row=2, column=0, columnspan=2, sticky="ew")
        status_bar.grid_propagate(False)

        shortcuts_txt = "⚡ Shortcut: [F2] Cari Produk / Scan  •  [F12] Pembayaran  •  [Esc] Tutup Dialog"
        ctk.CTkLabel(
            status_bar,
            text=shortcuts_txt,
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color=config.COLORS["text_muted"]
        ).pack(side="left", padx=16)

        ver_txt = f"{config.APP_NAME} {config.APP_VERSION}"
        ctk.CTkLabel(
            status_bar,
            text=ver_txt,
            font=ctk.CTkFont(size=11),
            text_color=config.COLORS["text_muted"]
        ).pack(side="right", padx=16)

    def _start_clock(self):
        now = datetime.now()
        self.clock_lbl.configure(text=now.strftime("%H:%M:%S"))
        self.after(1000, self._start_clock)

    def _open_printer_settings(self):
        PrinterSettingsModal(master=self)

    def _handle_logout(self):
        self.destroy()
        self.on_logout()
