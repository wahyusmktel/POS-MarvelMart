"""
Printer & Receipt Settings Modal UI Component
Allows cashier/supervisor to configure printer hardware, paper width (58mm/80mm), auto-PDF, and destination folder.
"""

import customtkinter as ctk
import tkinter.filedialog as fd
import config
from core.printer import printer_service
from typing import Callable, Optional

class PrinterSettingsModal(ctk.CTkToplevel):
    def __init__(self, master, on_save_callback: Optional[Callable] = None):
        super().__init__(master)
        self.on_save = on_save_callback
        
        self.title("Pengaturan Printer & Struk Kasir")
        self.geometry("620x680")
        self.minsize(580, 600)
        self.transient(master)
        self.grab_set()
        self.configure(fg_color=config.COLORS["bg_main"])
        
        self.settings = printer_service.get_settings()

        self._center_window()
        self._build_ui()

    def _center_window(self):
        self.update_idletasks()
        x = self.master.winfo_x() + (self.master.winfo_width() - 620) // 2
        y = self.master.winfo_y() + (self.master.winfo_height() - 680) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")

    def _build_ui(self):
        scroll = ctk.CTkScrollableFrame(self, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=20, pady=16)

        # Header Title
        header_card = ctk.CTkFrame(
            scroll,
            fg_color=config.COLORS["bg_card"],
            border_width=1,
            border_color=config.COLORS["border_light"],
            corner_radius=12
        )
        header_card.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            header_card,
            text="⚙️ Pengaturan Printer & Struk Kasir",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=18, weight="bold"),
            text_color=config.COLORS["text_dark"]
        ).pack(anchor="w", padx=16, pady=(12, 2))

        ctk.CTkLabel(
            header_card,
            text="Konfigurasi mesin thermal printer, format kertas, dan auto-download struk PDF.",
            font=ctk.CTkFont(size=12),
            text_color=config.COLORS["text_muted"]
        ).pack(anchor="w", padx=16, pady=(0, 12))

        # -------------------------------------------------------------
        # SECTION 1: PERANGKAT PRINTER & FORMAT KERTAS
        # -------------------------------------------------------------
        sec1 = self._create_section(scroll, "1. Perangkat Printer & Format Kertas")
        
        # Printer Device Dropdown
        ctk.CTkLabel(sec1, text="Pilih Mesin Printer Kasir:", font=ctk.CTkFont(size=12, weight="bold"), text_color=config.COLORS["text_dark"]).pack(anchor="w", padx=16, pady=(10, 4))
        
        printers = printer_service.get_installed_printers()
        current_printer = self.settings.get("printer_name", printers[0])
        if current_printer not in printers:
            printers.insert(0, current_printer)

        self.printer_dropdown = ctk.CTkOptionMenu(
            sec1,
            values=printers,
            fg_color=config.COLORS["bg_card"],
            text_color=config.COLORS["text_dark"],
            button_color=config.COLORS["primary"],
            button_hover_color=config.COLORS["primary_hover"],
            corner_radius=8,
            height=36
        )
        self.printer_dropdown.set(current_printer)
        self.printer_dropdown.pack(fill="x", padx=16, pady=(0, 10))

        # Paper Size Radio/Segmented
        ctk.CTkLabel(sec1, text="Ukuran Kertas Thermal Struk:", font=ctk.CTkFont(size=12, weight="bold"), text_color=config.COLORS["text_dark"]).pack(anchor="w", padx=16, pady=(0, 4))
        
        self.paper_size_var = ctk.StringVar(value=self.settings.get("paper_size", "58mm"))
        paper_seg = ctk.CTkSegmentedButton(
            sec1,
            values=["58mm (Kertas Kecil)", "80mm (Kertas Standar)"],
            selected_color=config.COLORS["primary"],
            selected_hover_color=config.COLORS["primary_hover"],
            unselected_color=config.COLORS["bg_card"],
            unselected_hover_color=config.COLORS["primary_subtle"],
            corner_radius=8,
            height=34
        )
        if self.paper_size_var.get() == "80mm":
            paper_seg.set("80mm (Kertas Standar)")
        else:
            paper_seg.set("58mm (Kertas Kecil)")
        paper_seg.pack(fill="x", padx=16, pady=(0, 14))
        self.paper_seg = paper_seg

        # -------------------------------------------------------------
        # SECTION 2: OTOMATISASI CETAK & STRUK DIGITAL PDF
        # -------------------------------------------------------------
        sec2 = self._create_section(scroll, "2. Otomatisasi Struk Digital (PDF) & Fisik")

        self.cb_auto_pdf = ctk.CTkCheckBox(
            sec2,
            text="Otomatis Simpan / Download Struk Digital PDF setelah transaksi",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=config.COLORS["text_dark"],
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            corner_radius=6
        )
        if self.settings.get("auto_save_pdf", True):
            self.cb_auto_pdf.select()
        self.cb_auto_pdf.pack(anchor="w", padx=16, pady=(12, 6))

        self.cb_auto_print = ctk.CTkCheckBox(
            sec2,
            text="Otomatis Kirim ke Mesin Thermal Printer Fisik (Direct Print)",
            font=ctk.CTkFont(size=12),
            text_color=config.COLORS["text_dark"],
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            corner_radius=6
        )
        if self.settings.get("auto_print_physical", False):
            self.cb_auto_print.select()
        self.cb_auto_print.pack(anchor="w", padx=16, pady=(0, 6))

        self.cb_preview = ctk.CTkCheckBox(
            sec2,
            text="Tampilkan Pop-up Preview Struk Kasir di Layar",
            font=ctk.CTkFont(size=12),
            text_color=config.COLORS["text_dark"],
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            corner_radius=6
        )
        if self.settings.get("show_preview_modal", True):
            self.cb_preview.select()
        self.cb_preview.pack(anchor="w", padx=16, pady=(0, 14))

        # -------------------------------------------------------------
        # SECTION 3: FOLDER PENYIMPANAN PDF STRUK
        # -------------------------------------------------------------
        sec3 = self._create_section(scroll, "3. Lokasi Folder Struk PDF Digital")

        folder_box = ctk.CTkFrame(sec3, fg_color="transparent")
        folder_box.pack(fill="x", padx=16, pady=(10, 8))

        self.folder_entry = ctk.CTkEntry(
            folder_box,
            font=ctk.CTkFont(size=11),
            height=36,
            corner_radius=8
        )
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.folder_entry.insert(0, self.settings.get("pdf_save_folder", ""))

        btn_browse = ctk.CTkButton(
            folder_box,
            text="📁 Pilih Folder",
            font=ctk.CTkFont(size=11, weight="bold"),
            fg_color=config.COLORS["bg_card"],
            hover_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["primary"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=8,
            height=36,
            width=110,
            command=self._browse_folder
        )
        btn_browse.pack(side="right")

        btn_open_folder = ctk.CTkButton(
            sec3,
            text="📂 Buka Folder Struk di Windows Explorer",
            font=ctk.CTkFont(size=11),
            fg_color="transparent",
            hover_color=config.COLORS["primary_subtle"],
            text_color=config.COLORS["text_muted"],
            anchor="w",
            height=26,
            command=printer_service.open_receipts_folder
        )
        btn_open_folder.pack(anchor="w", padx=16, pady=(0, 12))

        # -------------------------------------------------------------
        # SECTION 4: HEADER & FOOTER STRUK
        # -------------------------------------------------------------
        sec4 = self._create_section(scroll, "4. Informasi Toko pada Struk")

        ctk.CTkLabel(sec4, text="Nama Toko:", font=ctk.CTkFont(size=11), text_color=config.COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(10, 2))
        self.store_name_entry = ctk.CTkEntry(sec4, font=ctk.CTkFont(size=12), height=34, corner_radius=6)
        self.store_name_entry.pack(fill="x", padx=16, pady=(0, 6))
        self.store_name_entry.insert(0, self.settings.get("store_name", config.STORE_NAME))

        ctk.CTkLabel(sec4, text="Alamat Toko & Telepon:", font=ctk.CTkFont(size=11), text_color=config.COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(0, 2))
        self.store_addr_entry = ctk.CTkEntry(sec4, font=ctk.CTkFont(size=12), height=34, corner_radius=6)
        self.store_addr_entry.pack(fill="x", padx=16, pady=(0, 6))
        self.store_addr_entry.insert(0, self.settings.get("store_address", "JL. MERDEKA NO. 45, JAKARTA"))

        ctk.CTkLabel(sec4, text="Pesan Footer Struk:", font=ctk.CTkFont(size=11), text_color=config.COLORS["text_muted"]).pack(anchor="w", padx=16, pady=(0, 2))
        self.footer_entry = ctk.CTkEntry(sec4, font=ctk.CTkFont(size=12), height=34, corner_radius=6)
        self.footer_entry.pack(fill="x", padx=16, pady=(0, 14))
        self.footer_entry.insert(0, self.settings.get("footer_message", "TERIMA KASIH TELAH BERBELANJA"))

        # -------------------------------------------------------------
        # FOOTER ACTION BUTTONS
        # -------------------------------------------------------------
        footer = ctk.CTkFrame(self, fg_color="transparent")
        footer.pack(fill="x", padx=20, pady=(0, 16))
        footer.grid_columnconfigure((0, 1), weight=1)

        btn_test_print = ctk.CTkButton(
            footer,
            text="🖨️ Cetak Struk Test (PDF)",
            font=ctk.CTkFont(size=12),
            fg_color="#334155",
            hover_color="#1E293B",
            text_color="#FFFFFF",
            corner_radius=8,
            height=42,
            command=self._test_print
        )
        btn_test_print.grid(row=0, column=0, padx=(0, 6), sticky="ew")

        btn_save = ctk.CTkButton(
            footer,
            text="💾 Simpan Pengaturan",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=8,
            height=42,
            command=self._save_settings
        )
        btn_save.grid(row=0, column=1, padx=(6, 0), sticky="ew")

    def _create_section(self, parent, title: str) -> ctk.CTkFrame:
        card = ctk.CTkFrame(
            parent,
            fg_color=config.COLORS["bg_card"],
            border_width=1,
            border_color=config.COLORS["border_light"],
            corner_radius=12
        )
        card.pack(fill="x", pady=(0, 12))

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            text_color=config.COLORS["primary"]
        ).pack(anchor="w", padx=16, pady=(12, 0))

        return card

    def _browse_folder(self):
        selected = fd.askdirectory(initialdir=self.folder_entry.get(), title="Pilih Folder Struk PDF")
        if selected:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, selected)

    def _test_print(self):
        # Save temp settings & generate a test PDF receipt
        self._apply_to_service()
        
        sample_trx = {
            "trx_id": "TEST-PRINT-001",
            "datetime": "29/08/2026 19:40:00",
            "cashier": "Admin / Test Mode",
            "customer": "Pelanggan Test",
            "items": [
                {"name": "Indomie Goreng Spesial", "price": 3500, "qty": 2, "subtotal": 7000, "unit": "Bks"},
                {"name": "Teh Botol Sosro 450ml", "price": 6000, "qty": 1, "subtotal": 6000, "unit": "Btl"}
            ],
            "subtotal": 13000,
            "discount": 0,
            "tax": 1430,
            "grand_total": 14430,
            "payment_method": "Tunai",
            "amount_paid": 20000,
            "change": 5570
        }

        res = printer_service.process_receipt(sample_trx)
        if res.get("pdf_path"):
            printer_service.open_pdf_file(res["pdf_path"])

    def _apply_to_service(self):
        paper = "80mm" if "80mm" in self.paper_seg.get() else "58mm"
        new_data = {
            "printer_name": self.printer_dropdown.get(),
            "paper_size": paper,
            "auto_save_pdf": bool(self.cb_auto_pdf.get()),
            "auto_print_physical": bool(self.cb_auto_print.get()),
            "show_preview_modal": bool(self.cb_preview.get()),
            "pdf_save_folder": self.folder_entry.get().strip(),
            "store_name": self.store_name_entry.get().strip(),
            "store_address": self.store_addr_entry.get().strip(),
            "footer_message": self.footer_entry.get().strip()
        }
        printer_service.save_settings(new_data)

    def _save_settings(self):
        self._apply_to_service()
        if self.on_save:
            self.on_save()
        self.destroy()
