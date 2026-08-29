"""
Product Card UI Component for Modern POS Grid
"""

import customtkinter as ctk
import config
from typing import Dict, Any, Callable

class ProductCard(ctk.CTkFrame):
    def __init__(self, master, product: Dict[str, Any], on_add_callback: Callable[[Dict[str, Any]], None], **kwargs):
        super().__init__(
            master,
            fg_color=config.COLORS["bg_card"],
            corner_radius=12,
            border_width=1,
            border_color=config.COLORS["border_light"],
            **kwargs
        )
        self.product = product
        self.on_add = on_add_callback
        
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Top Bar: Icon + Category Badge
        top_bar = ctk.CTkFrame(self, fg_color="transparent")
        top_bar.pack(fill="x", padx=10, pady=(10, 4))

        icon_lbl = ctk.CTkLabel(
            top_bar,
            text=self.product.get("icon", "📦"),
            font=ctk.CTkFont(size=26)
        )
        icon_lbl.pack(side="left")

        # Category Pill
        cat_badge = ctk.CTkLabel(
            top_bar,
            text=self.product.get("category", "")[:14],
            font=ctk.CTkFont(family=config.FONTS["family"], size=10),
            text_color=config.COLORS["text_muted"],
            fg_color=config.COLORS["primary_subtle"],
            corner_radius=6,
            padx=6,
            pady=2
        )
        cat_badge.pack(side="right")

        # Product Title
        title_lbl = ctk.CTkLabel(
            self,
            text=self.product["name"],
            font=ctk.CTkFont(family=config.FONTS["family"], size=12, weight="bold"),
            text_color=config.COLORS["text_dark"],
            wraplength=140,
            justify="left",
            anchor="w"
        )
        title_lbl.pack(fill="x", padx=10, pady=(2, 2))

        # Stock & Barcode Info
        stock_val = self.product.get("stock", 0)
        stock_color = config.COLORS["success"] if stock_val > 10 else config.COLORS["warning"]
        
        meta_lbl = ctk.CTkLabel(
            self,
            text=f"Stok: {stock_val} {self.product.get('unit', 'Pcs')}",
            font=ctk.CTkFont(family=config.FONTS["family"], size=10),
            text_color=stock_color,
            anchor="w"
        )
        meta_lbl.pack(fill="x", padx=10, pady=(0, 6))

        # Bottom Bar: Price + Add Button
        bottom_bar = ctk.CTkFrame(self, fg_color="transparent")
        bottom_bar.pack(fill="x", padx=10, pady=(0, 10))

        price_lbl = ctk.CTkLabel(
            bottom_bar,
            text=f"Rp {self.product['price']:,}",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=13, weight="bold"),
            text_color=config.COLORS["primary"]
        )
        price_lbl.pack(side="left")

        add_btn = ctk.CTkButton(
            bottom_bar,
            text="+",
            font=ctk.CTkFont(size=14, weight="bold"),
            width=28,
            height=28,
            corner_radius=6,
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            command=lambda: self.on_add(self.product)
        )
        add_btn.pack(side="right")

        # Click handler for entire card
        for widget in [self, title_lbl, icon_lbl, meta_lbl]:
            widget.bind("<Button-1>", lambda e: self.on_add(self.product))
