"""
Product Catalog & Inventory Management
Provides products, categories, stock tracking, and search utilities.
"""

from typing import List, Dict, Any, Optional

class ProductService:
    def __init__(self):
        # Initial Inventory Dataset
        self.categories = [
            "Semua Kategori",
            "Makanan & Snack",
            "Minuman Segar",
            "Sembako & Dapur",
            "Perawatan Diri",
            "Kebutuhan Rumah"
        ]

        self.products: List[Dict[str, Any]] = [
            {
                "id": "PRD-001",
                "barcode": "899277512301",
                "name": "Indomie Goreng Spesial 85g",
                "category": "Makanan & Snack",
                "price": 3500,
                "stock": 140,
                "icon": "🍜",
                "unit": "Bungkus"
            },
            {
                "id": "PRD-002",
                "barcode": "899277512302",
                "name": "Sedaap Mie Goreng 90g",
                "category": "Makanan & Snack",
                "price": 3500,
                "stock": 95,
                "icon": "🍜",
                "unit": "Bungkus"
            },
            {
                "id": "PRD-003",
                "barcode": "899100210101",
                "name": "Chitato Sapi Panggang 68g",
                "category": "Makanan & Snack",
                "price": 12500,
                "stock": 42,
                "icon": "🥔",
                "unit": "Bungkus"
            },
            {
                "id": "PRD-004",
                "barcode": "899100210102",
                "name": "Oreo Vanilla Cream 133g",
                "category": "Makanan & Snack",
                "price": 9800,
                "stock": 60,
                "icon": "🍪",
                "unit": "Roll"
            },
            {
                "id": "PRD-005",
                "barcode": "899300520201",
                "name": "Teh Botol Sosro 450ml",
                "category": "Minuman Segar",
                "price": 6000,
                "stock": 80,
                "icon": "🧃",
                "unit": "Botol"
            },
            {
                "id": "PRD-006",
                "barcode": "899300520202",
                "name": "Pocari Sweat 500ml",
                "category": "Minuman Segar",
                "price": 8500,
                "stock": 55,
                "icon": "💧",
                "unit": "Botol"
            },
            {
                "id": "PRD-007",
                "barcode": "899300520203",
                "name": "Ultra Milk Cokelat 250ml",
                "category": "Minuman Segar",
                "price": 7000,
                "stock": 64,
                "icon": "🥛",
                "unit": "Kotak"
            },
            {
                "id": "PRD-008",
                "barcode": "899300520204",
                "name": "Kopi Kenangan Mantancino 220ml",
                "category": "Minuman Segar",
                "price": 9500,
                "stock": 38,
                "icon": "☕",
                "unit": "Botol"
            },
            {
                "id": "PRD-009",
                "barcode": "899400630301",
                "name": "Minyak Goreng Sania 2L",
                "category": "Sembako & Dapur",
                "price": 36500,
                "stock": 30,
                "icon": "🍳",
                "unit": "Pouch"
            },
            {
                "id": "PRD-010",
                "barcode": "899400630302",
                "name": "Beras Premium Ramos 5kg",
                "category": "Sembako & Dapur",
                "price": 72000,
                "stock": 25,
                "icon": "🌾",
                "unit": "Sak"
            },
            {
                "id": "PRD-011",
                "barcode": "899400630303",
                "name": "Gulaku Premium Putih 1kg",
                "category": "Sembako & Dapur",
                "price": 17500,
                "stock": 48,
                "icon": "🍬",
                "unit": "Bungkus"
            },
            {
                "id": "PRD-012",
                "barcode": "899400630304",
                "name": "Telur Ayam Negeri 1kg (Isi 16)",
                "category": "Sembako & Dapur",
                "price": 28000,
                "stock": 20,
                "icon": "🥚",
                "unit": "Kg"
            },
            {
                "id": "PRD-013",
                "barcode": "899500740401",
                "name": "Lifebuoy Sabun Cair Total 10 450ml",
                "category": "Perawatan Diri",
                "price": 24000,
                "stock": 35,
                "icon": "🧴",
                "unit": "Pouch"
            },
            {
                "id": "PRD-014",
                "barcode": "899500740402",
                "name": "Pepsodent Pencegah Gigi Berlubang 190g",
                "category": "Perawatan Diri",
                "price": 14500,
                "stock": 50,
                "icon": "🪥",
                "unit": "Tube"
            },
            {
                "id": "PRD-015",
                "barcode": "899500740403",
                "name": "Head & Shoulders Cool Menthol 300ml",
                "category": "Perawatan Diri",
                "price": 43000,
                "stock": 22,
                "icon": "🫧",
                "unit": "Botol"
            },
            {
                "id": "PRD-016",
                "barcode": "899600850501",
                "name": "Sunlight Pencuci Piring Jeruk Nipis 700ml",
                "category": "Kebutuhan Rumah",
                "price": 15500,
                "stock": 40,
                "icon": "🍋",
                "unit": "Pouch"
            },
            {
                "id": "PRD-017",
                "barcode": "899600850502",
                "name": "Rinso Molto Deterjen Cair 750ml",
                "category": "Kebutuhan Rumah",
                "price": 22500,
                "stock": 32,
                "icon": "🧺",
                "unit": "Pouch"
            },
            {
                "id": "PRD-018",
                "barcode": "899600850503",
                "name": "Baygon Aerosol Lavender 600ml",
                "category": "Kebutuhan Rumah",
                "price": 38000,
                "stock": 28,
                "icon": "🦟",
                "unit": "Kaleng"
            }
        ]

    def get_categories(self) -> List[str]:
        return self.categories

    def get_all_products(self) -> List[Dict[str, Any]]:
        return self.products

    def filter_products(self, query: str = "", category: str = "Semua Kategori") -> List[Dict[str, Any]]:
        """Filter products by search term (name/barcode/SKU) and category"""
        results = self.products
        
        # Category Filter
        if category and category != "Semua Kategori":
            results = [p for p in results if p["category"] == category]

        # Search Query Filter
        if query:
            q = query.strip().lower()
            results = [
                p for p in results
                if q in p["name"].lower() or q in p["barcode"].lower() or q in p["id"].lower()
            ]

        return results

    def find_by_barcode(self, barcode: str) -> Optional[Dict[str, Any]]:
        barcode = barcode.strip()
        for p in self.products:
            if p["barcode"] == barcode or p["id"].lower() == barcode.lower():
                return p
        return None

    def decrease_stock(self, product_id: str, qty: int) -> bool:
        for p in self.products:
            if p["id"] == product_id:
                if p["stock"] >= qty:
                    p["stock"] -= qty
                    return True
                return False
        return False

product_service = ProductService()
