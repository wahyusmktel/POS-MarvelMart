"""
Cart & Transaction Processing Engine
Handles shopping cart state, real-time calculations, discount, tax (PPN 11%), and thermal receipt generator.
"""

from typing import List, Dict, Any, Optional, Tuple
from datetime import datetime
import random
import config
from core.products import product_service

class CartService:
    def __init__(self):
        self.items: Dict[str, Dict[str, Any]] = {} # keyed by product_id
        self.discount_percent = 0.0
        self.discount_nominal = 0
        self.tax_rate = 0.11 # 11% PPN Indonesia
        self.tax_enabled = True
        self.customer_type = "Pelanggan Umum" # or "Member VIP"
        self.transaction_counter = 101
        self.history: List[Dict[str, Any]] = []

    def get_transaction_id(self) -> str:
        date_str = datetime.now().strftime("%Y%m%d")
        return f"TRX-{date_str}-{self.transaction_counter:04d}"

    def add_item(self, product: Dict[str, Any], qty: int = 1) -> Tuple[bool, str]:
        p_id = product["id"]
        current_qty = self.items[p_id]["qty"] if p_id in self.items else 0
        target_qty = current_qty + qty

        if target_qty > product["stock"]:
            return False, f"Stok tidak mencukupi! Tersisa {product['stock']} {product['unit']}."

        if p_id in self.items:
            self.items[p_id]["qty"] = target_qty
            self.items[p_id]["subtotal"] = target_qty * product["price"]
        else:
            self.items[p_id] = {
                "id": p_id,
                "name": product["name"],
                "price": product["price"],
                "qty": qty,
                "subtotal": qty * product["price"],
                "icon": product.get("icon", "📦"),
                "unit": product.get("unit", "Pcs"),
                "barcode": product.get("barcode", "")
            }

        return True, f"'{product['name']}' ditambahkan ke keranjang"

    def update_qty(self, product_id: str, new_qty: int) -> Tuple[bool, str]:
        if product_id not in self.items:
            return False, "Item tidak ditemukan dalam keranjang"

        if new_qty <= 0:
            return self.remove_item(product_id)

        # Check stock from product service
        prod = product_service.find_by_barcode(product_id)
        if prod and new_qty > prod["stock"]:
            return False, f"Stok hanya tersedia {prod['stock']} {prod['unit']}"

        self.items[product_id]["qty"] = new_qty
        self.items[product_id]["subtotal"] = new_qty * self.items[product_id]["price"]
        return True, "Jumlah berhasil diubah"

    def remove_item(self, product_id: str) -> Tuple[bool, str]:
        if product_id in self.items:
            del self.items[product_id]
            return True, "Item dihapus dari keranjang"
        return False, "Item tidak ada di keranjang"

    def clear_cart(self):
        self.items.clear()
        self.discount_percent = 0.0
        self.discount_nominal = 0

    def get_items_list(self) -> List[Dict[str, Any]]:
        return list(self.items.values())

    def get_total_item_count(self) -> int:
        return sum(item["qty"] for item in self.items.values())

    def get_subtotal(self) -> int:
        return sum(item["subtotal"] for item in self.items.values())

    def set_discount_percent(self, percent: float):
        self.discount_percent = max(0.0, min(100.0, percent))
        self.discount_nominal = 0

    def set_discount_nominal(self, nominal: int):
        self.discount_nominal = max(0, nominal)
        self.discount_percent = 0.0

    def get_discount_amount(self) -> int:
        subtotal = self.get_subtotal()
        if self.discount_percent > 0:
            return int(subtotal * (self.discount_percent / 100.0))
        return min(subtotal, self.discount_nominal)

    def get_tax_amount(self) -> int:
        if not self.tax_enabled:
            return 0
        taxable_amount = self.get_subtotal() - self.get_discount_amount()
        return int(max(0, taxable_amount) * self.tax_rate)

    def get_grand_total(self) -> int:
        subtotal = self.get_subtotal()
        discount = self.get_discount_amount()
        tax = self.get_tax_amount()
        return max(0, subtotal - discount + tax)

    def process_checkout(
        self,
        payment_method: str,
        amount_paid: int,
        cashier_name: str,
        customer_name: str = "Pelanggan Umum"
    ) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """Finalize transaction and decrease product stock"""
        grand_total = self.get_grand_total()
        if len(self.items) == 0:
            return False, None, "Keranjang belanja masih kosong"

        if amount_paid < grand_total and payment_method == "Tunai":
            return False, None, f"Uang pembayaran kurang Rp {grand_total - amount_paid:,}"

        change = amount_paid - grand_total if payment_method == "Tunai" else 0
        trx_id = self.get_transaction_id()
        now = datetime.now()

        # Decrease inventory stock
        for item in self.items.values():
            product_service.decrease_stock(item["id"], item["qty"])

        trx_record = {
            "trx_id": trx_id,
            "datetime": now.strftime("%d/%m/%Y %H:%M:%S"),
            "cashier": cashier_name,
            "customer": customer_name,
            "items": [dict(i) for i in self.items.values()],
            "subtotal": self.get_subtotal(),
            "discount": self.get_discount_amount(),
            "tax": self.get_tax_amount(),
            "grand_total": grand_total,
            "payment_method": payment_method,
            "amount_paid": amount_paid,
            "change": change
        }

        self.history.append(trx_record)
        self.transaction_counter += 1
        self.clear_cart()

        return True, trx_record, "Transaksi berhasil diselesaikan!"

    def generate_receipt_text(self, trx: Dict[str, Any]) -> str:
        """Generate format-ready thermal 58mm/80mm receipt text"""
        width = 40
        sep_double = "=" * width
        sep_single = "-" * width

        lines = [
            f"{config.STORE_NAME:^{width}}",
            f"JL. MERDEKA NO. 45, JAKARTA".center(width),
            f"TELP: 021-555-8899".center(width),
            sep_double,
            f"No. Nota : {trx['trx_id']}",
            f"Tanggal  : {trx['datetime']}",
            f"Kasir    : {trx['cashier']}",
            f"Pelanggan: {trx['customer']}",
            sep_single,
        ]

        # Item lines
        for it in trx["items"]:
            # Line 1: Item Name
            lines.append(f"{it['name'][:width]}")
            # Line 2: Qty x Price ... Subtotal
            qty_str = f"  {it['qty']} {it['unit']} x Rp {it['price']:,}"
            sub_str = f"Rp {it['subtotal']:,}"
            spaces = width - len(qty_str) - len(sub_str)
            lines.append(f"{qty_str}{' ' * max(1, spaces)}{sub_str}")

        lines.append(sep_single)

        # Totals
        def add_summary_line(label, value_str):
            sp = width - len(label) - len(value_str)
            lines.append(f"{label}{' ' * max(1, sp)}{value_str}")

        add_summary_line("Subtotal", f"Rp {trx['subtotal']:,}")
        if trx['discount'] > 0:
            add_summary_line("Diskon Promo", f"-Rp {trx['discount']:,}")
        if trx['tax'] > 0:
            add_summary_line("PPN (11%)", f"Rp {trx['tax']:,}")

        lines.append(sep_double)
        add_summary_line("TOTAL TAGIHAN", f"Rp {trx['grand_total']:,}")
        add_summary_line(f"Bayar ({trx['payment_method']})", f"Rp {trx['amount_paid']:,}")
        if trx['payment_method'] == "Tunai":
            add_summary_line("KEMBALIAN", f"Rp {trx['change']:,}")

        lines.append(sep_double)
        lines.append("TERIMA KASIH TELAH BERBELANJA".center(width))
        lines.append("BARANG YANG SUDAH DIBELI TIDAK".center(width))
        lines.append("DAPAT DITUKAR / DIKEMBALIKAN".center(width))
        lines.append(sep_single)
        lines.append(f"{config.APP_NAME} • {config.APP_VERSION}".center(width))

        return "\n".join(lines)

cart_service = CartService()
