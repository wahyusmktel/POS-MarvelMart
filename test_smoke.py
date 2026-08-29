"""
Extended Smoke Test for POS Application
Tests Auth, Camera, Product Catalog, Inventory, Cart Engine, Checkout, Printer Service, and Thermal PDF Generator.
"""

import os
from core.auth import auth_service
from core.camera import CameraService
from core.products import product_service
from core.cart import cart_service
from core.printer import printer_service

def test_auth():
    print("[1] Testing PIN Auth...")
    success, user, msg = auth_service.authenticate_pin("1234")
    assert success is True, "PIN 1234 should succeed"
    assert user["name"] == "Budi Santoso"
    print(f"  -> OK: {msg}")

    print("[2] Testing Invalid PIN Auth...")
    success, user, msg = auth_service.authenticate_pin("0000")
    assert success is False, "PIN 0000 should fail"
    print(f"  -> OK: {msg}")

    print("[3] Testing Credentials Auth...")
    success, user, msg = auth_service.authenticate_credentials("siti", "password123")
    assert success is True, "Siti login should succeed"
    print(f"  -> OK: {msg}")

    print("[4] Testing Face ID Auth...")
    success, user, msg = auth_service.authenticate_face(face_detected=True, selected_user_id="SPV-001")
    assert success is True, "Face ID should succeed when face is detected"
    assert user["role"] == "Supervisor Toko"
    print(f"  -> OK: {msg}")

def test_camera():
    print("[5] Testing Camera Service...")
    cam = CameraService()
    cam.start()
    frame, detected = cam.get_current_frame()
    assert frame is not None, "Frame should be captured (real or simulated)"
    print(f"  -> OK: Captured frame size={frame.size}, detected={detected}")
    cam.stop()
    print("  -> OK: Camera released successfully")

def test_products_and_cart():
    print("[6] Testing Product Catalog & Search...")
    all_prods = product_service.get_all_products()
    assert len(all_prods) >= 15, "Should have rich catalog dataset"
    
    # Filter by category
    drinks = product_service.filter_products(category="Minuman Segar")
    assert len(drinks) > 0, "Should find drink products"
    print(f"  -> OK: Found {len(drinks)} drink items")

    # Search by barcode
    indomie = product_service.find_by_barcode("899277512301")
    assert indomie is not None, "Should find Indomie by barcode"
    assert indomie["name"] == "Indomie Goreng Spesial 85g"
    print(f"  -> OK: Barcode lookup found '{indomie['name']}'")

    print("[7] Testing Shopping Cart & Calculations...")
    cart_service.clear_cart()
    cart_service.add_item(indomie, qty=3) # 3 x 3500 = 10500
    
    pocari = product_service.find_by_barcode("899300520202")
    cart_service.add_item(pocari, qty=2)  # 2 x 8500 = 17000

    subtotal = cart_service.get_subtotal()
    assert subtotal == (3 * 3500 + 2 * 8500), f"Subtotal should be 27500, got {subtotal}"
    print(f"  -> OK: Subtotal calculated correctly = Rp {subtotal:,}")

    # Test Discount 10%
    cart_service.set_discount_percent(10.0)
    disc = cart_service.get_discount_amount()
    assert disc == 2750, f"Discount 10% should be 2750, got {disc}"
    print(f"  -> OK: Discount 10% calculated = Rp {disc:,}")

    # Test PPN 11%
    tax = cart_service.get_tax_amount()
    expected_tax = int((27500 - 2750) * 0.11)
    assert tax == expected_tax, f"Tax should be {expected_tax}, got {tax}"
    print(f"  -> OK: PPN 11% calculated = Rp {tax:,}")

    grand_total = cart_service.get_grand_total()
    expected_gt = 27500 - 2750 + expected_tax
    assert grand_total == expected_gt, f"Grand total mismatch: {grand_total} vs {expected_gt}"
    print(f"  -> OK: Grand total = Rp {grand_total:,}")

    print("[8] Testing Checkout & Thermal Receipt Generation...")
    initial_stock = indomie["stock"]
    success, trx, msg = cart_service.process_checkout(
        payment_method="Tunai",
        amount_paid=50000,
        cashier_name="Budi Santoso",
        customer_name="Pelanggan VIP"
    )
    assert success is True, "Checkout should succeed"
    assert trx["change"] == (50000 - grand_total), "Change calculated correctly"
    assert indomie["stock"] == (initial_stock - 3), "Inventory stock should decrease"
    print(f"  -> OK: Checkout completed with change Rp {trx['change']:,}")

    return trx

def test_printer_service(trx):
    print("[9] Testing Thermal PDF Receipt Generation...")
    pdf_path = printer_service.generate_pdf_receipt(trx)
    assert os.path.exists(pdf_path), f"PDF file should be created at {pdf_path}"
    assert os.path.getsize(pdf_path) > 1000, "PDF file should not be empty"
    print(f"  -> OK: PDF receipt generated successfully at '{pdf_path}' ({os.path.getsize(pdf_path)} bytes)")

    print("[10] Testing Printer Settings Save & Load...")
    orig_settings = printer_service.get_settings()
    printer_service.save_settings({"paper_size": "80mm", "auto_save_pdf": True})
    updated = printer_service.get_settings()
    assert updated["paper_size"] == "80mm", "Paper size setting should be updated to 80mm"
    print("  -> OK: Printer settings persisted correctly")

if __name__ == "__main__":
    test_auth()
    test_camera()
    trx = test_products_and_cart()
    test_printer_service(trx)
    print("\n[SUCCESS] All POS and Printer tests passed successfully!")
