"""
Main Modern Login Window for Cashier Desktop Application
Features Red & White aesthetic, Split-Screen Layout, Face ID Scanner, and PIN/Password Authentication.
"""

import customtkinter as ctk
import time
from datetime import datetime
from PIL import Image
import config
from core.auth import auth_service
from ui.face_id_scanner import FaceIDScannerWidget
from ui.pos_dashboard import POSDashboardWindow
from typing import Optional, Dict, Any

# Set CustomTkinter Appearance
ctk.set_appearance_mode("Light")
ctk.set_default_color_theme("blue")

class ModernLoginWindow(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Window Settings
        self.title(f"{config.APP_NAME} - Halaman Login Kasir")
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}")
        self.minsize(config.MIN_WIDTH, config.MIN_HEIGHT)
        self.configure(fg_color=config.COLORS["bg_main"])
        
        # Center Window on Screen
        self._center_window()

        # State Variables
        self.active_tab = "face_id"  # 'face_id' or 'pin'
        self.current_pin = ""
        self.pin_obscured = True
        self.logged_in_user = None

        # Build UI
        self._setup_layout()
        self._build_sidebar()
        self._build_auth_card()
        self._start_clock()

        # Start camera scanner by default on launch
        self.after(400, self.face_scanner.start_camera)

        # Handle window close
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _center_window(self):
        self.update_idletasks()
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        x = (screen_width - config.WINDOW_WIDTH) // 2
        y = (screen_height - config.WINDOW_HEIGHT) // 2
        self.geometry(f"{config.WINDOW_WIDTH}x{config.WINDOW_HEIGHT}+{x}+{y}")

    def _setup_layout(self):
        # 2 Columns: Left = 38% (Sidebar), Right = 62% (Auth Panel)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=3, minsize=360)
        self.grid_columnconfigure(1, weight=5, minsize=580)

    # -------------------------------------------------------------
    # SISI KIRI: BRANDING SIDEBAR & LIVE CLOCK (Deep Red & White)
    # -------------------------------------------------------------
    def _build_sidebar(self):
        sidebar = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["bg_sidebar"],
            corner_radius=0
        )
        sidebar.grid(row=0, column=0, sticky="nsew")
        sidebar.grid_columnconfigure(0, weight=1)

        # Inner Content Box
        content = ctk.CTkFrame(sidebar, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=32, pady=32)

        # Brand Badge & Logo
        logo_badge = ctk.CTkFrame(
            content,
            fg_color="#B91C1C",
            corner_radius=12,
            border_width=1,
            border_color="#F87171"
        )
        logo_badge.pack(anchor="w", pady=(0, 24))

        logo_lbl = ctk.CTkLabel(
            logo_badge,
            text="🔴 POS KASIR",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            text_color=config.COLORS["text_light"]
        )
        logo_lbl.pack(padx=14, pady=6)

        # Main Brand Title
        brand_title = ctk.CTkLabel(
            content,
            text=config.APP_NAME,
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=30, weight="bold"),
            text_color=config.COLORS["text_light"],
            anchor="w"
        )
        brand_title.pack(anchor="w", pady=(0, 4))

        tagline = ctk.CTkLabel(
            content,
            text=config.APP_TAGLINE,
            font=ctk.CTkFont(family=config.FONTS["family"], size=13),
            text_color="#FECDD3",
            anchor="w"
        )
        tagline.pack(anchor="w", pady=(0, 28))

        # Digital Clock Card
        clock_card = ctk.CTkFrame(
            content,
            fg_color="#7F1D1D",
            corner_radius=14,
            border_width=1,
            border_color="#B91C1C"
        )
        clock_card.pack(fill="x", pady=(0, 20))

        self.clock_label = ctk.CTkLabel(
            clock_card,
            text="00:00:00",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=32, weight="bold"),
            text_color=config.COLORS["text_light"]
        )
        self.clock_label.pack(pady=(12, 2))

        self.date_label = ctk.CTkLabel(
            clock_card,
            text="Sabtu, 29 Agustus 2026",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            text_color="#FCA5A5"
        )
        self.date_label.pack(pady=(0, 12))

        # Terminal & Store Info Card
        info_card = ctk.CTkFrame(
            content,
            fg_color="#881337",
            corner_radius=12,
            border_width=1,
            border_color="#BE123C"
        )
        info_card.pack(fill="x", pady=(0, 20))

        row1 = ctk.CTkFrame(info_card, fg_color="transparent")
        row1.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(row1, text="🏢 Toko:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#FDA4AF").pack(side="left")
        ctk.CTkLabel(row1, text=config.STORE_NAME, font=ctk.CTkFont(size=12, weight="bold"), text_color=config.COLORS["text_light"]).pack(side="right")

        row2 = ctk.CTkFrame(info_card, fg_color="transparent")
        row2.pack(fill="x", padx=16, pady=(0, 4))
        ctk.CTkLabel(row2, text="💻 Terminal:", font=ctk.CTkFont(size=12), text_color="#FDA4AF").pack(side="left")
        ctk.CTkLabel(row2, text=config.TERMINAL_ID, font=ctk.CTkFont(size=12), text_color=config.COLORS["text_light"]).pack(side="right")

        row3 = ctk.CTkFrame(info_card, fg_color="transparent")
        row3.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(row3, text="🔒 Status:", font=ctk.CTkFont(size=12), text_color="#FDA4AF").pack(side="left")
        ctk.CTkLabel(row3, text="● Sistem Siap", font=ctk.CTkFont(size=12, weight="bold"), text_color="#86EFAC").pack(side="right")

        # Feature Highlights
        features = [
            "✨ Login Otomatis dengan Face ID",
            "⚡ Akses Cepat PIN Kasir 4 Digit",
            "🛡️ Keamanan Berlapis Multi-User"
        ]
        feat_frame = ctk.CTkFrame(content, fg_color="transparent")
        feat_frame.pack(fill="x", pady=(10, 0))
        for feat in features:
            f_lbl = ctk.CTkLabel(
                feat_frame,
                text=feat,
                font=ctk.CTkFont(family=config.FONTS["family"], size=12),
                text_color="#FEE2E2",
                anchor="w"
            )
            f_lbl.pack(anchor="w", pady=3)

        # Footer Version Tag
        spacer = ctk.CTkFrame(content, fg_color="transparent")
        spacer.pack(fill="both", expand=True)

        ver_lbl = ctk.CTkLabel(
            content,
            text=f"{config.APP_NAME} {config.APP_VERSION} • Windows Edition",
            font=ctk.CTkFont(family=config.FONTS["family"], size=11),
            text_color="#FCA5A5"
        )
        ver_lbl.pack(side="bottom", anchor="w")

    # -------------------------------------------------------------
    # SISI KANAN: AUTHENTICATION CARD & TAB SWITCHER
    # -------------------------------------------------------------
    def _build_auth_card(self):
        self.right_container = ctk.CTkFrame(self, fg_color=config.COLORS["bg_main"])
        self.right_container.grid(row=0, column=1, sticky="nsew", padx=28, pady=24)
        self.right_container.grid_columnconfigure(0, weight=1)
        self.right_container.grid_rowconfigure(2, weight=1)

        # Top Header & Greetings
        header_box = ctk.CTkFrame(self.right_container, fg_color="transparent")
        header_box.grid(row=0, column=0, sticky="ew", pady=(0, 14))

        title = ctk.CTkLabel(
            header_box,
            text="Autentikasi Kasir",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=22, weight="bold"),
            text_color=config.COLORS["text_dark"],
            anchor="w"
        )
        title.pack(anchor="w")

        subtitle = ctk.CTkLabel(
            header_box,
            text="Pilih metode verifikasi untuk memulai sesi transaksi penjualan",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13),
            text_color=config.COLORS["text_muted"],
            anchor="w"
        )
        subtitle.pack(anchor="w", pady=(2, 0))

        # Modern Segmented Tab Switcher (Face ID vs PIN/Password)
        tab_container = ctk.CTkFrame(
            self.right_container,
            fg_color=config.COLORS["bg_card"],
            border_width=1,
            border_color=config.COLORS["border_light"],
            corner_radius=12,
            height=48
        )
        tab_container.grid(row=1, column=0, sticky="ew", pady=(0, 14))
        tab_container.grid_propagate(False)
        tab_container.grid_columnconfigure(0, weight=1)
        tab_container.grid_columnconfigure(1, weight=1)

        self.tab_face_btn = ctk.CTkButton(
            tab_container,
            text="📷  Face ID (Scan Kamera)",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            text_color=config.COLORS["text_light"],
            corner_radius=8,
            height=38,
            command=lambda: self._switch_tab("face_id")
        )
        self.tab_face_btn.grid(row=0, column=0, padx=5, pady=5, sticky="nsew")

        self.tab_pin_btn = ctk.CTkButton(
            tab_container,
            text="🔢  PIN / Password Manual",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color="transparent",
            text_color=config.COLORS["text_muted"],
            hover_color=config.COLORS["primary_subtle"],
            corner_radius=8,
            height=38,
            command=lambda: self._switch_tab("pin")
        )
        self.tab_pin_btn.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

        # Main Card Content Area
        self.card_body = ctk.CTkFrame(
            self.right_container,
            fg_color=config.COLORS["bg_card"],
            corner_radius=16,
            border_width=1,
            border_color=config.COLORS["border_light"]
        )
        self.card_body.grid(row=2, column=0, sticky="nsew", pady=(0, 10))
        self.card_body.grid_columnconfigure(0, weight=1)
        self.card_body.grid_rowconfigure(0, weight=1)

        # Tab 1: Face ID Scanner Widget
        self.face_scanner = FaceIDScannerWidget(
            self.card_body,
            on_success_callback=self._on_login_success,
            on_status_callback=self._show_toast
        )
        self.face_scanner.grid(row=0, column=0, sticky="nsew", padx=20, pady=15)

        # Tab 2: PIN / Password Form Widget
        self.pin_form = self._create_pin_form_widget(self.card_body)

        # Toast / Status Banner (Floating at bottom)
        self.toast_banner = ctk.CTkFrame(
            self.right_container,
            fg_color=config.COLORS["primary_subtle"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=10,
            height=38
        )
        self.toast_banner.grid(row=3, column=0, sticky="ew")
        self.toast_banner.grid_propagate(False)

        self.toast_icon = ctk.CTkLabel(
            self.toast_banner,
            text="ℹ️",
            font=ctk.CTkFont(size=14)
        )
        self.toast_icon.pack(side="left", padx=(12, 6))

        self.toast_label = ctk.CTkLabel(
            self.toast_banner,
            text="Silakan lakukan verifikasi wajah atau masukkan PIN kasir untuk masuk.",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            text_color=config.COLORS["text_dark"]
        )
        self.toast_label.pack(side="left", fill="x", expand=True, padx=4)

    # -------------------------------------------------------------
    # TAB 2: PIN NUMPAD & PASSWORD FORM
    # -------------------------------------------------------------
    def _create_pin_form_widget(self, parent) -> ctk.CTkFrame:
        form = ctk.CTkFrame(parent, fg_color="transparent")
        form.grid_columnconfigure(0, weight=1)
        form.grid_columnconfigure(1, weight=1)

        # Left Column: PIN Display & Digital Numpad
        left_numpad = ctk.CTkFrame(form, fg_color="transparent")
        left_numpad.grid(row=0, column=0, padx=(10, 15), pady=10, sticky="nsew")

        pin_title = ctk.CTkLabel(
            left_numpad,
            text="Masukkan PIN Kasir (4 Digit)",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            text_color=config.COLORS["text_dark"]
        )
        pin_title.pack(anchor="w", pady=(0, 8))

        # PIN Dots Display
        self.pin_display = ctk.CTkEntry(
            left_numpad,
            placeholder_text="• • • •",
            font=ctk.CTkFont(family="Consolas", size=22, weight="bold"),
            justify="center",
            height=46,
            corner_radius=10,
            border_width=2,
            border_color=config.COLORS["border_red"],
            show="●"
        )
        self.pin_display.pack(fill="x", pady=(0, 12))
        self.pin_display.bind("<Return>", lambda e: self._submit_pin())

        # Touch / Click Numpad Grid
        numpad_frame = ctk.CTkFrame(left_numpad, fg_color="transparent")
        numpad_frame.pack(fill="x")
        for i in range(3):
            numpad_frame.grid_columnconfigure(i, weight=1)

        buttons = [
            ('1', 0, 0), ('2', 0, 1), ('3', 0, 2),
            ('4', 1, 0), ('5', 1, 1), ('6', 1, 2),
            ('7', 2, 0), ('8', 2, 1), ('9', 2, 2),
            ('C', 3, 0), ('0', 3, 1), ('⌫', 3, 2)
        ]

        for text, r, c in buttons:
            btn_fg = config.COLORS["bg_card"]
            btn_text_color = config.COLORS["text_dark"]
            btn_border = config.COLORS["border_light"]

            if text == 'C':
                btn_text_color = config.COLORS["primary"]
                btn_border = config.COLORS["border_red"]
            elif text == '⌫':
                btn_text_color = "#D97706"

            btn = ctk.CTkButton(
                numpad_frame,
                text=text,
                font=ctk.CTkFont(family=config.FONTS["family"], size=16, weight="bold"),
                fg_color=btn_fg,
                hover_color=config.COLORS["primary_light"],
                text_color=btn_text_color,
                border_width=1,
                border_color=btn_border,
                corner_radius=8,
                height=42,
                width=65,
                command=lambda val=text: self._on_numpad_click(val)
            )
            btn.grid(row=r, column=c, padx=3, pady=3, sticky="nsew")

        # Submit PIN Button
        self.btn_login_pin = ctk.CTkButton(
            left_numpad,
            text="🔓 Masuk dengan PIN",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=10,
            height=42,
            command=self._submit_pin
        )
        self.btn_login_pin.pack(fill="x", pady=(12, 0))

        # Right Column: Alternative Username/Password Login & Quick Staff Presets
        right_alt = ctk.CTkFrame(form, fg_color="transparent")
        right_alt.grid(row=0, column=1, padx=(15, 10), pady=10, sticky="nsew")

        alt_title = ctk.CTkLabel(
            right_alt,
            text="Atau Kredensial Akun",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            text_color=config.COLORS["text_dark"]
        )
        alt_title.pack(anchor="w", pady=(0, 8))

        self.user_entry = ctk.CTkEntry(
            right_alt,
            placeholder_text="Username (contoh: budi)",
            font=ctk.CTkFont(size=12),
            height=38,
            corner_radius=8
        )
        self.user_entry.pack(fill="x", pady=(0, 8))

        self.pass_entry = ctk.CTkEntry(
            right_alt,
            placeholder_text="Password",
            show="●",
            font=ctk.CTkFont(size=12),
            height=38,
            corner_radius=8
        )
        self.pass_entry.pack(fill="x", pady=(0, 10))

        btn_login_cred = ctk.CTkButton(
            right_alt,
            text="Masuk Kredensial",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12, weight="bold"),
            fg_color="#334155",
            hover_color="#1E293B",
            corner_radius=8,
            height=36,
            command=self._submit_credentials
        )
        btn_login_cred.pack(fill="x", pady=(0, 16))

        # Demo Quick Select Presets
        demo_card = ctk.CTkFrame(
            right_alt,
            fg_color=config.COLORS["primary_subtle"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=10
        )
        demo_card.pack(fill="x")

        ctk.CTkLabel(
            demo_card,
            text="⚡ Akun Demo Kasir (Klik untuk isi PIN):",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=config.COLORS["primary"]
        ).pack(anchor="w", padx=12, pady=(10, 6))

        for u in auth_service.get_users_list():
            btn_demo = ctk.CTkButton(
                demo_card,
                text=f"{u['avatar_icon']} {u['name']} (PIN: {u['pin']})",
                font=ctk.CTkFont(size=11),
                fg_color=config.COLORS["bg_card"],
                hover_color=config.COLORS["primary_light"],
                text_color=config.COLORS["text_dark"],
                border_width=1,
                border_color=config.COLORS["border_light"],
                corner_radius=6,
                height=28,
                anchor="w",
                command=lambda p=u["pin"]: self._quick_fill_pin(p)
            )
            btn_demo.pack(fill="x", padx=10, pady=2)

        ctk.CTkLabel(demo_card, text="", height=4).pack() # Padding

        return form

    # -------------------------------------------------------------
    # TAB SWITCHING LOGIC
    # -------------------------------------------------------------
    def _switch_tab(self, target_tab: str):
        self.active_tab = target_tab
        if target_tab == "face_id":
            self.tab_face_btn.configure(
                fg_color=config.COLORS["primary"],
                text_color=config.COLORS["text_light"]
            )
            self.tab_pin_btn.configure(
                fg_color="transparent",
                text_color=config.COLORS["text_muted"]
            )
            self.pin_form.grid_forget()
            self.face_scanner.grid(row=0, column=0, sticky="nsew", padx=20, pady=15)
            self.face_scanner.start_camera()
            self._show_toast("INFO", "Mode Face ID aktif. Posisikan wajah Anda di depan kamera.")
        else:
            self.tab_pin_btn.configure(
                fg_color=config.COLORS["primary"],
                text_color=config.COLORS["text_light"]
            )
            self.tab_face_btn.configure(
                fg_color="transparent",
                text_color=config.COLORS["text_muted"]
            )
            self.face_scanner.stop_camera()
            self.face_scanner.grid_forget()
            self.pin_form.grid(row=0, column=0, sticky="nsew", padx=20, pady=15)
            self._show_toast("INFO", "Mode PIN / Kredensial aktif. Masukkan 4 digit PIN kasir Anda.")

    # -------------------------------------------------------------
    # PIN & AUTH ACTIONS
    # -------------------------------------------------------------
    def _on_numpad_click(self, char: str):
        if char == 'C':
            self.current_pin = ""
        elif char == '⌫':
            self.current_pin = self.current_pin[:-1]
        else:
            if len(self.current_pin) < 4:
                self.current_pin += char

        self.pin_display.delete(0, "end")
        self.pin_display.insert(0, self.current_pin)

        # Auto-submit if 4 digits entered
        if len(self.current_pin) == 4:
            self.after(200, self._submit_pin)

    def _quick_fill_pin(self, pin: str):
        self.current_pin = pin
        self.pin_display.delete(0, "end")
        self.pin_display.insert(0, self.current_pin)
        self.after(200, self._submit_pin)

    def _submit_pin(self):
        pin = self.pin_display.get().strip()
        success, user, message = auth_service.authenticate_pin(pin)
        if success and user:
            self._show_toast("SUCCESS", message)
            self._on_login_success(user)
        else:
            self._show_toast("ERROR", message)
            self.current_pin = ""
            self.pin_display.delete(0, "end")

    def _submit_credentials(self):
        u = self.user_entry.get()
        p = self.pass_entry.get()
        success, user, message = auth_service.authenticate_credentials(u, p)
        if success and user:
            self._show_toast("SUCCESS", message)
            self._on_login_success(user)
        else:
            self._show_toast("ERROR", message)

    def _show_toast(self, status: str, text: str):
        if status == "SUCCESS":
            self.toast_banner.configure(
                fg_color=config.COLORS["success_light"],
                border_color="#86EFAC"
            )
            self.toast_icon.configure(text="✅")
            self.toast_label.configure(text=text, text_color="#14532D")
        elif status == "ERROR":
            self.toast_banner.configure(
                fg_color=config.COLORS["error_light"],
                border_color="#FCA5A5"
            )
            self.toast_icon.configure(text="❌")
            self.toast_label.configure(text=text, text_color="#7F1D1D")
        else:
            self.toast_banner.configure(
                fg_color=config.COLORS["primary_subtle"],
                border_color=config.COLORS["border_red"]
            )
            self.toast_icon.configure(text="ℹ️")
            self.toast_label.configure(text=text, text_color=config.COLORS["text_dark"])

    # -------------------------------------------------------------
    # LOGIN SUCCESS MODAL & DASHBOARD PREVIEW
    # -------------------------------------------------------------
    def _on_login_success(self, user: Dict[str, Any]):
        self.logged_in_user = user
        self.face_scanner.stop_camera()

        # Build Sleek Success Modal Overlay
        modal = ctk.CTkToplevel(self)
        modal.title("Login Berhasil - Sesi Kasir Aktif")
        modal.geometry("480x380")
        modal.resizable(False, False)
        modal.transient(self)
        modal.grab_set()

        # Center modal
        modal.update_idletasks()
        x = self.winfo_x() + (self.winfo_width() - 480) // 2
        y = self.winfo_y() + (self.winfo_height() - 380) // 2
        modal.geometry(f"+{x}+{y}")
        modal.configure(fg_color=config.COLORS["bg_card"])

        content = ctk.CTkFrame(modal, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=28, pady=28)

        # Success Icon
        ctk.CTkLabel(
            content,
            text="🎉",
            font=ctk.CTkFont(size=44)
        ).pack(pady=(0, 8))

        ctk.CTkLabel(
            content,
            text="Autentikasi Berhasil!",
            font=ctk.CTkFont(family=config.FONTS["family_heading"], size=20, weight="bold"),
            text_color=config.COLORS["success"]
        ).pack()

        ctk.CTkLabel(
            content,
            text="Sesi kasir berhasil dibuka dan siap melakukan transaksi.",
            font=ctk.CTkFont(size=12),
            text_color=config.COLORS["text_muted"]
        ).pack(pady=(2, 16))

        # Cashier Profile Card
        card = ctk.CTkFrame(
            content,
            fg_color=config.COLORS["primary_subtle"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=12
        )
        card.pack(fill="x", pady=(0, 20))

        c_row1 = ctk.CTkFrame(card, fg_color="transparent")
        c_row1.pack(fill="x", padx=16, pady=(12, 4))
        ctk.CTkLabel(c_row1, text="Nama Petugas:", font=ctk.CTkFont(size=12), text_color=config.COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(c_row1, text=f"{user['avatar_icon']} {user['name']}", font=ctk.CTkFont(size=13, weight="bold"), text_color=config.COLORS["text_dark"]).pack(side="right")

        c_row2 = ctk.CTkFrame(card, fg_color="transparent")
        c_row2.pack(fill="x", padx=16, pady=(0, 4))
        ctk.CTkLabel(c_row2, text="ID Kasir / Role:", font=ctk.CTkFont(size=12), text_color=config.COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(c_row2, text=f"{user['id']} • {user['role']}", font=ctk.CTkFont(size=12, weight="bold"), text_color=config.COLORS["primary"]).pack(side="right")

        c_row3 = ctk.CTkFrame(card, fg_color="transparent")
        c_row3.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(c_row3, text="Shift Penjualan:", font=ctk.CTkFont(size=12), text_color=config.COLORS["text_muted"]).pack(side="left")
        ctk.CTkLabel(c_row3, text=user['shift'], font=ctk.CTkFont(size=12), text_color=config.COLORS["text_dark"]).pack(side="right")

        # Action Buttons
        btn_action_box = ctk.CTkFrame(content, fg_color="transparent")
        btn_action_box.pack(fill="x")
        btn_action_box.grid_columnconfigure(0, weight=3)
        btn_action_box.grid_columnconfigure(1, weight=2)

        def _enter_pos():
            modal.destroy()
            self.withdraw()
            
            def _on_pos_logout():
                auth_service.logout()
                self.deiconify()
                self.current_pin = ""
                self.pin_display.delete(0, "end")
                if self.active_tab == "face_id":
                    self.face_scanner.start_camera()
                self._show_toast("INFO", "Sesi kasir ditutup. Silakan login kembali.")

            POSDashboardWindow(
                master=self,
                current_user=user,
                on_logout_callback=_on_pos_logout
            )

        def _switch_account():
            auth_service.logout()
            modal.destroy()
            if self.active_tab == "face_id":
                self.face_scanner.start_camera()
            self._show_toast("INFO", "Sesi ditutup. Silakan login kembali.")

        btn_dashboard = ctk.CTkButton(
            btn_action_box,
            text="🚀 Buka Kasir Penjualan",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=10,
            height=40,
            command=_enter_pos
        )
        btn_dashboard.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        btn_logout = ctk.CTkButton(
            btn_action_box,
            text="Ganti Akun",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            fg_color="transparent",
            hover_color=config.COLORS["primary_light"],
            text_color=config.COLORS["primary"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=10,
            height=40,
            command=_switch_account
        )
        btn_logout.grid(row=0, column=1, sticky="ew")

    # -------------------------------------------------------------
    # LIVE CLOCK
    # -------------------------------------------------------------
    def _start_clock(self):
        now = datetime.now()
        days_id = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
        months_id = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
        
        day_name = days_id[now.weekday()]
        month_name = months_id[now.month - 1]
        
        self.clock_label.configure(text=now.strftime("%H:%M:%S"))
        self.date_label.configure(text=f"{day_name}, {now.day} {month_name} {now.year}")
        self.after(1000, self._start_clock)

    def _on_close(self):
        self.face_scanner.stop_camera()
        self.destroy()
