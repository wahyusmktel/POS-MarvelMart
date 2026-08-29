"""
Modern Payment Modal & Thermal Receipt Preview
Supports Cash (with quick nominal buttons & auto-change), QRIS, and Debit/EDC.
Integrates automatic PDF generation and thermal printer output.
"""

import customtkinter as ctk
import os
import config
from core.cart import cart_service
from core.printer import printer_service
from typing import Callable, Dict, Any, Optional

class PaymentModal(ctk.CTkToplevel):
    def __init__(
        self,
        master,
        grand_total: int,
        cashier_name: str,
        customer_name: str,
        on_success_callback: Callable[[Dict[str, Any]], None]
    ):
        super().__init__(master)
        
        self.grand_total = grand_total
        self.cashier_name = cashier_name
        self.customer_name = customer_name
        self.on_success = on_success_callback
        
        self.selected_method = "Tunai"
        self.amount_paid = grand_total
        
        # Window setup
        self.title("Pembayaran Kasir")
        self.geometry("560x640")
        self.resizable(False, False)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=config.COLORS["bg_main"])
        
        self._center_window()
        self._build_ui()

    def _center_window(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() - 560) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - 640) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _build_ui(self):
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=24, pady=20)

        # Header Total Tagihan
        total_card = ctk.CTkFrame(
            content,
            fg_color=config.COLORS["primary"],
            corner_radius=14
        )
        total_card.pack(fill="x", pady=(0, 16))

        ctk.CTkLabel(
            total_card,
            text="TOTAL TAGIHAN BELANJA",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12, weight="bold"),
            text_color="#FEE2E2"
        ).pack(pady=(12, 2))

        self.total_display = ctk.CTkLabel(
            total_card,
            text=f"Rp {self.grand_total:,}",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=30, weight="bold"),
            text_color=config.COLORS["text_light"]
        )
        self.total_display.pack(pady=(0, 14))

        # Payment Methods Tabs
        method_frame = ctk.CTkFrame(
            content,
            fg_color=config.COLORS["bg_card"],
            corner_radius=10,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        method_frame.pack(fill="x", pady=(0, 16))
        method_frame.grid_columnconfigure((0, 1, 2), weight=1)

        self.btn_cash = ctk.CTkButton(
            method_frame,
            text="💵 Tunai (Cash)",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color=config.COLORS["primary"],
            text_color=config.COLORS["text_light"],
            corner_radius=8,
            height=36,
            command=lambda: self._select_method("Tunai")
        )
        self.btn_cash.grid(row=0, column=0, padx=4, pady=4, sticky="ew")

        self.btn_qris = ctk.CTkButton(
            method_frame,
            text="📱 QRIS",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="transparent",
            text_color=config.COLORS["text_muted"],
            hover_color=config.COLORS["primary_subtle"],
            corner_radius=8,
            height=36,
            command=lambda: self._select_method("QRIS")
        )
        self.btn_qris.grid(row=0, column=1, padx=4, pady=4, sticky="ew")

        self.btn_edc = ctk.CTkButton(
            method_frame,
            text="💳 Kartu EDC",
            font=ctk.CTkFont(size=12, weight="bold"),
            fg_color="transparent",
            text_color=config.COLORS["text_muted"],
            hover_color=config.COLORS["primary_subtle"],
            corner_radius=8,
            height=36,
            command=lambda: self._select_method("Kartu Debit")
        )
        self.btn_edc.grid(row=0, column=2, padx=4, pady=4, sticky="ew")

        # Dynamic Content Container
        self.body_container = ctk.CTkFrame(
            content,
            fg_color=config.COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        self.body_container.pack(fill="both", expand=True, pady=(0, 16))

        # Build Sub-panels
        self.cash_panel = self._build_cash_panel(self.body_container)
        self.qris_panel = self._build_qris_panel(self.body_container)
        self.edc_panel = self._build_edc_panel(self.body_container)

        self._select_method("Tunai")

        # Footer Action Buttons
        footer = ctk.CTkFrame(content, fg_color="transparent")
        footer.pack(fill="x")
        footer.grid_columnconfigure(0, weight=2)
        footer.grid_columnconfigure(1, weight=3)

        btn_cancel = ctk.CTkButton(
            footer,
            text="Batal (Esc)",
            font=ctk.CTkFont(size=12),
            fg_color="transparent",
            hover_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["text_muted"],
            border_width=1,
            border_color=config.COLORS["border_light"],
            corner_radius=10,
            height=44,
            command=self.destroy
        )
        btn_cancel.grid(row=0, column=0, padx=(0, 8), sticky="ew")

        self.btn_confirm = ctk.CTkButton(
            footer,
            text="Selesaikan & Cetak Struk 🖨️",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=10,
            height=44,
            command=self._confirm_payment
        )
        self.btn_confirm.grid(row=0, column=1, sticky="ew")

        self.bind("<Escape>", lambda e: self.destroy())

    # -------------------------------------------------------------
    # CASH PAYMENT PANEL
    # -------------------------------------------------------------
    def _build_cash_panel(self, parent) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(parent, fg_color="transparent")
        
        # Cash Input Field
        ctk.CTkLabel(
            panel,
            text="Nominal Uang Diterima (Rp):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(16, 6))

        self.cash_input = ctk.CTkEntry(
            panel,
            font=ctk.CTkFont(family="Consolas", size=18, weight="bold"),
            height=42,
            corner_radius=8,
            border_color=config.COLORS["border_red"]
        )
        self.cash_input.pack(fill="x", padx=20, pady=(0, 10))
        self.cash_input.insert(0, str(self.grand_total))
        self.cash_input.bind("<KeyRelease>", lambda e: self._on_cash_change())

        # Quick Nominal Buttons Grid
        ctk.CTkLabel(
            panel,
            text="Pecahan Cepat:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config.COLORS["text_muted"]
        ).pack(anchor="w", padx=20, pady=(0, 4))

        quick_grid = ctk.CTkFrame(panel, fg_color="transparent")
        quick_grid.pack(fill="x", padx=16, pady=(0, 12))
        quick_grid.grid_columnconfigure((0, 1, 2), weight=1)

        quick_nominals = [
            ("Uang Pas", self.grand_total),
            ("Rp 20.000", 20000),
            ("Rp 50.000", 50000),
            ("Rp 100.000", 100000),
            ("Rp 200.000", 200000),
            ("Rp 500.000", 500000),
        ]

        for idx, (label, val) in enumerate(quick_nominals):
            r, c = divmod(idx, 3)
            btn = ctk.CTkButton(
                quick_grid,
                text=label,
                font=ctk.CTkFont(size=11, weight="bold"),
                fg_color=config.COLORS["bg_card"],
                hover_color=config.COLORS["primary_light"],
                text_color=config.COLORS["text_dark"],
                border_width=1,
                border_color=config.COLORS["border_light"],
                corner_radius=6,
                height=32,
                command=lambda v=val: self._set_quick_nominal(v)
            )
            btn.grid(row=r, column=c, padx=3, pady=3, sticky="ew")

        # Kembalian Card
        change_card = ctk.CTkFrame(
            panel,
            fg_color=config.COLORS["primary_subtle"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=10
        )
        change_card.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            change_card,
            text="KEMBALIAN PELANGGAN:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config.COLORS["primary"]
        ).pack(pady=(8, 2))

        self.change_label = ctk.CTkLabel(
            change_card,
            text="Rp 0",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=22, weight="bold"),
            text_color=config.COLORS["text_dark"]
        )
        self.change_label.pack(pady=(0, 8))

        return panel

    # -------------------------------------------------------------
    # QRIS PANEL
    # -------------------------------------------------------------
    def _build_qris_panel(self, parent) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(parent, fg_color="transparent")
        
        # QR Code Mock Graphics
        qr_box = ctk.CTkFrame(
            panel,
            fg_color="#FFFFFF",
            border_width=2,
            border_color="#DC2626",
            corner_radius=12,
            width=180,
            height=180
        )
        qr_box.pack(pady=(16, 8))
        qr_box.pack_propagate(False)

        ctk.CTkLabel(
            qr_box,
            text="🔴 QRIS",
            font=ctk.CTkFont(family="Segoe UI", size=14, weight="bold"),
            text_color="#DC2626"
        ).pack(pady=(6, 2))

        # QR Grid pattern simulation
        ctk.CTkLabel(
            qr_box,
            text="█▀▀▀▀█ ▄ █▀▀▀▀█\n█ ██ █ █ █ ██ █\n█ ▀▀▀█ ▄ █ ▀▀▀█\n███████████████\n█ ▄▄█▄▄▀ ▀▄▄█ █\n█▀▀▀▀█ █ █▀▀▀▀█\n█ ██ █ ▄ █ █▄ █\n█ ▀▀▀█ █ █ ▄▀ █",
            font=ctk.CTkFont(family="Consolas", size=10, weight="bold"),
            text_color="#000000"
        ).pack(pady=2)

        ctk.CTkLabel(
            panel,
            text=f"Scan QRIS untuk membayar Rp {self.grand_total:,}",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"]
        ).pack()

        ctk.CTkLabel(
            panel,
            text="Mendukung GoPay, OVO, DANA, ShopeePay, BCA, Mandiri, BRI",
            font=ctk.CTkFont(size=11),
            text_color=config.COLORS["text_muted"]
        ).pack(pady=(2, 8))

        return panel

    # -------------------------------------------------------------
    # EDC PANEL
    # -------------------------------------------------------------
    def _build_edc_panel(self, parent) -> ctk.CTkFrame:
        panel = ctk.CTkFrame(parent, fg_color="transparent")

        ctk.CTkLabel(
            panel,
            text="Pilih Bank Mesin EDC:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(16, 6))

        self.bank_menu = ctk.CTkOptionMenu(
            panel,
            values=["Bank BCA (EDC #1)", "Bank Mandiri (EDC #2)", "Bank BRI (EDC #3)", "Bank BNI (EDC #4)"],
            fg_color=config.COLORS["bg_card"],
            text_color=config.COLORS["text_dark"],
            button_color=config.COLORS["primary"],
            button_hover_color=config.COLORS["primary_hover"],
            corner_radius=8,
            height=38
        )
        self.bank_menu.pack(fill="x", padx=20, pady=(0, 12))

        ctk.CTkLabel(
            panel,
            text="Nomor Approval / Trace ID:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"]
        ).pack(anchor="w", padx=20, pady=(0, 6))

        self.trace_entry = ctk.CTkEntry(
            panel,
            placeholder_text="Contoh: TRC-889210",
            font=ctk.CTkFont(size=12),
            height=38,
            corner_radius=8
        )
        self.trace_entry.pack(fill="x", padx=20, pady=(0, 10))
        self.trace_entry.insert(0, "TRC-89214")

        return panel

    # -------------------------------------------------------------
    # LOGIC & EVENTS
    # -------------------------------------------------------------
    def _select_method(self, method: str):
        self.selected_method = method
        
        # Reset buttons styling
        for btn, m_name in [(self.btn_cash, "Tunai"), (self.btn_qris, "QRIS"), (self.btn_edc, "Kartu Debit")]:
            if m_name == method:
                btn.configure(fg_color=config.COLORS["primary"], text_color=config.COLORS["text_light"])
            else:
                btn.configure(fg_color="transparent", text_color=config.COLORS["text_muted"])

        # Switch sub-panel
        self.cash_panel.pack_forget()
        self.qris_panel.pack_forget()
        self.edc_panel.pack_forget()

        if method == "Tunai":
            self.cash_panel.pack(fill="both", expand=True)
            self._on_cash_change()
        elif method == "QRIS":
            self.qris_panel.pack(fill="both", expand=True)
            self.amount_paid = self.grand_total
        else:
            self.edc_panel.pack(fill="both", expand=True)
            self.amount_paid = self.grand_total

    def _set_quick_nominal(self, val: int):
        self.cash_input.delete(0, "end")
        self.cash_input.insert(0, str(val))
        self._on_cash_change()

    def _on_cash_change(self):
        txt = self.cash_input.get().strip().replace(".", "").replace(",", "")
        try:
            val = int(txt) if txt else 0
        except ValueError:
            val = 0
        
        self.amount_paid = val
        change = max(0, val - self.grand_total)
        
        if val >= self.grand_total:
            self.change_label.configure(
                text=f"Rp {change:,}",
                text_color=config.COLORS["success"]
            )
            self.btn_confirm.configure(state="normal")
        else:
            kurang = self.grand_total - val
            self.change_label.configure(
                text=f"(Kurang Rp {kurang:,})",
                text_color=config.COLORS["error"]
            )

    def _confirm_payment(self):
        if self.selected_method == "Tunai" and self.amount_paid < self.grand_total:
            return

        success, trx, msg = cart_service.process_checkout(
            payment_method=self.selected_method,
            amount_paid=self.amount_paid,
            cashier_name=self.cashier_name,
            customer_name=self.customer_name
        )

        if success and trx:
            self.destroy()
            
            # Process receipt (Auto-save PDF / Auto-print physical)
            printer_results = printer_service.process_receipt(trx)
            
            # Show receipt dialog
            ThermalReceiptModal(self.master, trx, printer_results)
            self.on_success(trx)


class ThermalReceiptModal(ctk.CTkToplevel):
    """Realistic Thermal Paper Receipt Preview Dialog with Direct PDF Actions"""
    def __init__(self, master, trx_record: Dict[str, Any], printer_results: Optional[Dict[str, Any]] = None):
        super().__init__(master)
        self.trx = trx_record
        self.printer_results = printer_results or {}
        
        self.title(f"Struk Transaksi - {trx_record['trx_id']}")
        self.geometry("490x700")
        self.minsize(460, 640)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color="#0F172A")
        
        self._center_window()
        self._build_ui()

    def _center_window(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() - 490) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - 700) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _build_ui(self):
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=18, pady=16)

        # PDF Download Status Banner
        pdf_path = self.printer_results.get("pdf_path", "")
        if pdf_path:
            pdf_banner = ctk.CTkFrame(
                content,
                fg_color="#1E293B",
                border_width=1,
                border_color="#22C55E",
                corner_radius=8
            )
            pdf_banner.pack(fill="x", pady=(0, 10))

            b_row = ctk.CTkFrame(pdf_banner, fg_color="transparent")
            b_row.pack(fill="x", padx=12, pady=8)

            ctk.CTkLabel(
                b_row,
                text="📥 Struk PDF Berhasil Disimpan:",
                font=ctk.CTkFont(size=11, weight="bold"),
                text_color="#86EFAC"
            ).pack(side="left")

            filename = os.path.basename(pdf_path)
            ctk.CTkLabel(
                b_row,
                text=filename,
                font=ctk.CTkFont(family="Consolas", size=10),
                text_color="#F8FAFC"
            ).pack(side="right")

        # Receipt Paper Container (Thermal paper styling)
        paper = ctk.CTkFrame(
            content,
            fg_color="#FFFDF9",
            border_width=2,
            border_color="#CBD5E1",
            corner_radius=8
        )
        paper.pack(fill="both", expand=True, pady=(0, 12))

        receipt_text = cart_service.generate_receipt_text(self.trx)

        textbox = ctk.CTkTextbox(
            paper,
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="#0F172A",
            fg_color="transparent",
            wrap="none"
        )
        textbox.pack(fill="both", expand=True, padx=10, pady=10)
        textbox.insert("1.0", receipt_text)
        textbox.configure(state="disabled")

        # Action Buttons (PDF & Printing Controls)
        action_grid = ctk.CTkFrame(content, fg_color="transparent")
        action_grid.pack(fill="x")
        action_grid.grid_columnconfigure((0, 1, 2), weight=1)

        # Button 1: Buka PDF
        btn_open_pdf = ctk.CTkButton(
            action_grid,
            text="📄 Buka PDF",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91C1C",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            command=self._on_open_pdf
        )
        btn_open_pdf.grid(row=0, column=0, padx=(0, 4), sticky="ew")

        # Button 2: Buka Folder Struk
        btn_open_dir = ctk.CTkButton(
            action_grid,
            text="📁 Folder Struk",
            font=ctk.CTkFont(size=11),
            fg_color="#334155",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            command=printer_service.open_receipts_folder
        )
        btn_open_dir.grid(row=0, column=1, padx=4, sticky="ew")

        # Button 3: Selesai
        btn_done = ctk.CTkButton(
            action_grid,
            text="Tutup (Selesai)",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color="#16A34A",
            hover_color="#15803D",
            text_color="#FFFFFF",
            corner_radius=8,
            height=38,
            command=self.destroy
        )
        btn_done.grid(row=0, column=2, padx=(4, 0), sticky="ew")

    def _on_open_pdf(self):
        pdf_path = self.printer_results.get("pdf_path", "")
        if not pdf_path or not os.path.exists(pdf_path):
            # Generate if not exists
            pdf_path = printer_service.generate_pdf_receipt(self.trx)
            self.printer_results["pdf_path"] = pdf_path
        printer_service.open_pdf_file(pdf_path)
