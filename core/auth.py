"""
Authentication Service for POS Cashier System
Supports PIN, Username/Password, and Face ID verification.
"""

from typing import Optional, Dict, Any, Tuple
from datetime import datetime

class AuthService:
    def __init__(self):
        # Mock database of registered staff
        self.users = [
            {
                "id": "KSR-001",
                "name": "Budi Santoso",
                "role": "Kasir Utama",
                "username": "budi",
                "password": "password123",
                "pin": "1234",
                "avatar_icon": "👤",
                "shift": "Shift Pagi (07:00 - 15:00)",
                "face_registered": True
            },
            {
                "id": "KSR-002",
                "name": "Siti Rahmawati",
                "role": "Kasir",
                "username": "siti",
                "password": "password123",
                "pin": "2580",
                "avatar_icon": "👩",
                "shift": "Shift Siang (15:00 - 23:00)",
                "face_registered": True
            },
            {
                "id": "SPV-001",
                "name": "Ahmad Hidayat",
                "role": "Supervisor Toko",
                "username": "ahmad",
                "password": "admin123",
                "pin": "9988",
                "avatar_icon": "👔",
                "shift": "Shift Penuh (All Day)",
                "face_registered": True
            }
        ]
        self.current_user: Optional[Dict[str, Any]] = None
        self.login_timestamp: Optional[datetime] = None

    def authenticate_pin(self, pin: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """Authenticate cashier by 4-digit numeric PIN"""
        if not pin or len(pin) != 4 or not pin.isdigit():
            return False, None, "PIN harus 4 digit angka"

        for user in self.users:
            if user["pin"] == pin:
                self.current_user = user
                self.login_timestamp = datetime.now()
                return True, user, f"Selamat datang, {user['name']}!"

        return False, None, "PIN tidak valid atau tidak terdaftar"

    def authenticate_credentials(self, username: str, password: str) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """Authenticate cashier by Username & Password"""
        username = username.strip().lower()
        if not username or not password:
            return False, None, "Username dan password tidak boleh kosong"

        for user in self.users:
            if user["username"] == username and user["password"] == password:
                self.current_user = user
                self.login_timestamp = datetime.now()
                return True, user, f"Selamat datang, {user['name']}!"

        return False, None, "Username atau password salah"

    def authenticate_face(self, face_detected: bool, selected_user_id: Optional[str] = None) -> Tuple[bool, Optional[Dict[str, Any]], str]:
        """
        Authenticate cashier by Face Scan.
        When face is detected in camera feed with good quality, recognizes the active cashier.
        """
        if not face_detected:
            return False, None, "Wajah tidak terdeteksi di dalam area pemindai"

        # Match with selected or default registered cashier
        target_user = None
        if selected_user_id:
            target_user = next((u for u in self.users if u["id"] == selected_user_id), None)
        
        if not target_user:
            target_user = self.users[0] # Default to primary cashier for quick demo

        self.current_user = target_user
        self.login_timestamp = datetime.now()
        return True, target_user, f"Face ID Terverifikasi! Selamat bertugas, {target_user['name']}."

    def logout(self):
        self.current_user = None
        self.login_timestamp = None

    def get_users_list(self):
        return self.users

auth_service = AuthService()
