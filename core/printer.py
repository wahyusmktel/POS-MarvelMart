"""
Printer Service & Thermal Receipt PDF Generator
Handles printer configurations, paper sizes (58mm/80mm), auto-print settings, and PDF receipt generation.
"""

import os
import sys
import json
import subprocess
from typing import Dict, Any, List, Optional
from datetime import datetime
from reportlab.lib.units import mm
from reportlab.lib.pagesizes import portrait
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import code128

import config

CONFIG_FILE = os.path.join(os.path.dirname(os.path.dirname(__file__)), "printer_settings.json")
DEFAULT_RECEIPT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "receipts")

class PrinterService:
    def __init__(self):
        self.settings: Dict[str, Any] = {
            "printer_name": "Default Windows Printer (Simulasi)",
            "paper_size": "58mm", # "58mm" or "80mm"
            "auto_save_pdf": True,
            "auto_print_physical": False,
            "show_preview_modal": True,
            "pdf_save_folder": DEFAULT_RECEIPT_DIR,
            "store_name": config.STORE_NAME,
            "store_address": "JL. MERDEKA NO. 45, JAKARTA",
            "store_phone": "021-555-8899",
            "footer_message": "TERIMA KASIH TELAH BERBELANJA DI MARVELMART"
        }
        self._load_settings()
        self._ensure_receipt_folder()

    def _ensure_receipt_folder(self):
        folder = self.settings.get("pdf_save_folder", DEFAULT_RECEIPT_DIR)
        if not os.path.exists(folder):
            try:
                os.makedirs(folder, exist_ok=True)
            except Exception as e:
                print(f"[PrinterService] Error creating receipt folder: {e}")

    def _load_settings(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    saved = json.load(f)
                    self.settings.update(saved)
            except Exception as e:
                print(f"[PrinterService] Could not read settings file: {e}")

    def save_settings(self, new_settings: Dict[str, Any]):
        self.settings.update(new_settings)
        self._ensure_receipt_folder()
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(self.settings, f, indent=4)
        except Exception as e:
            print(f"[PrinterService] Could not save settings file: {e}")

    def get_settings(self) -> Dict[str, Any]:
        return self.settings

    def get_installed_printers(self) -> List[str]:
        """Fetch list of printers installed in Windows OS"""
        printers = ["Default Windows Printer (Simulasi)", "Microsoft Print to PDF"]
        try:
            # Query Windows printers via PowerShell
            cmd = "Get-Printer | Select-Object -ExpandProperty Name"
            res = subprocess.run(["powershell", "-Command", cmd], capture_output=True, text=True, timeout=3)
            if res.returncode == 0:
                lines = [line.strip() for line in res.stdout.splitlines() if line.strip()]
                for p in lines:
                    if p not in printers:
                        printers.append(p)
        except Exception:
            pass
        return printers

    def generate_pdf_receipt(self, trx_record: Dict[str, Any]) -> str:
        """
        Generates a sleek, high-resolution thermal style PDF receipt.
        Returns the absolute filepath of the generated PDF.
        """
        self._ensure_receipt_folder()
        save_folder = self.settings.get("pdf_save_folder", DEFAULT_RECEIPT_DIR)
        
        trx_id_clean = trx_record["trx_id"].replace("/", "-").replace(":", "-")
        pdf_filename = f"STRUK_{trx_id_clean}.pdf"
        pdf_path = os.path.join(save_folder, pdf_filename)

        paper_width_str = self.settings.get("paper_size", "58mm")
        width_mm = 58 if paper_width_str == "58mm" else 80
        page_width = width_mm * mm

        # Calculate dynamic page height based on number of items
        item_count = len(trx_record.get("items", []))
        base_height_mm = 135
        item_height_mm = 9.5 * item_count
        page_height = (base_height_mm + item_height_mm) * mm

        c = canvas.Canvas(pdf_path, pagesize=(page_width, page_height))
        
        # Coordinates setup
        margin_x = 3 * mm
        content_width = page_width - (2 * margin_x)
        y = page_height - (8 * mm)

        # 1. Header & Store Info
        c.setFont("Helvetica-Bold", 11 if width_mm == 80 else 9.5)
        c.drawCentredString(page_width / 2.0, y, self.settings.get("store_name", config.STORE_NAME))
        y -= 4 * mm

        c.setFont("Helvetica", 7)
        c.drawCentredString(page_width / 2.0, y, self.settings.get("store_address", "JL. MERDEKA NO. 45, JAKARTA"))
        y -= 3.2 * mm
        c.drawCentredString(page_width / 2.0, y, f"TELP: {self.settings.get('store_phone', '021-555-8899')}")
        y -= 4 * mm

        # Separator Line (Dashed)
        c.setDash(2, 2)
        c.setLineWidth(0.6)
        c.line(margin_x, y, page_width - margin_x, y)
        y -= 4 * mm

        # 2. Transaction Metadata
        c.setFont("Helvetica", 6.8)
        c.setDash() # solid
        c.drawString(margin_x, y, f"No. Nota : {trx_record['trx_id']}")
        y -= 3.2 * mm
        c.drawString(margin_x, y, f"Tanggal  : {trx_record.get('datetime', datetime.now().strftime('%d/%m/%Y %H:%M'))}")
        y -= 3.2 * mm
        c.drawString(margin_x, y, f"Kasir    : {trx_record.get('cashier', 'Kasir')}")
        y -= 3.2 * mm
        c.drawString(margin_x, y, f"Customer : {trx_record.get('customer', 'Pelanggan')}")
        y -= 4 * mm

        # Separator Line
        c.setDash(2, 2)
        c.line(margin_x, y, page_width - margin_x, y)
        c.setDash()
        y -= 4.5 * mm

        # 3. Item List
        for item in trx_record.get("items", []):
            c.setFont("Helvetica-Bold", 7.2)
            c.drawString(margin_x, y, item["name"][:26])
            y -= 3.2 * mm

            c.setFont("Helvetica", 6.8)
            qty_text = f"{item['qty']} {item.get('unit', 'Pcs')} x Rp {item['price']:,}"
            sub_text = f"Rp {item['subtotal']:,}"
            c.drawString(margin_x + 2 * mm, y, qty_text)
            c.drawRightString(page_width - margin_x, y, sub_text)
            y -= 4.5 * mm

        # Separator Line
        c.setDash(2, 2)
        c.line(margin_x, y, page_width - margin_x, y)
        c.setDash()
        y -= 4 * mm

        # 4. Summary & Calculations
        def draw_summary_line(label: str, val_str: str, is_bold: bool = False):
            nonlocal y
            c.setFont("Helvetica-Bold" if is_bold else "Helvetica", 7.2 if is_bold else 6.8)
            c.drawString(margin_x, y, label)
            c.drawRightString(page_width - margin_x, y, val_str)
            y -= 3.6 * mm

        draw_summary_line("Subtotal", f"Rp {trx_record.get('subtotal', 0):,}")
        if trx_record.get("discount", 0) > 0:
            draw_summary_line("Diskon Promo", f"-Rp {trx_record['discount']:,}")
        if trx_record.get("tax", 0) > 0:
            draw_summary_line("PPN (11%)", f"Rp {trx_record['tax']:,}")

        y -= 1 * mm
        c.setLineWidth(1.0)
        c.line(margin_x, y, page_width - margin_x, y)
        y -= 4.5 * mm

        draw_summary_line("TOTAL AKHIR", f"Rp {trx_record.get('grand_total', 0):,}", is_bold=True)
        draw_summary_line(f"Bayar ({trx_record.get('payment_method', 'Tunai')})", f"Rp {trx_record.get('amount_paid', 0):,}")
        if trx_record.get("payment_method") == "Tunai":
            draw_summary_line("Kembalian", f"Rp {trx_record.get('change', 0):,}", is_bold=True)

        y -= 3 * mm

        # 5. Barcode Simulation
        try:
            bc = code128.Code128(trx_record['trx_id'], barWidth=0.8, barHeight=12 * mm)
            bc_x = (page_width - bc.width) / 2.0
            bc.drawOn(c, max(margin_x, bc_x), y - (12 * mm))
            y -= 15 * mm
        except Exception:
            y -= 4 * mm

        # 6. Footer Notes
        c.setFont("Helvetica-Bold", 6.5)
        c.drawCentredString(page_width / 2.0, y, self.settings.get("footer_message", "TERIMA KASIH"))
        y -= 3.2 * mm
        c.setFont("Helvetica", 6.0)
        c.drawCentredString(page_width / 2.0, y, "Barang yang dibeli tidak dapat ditukar/dikembalikan")
        y -= 3.0 * mm
        c.drawCentredString(page_width / 2.0, y, f"{config.APP_NAME} • {config.APP_VERSION}")

        c.showPage()
        c.save()

        return pdf_path

    def process_receipt(self, trx_record: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main pipeline when transaction finishes:
        1. Generates PDF receipt if auto_save_pdf is enabled
        2. Dispatches to physical printer if auto_print_physical is enabled
        """
        results = {
            "pdf_generated": False,
            "pdf_path": "",
            "physical_printed": False,
            "message": ""
        }

        # Auto generate PDF
        if self.settings.get("auto_save_pdf", True):
            try:
                pdf_path = self.generate_pdf_receipt(trx_record)
                results["pdf_generated"] = True
                results["pdf_path"] = pdf_path
            except Exception as e:
                print(f"[PrinterService] Error generating PDF: {e}")

        # Auto print physical
        if self.settings.get("auto_print_physical", False) and results.get("pdf_path"):
            try:
                self.print_pdf_file(results["pdf_path"])
                results["physical_printed"] = True
            except Exception as e:
                print(f"[PrinterService] Error printing to physical printer: {e}")

        return results

    def print_pdf_file(self, pdf_path: str):
        """Send PDF directly to Windows default printer"""
        if os.name == 'nt' and os.path.exists(pdf_path):
            try:
                os.startfile(pdf_path, "print")
            except Exception as e:
                print(f"[PrinterService] Win32 print error: {e}")

    def open_pdf_file(self, pdf_path: str):
        """Open the generated PDF in default system viewer"""
        if os.path.exists(pdf_path):
            if os.name == 'nt':
                os.startfile(pdf_path)
            else:
                subprocess.Popen(["xdg-open", pdf_path])

    def open_receipts_folder(self):
        """Open the receipts folder in Windows File Explorer"""
        folder = self.settings.get("pdf_save_folder", DEFAULT_RECEIPT_DIR)
        self._ensure_receipt_folder()
        if os.name == 'nt':
            os.startfile(folder)
        else:
            subprocess.Popen(["xdg-open", folder])

printer_service = PrinterService()
