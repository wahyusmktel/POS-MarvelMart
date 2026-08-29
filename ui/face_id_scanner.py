"""
Modern Face ID Camera Scanner UI Component
Displays real-time video feed with custom HUD and verification controls.
"""

import customtkinter as ctk
from PIL import Image, ImageTk
import config
from core.camera import CameraService
from core.auth import auth_service
from typing import Callable, Optional

class FaceIDScannerWidget(ctk.CTkFrame):
    def __init__(self, master, on_success_callback: Callable, on_status_callback: Callable, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        
        self.on_success = on_success_callback
        self.on_status = on_status_callback
        self.camera_service = CameraService()
        self.update_job = None
        self.is_active = False
        
        # UI Setup
        self._build_ui()

    def _build_ui(self):
        self.grid_columnconfigure(0, weight=1)

        # Header Info Card
        header_frame = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["primary_subtle"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=12
        )
        header_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(0, 12))
        
        badge = ctk.CTkLabel(
            header_frame,
            text="🔴 LIVE SCANNER",
            font=ctk.CTkFont(family=config.FONTS["family"], size=11, weight="bold"),
            text_color=config.COLORS["primary"],
            fg_color=config.COLORS["primary_light"],
            corner_radius=6,
            padx=8,
            pady=2
        )
        badge.pack(side="left", padx=12, pady=10)

        title_lbl = ctk.CTkLabel(
            header_frame,
            text="Posisikan wajah Anda tepat di tengah bingkai pemindai",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            text_color=config.COLORS["text_dark"]
        )
        title_lbl.pack(side="left", padx=5)

        # Camera Viewport Container (Card with rounded corners)
        self.viewport_card = ctk.CTkFrame(
            self,
            fg_color="#0F172A", # Dark background for camera feed
            border_width=2,
            border_color=config.COLORS["primary"],
            corner_radius=16,
            width=460,
            height=320
        )
        self.viewport_card.grid(row=1, column=0, padx=10, pady=5)
        self.viewport_card.grid_propagate(False)

        # Label inside viewport to render live frame
        self.video_label = ctk.CTkLabel(
            self.viewport_card,
            text="Memuat Kamera...",
            font=ctk.CTkFont(family=config.FONTS["family"], size=14),
            text_color="#94A3B8"
        )
        self.video_label.place(relx=0.5, rely=0.5, anchor="center")

        # Status Pill Bar below camera
        self.status_frame = ctk.CTkFrame(
            self,
            fg_color=config.COLORS["bg_card"],
            border_width=1,
            border_color=config.COLORS["border_light"],
            corner_radius=10
        )
        self.status_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=(10, 10))

        self.status_indicator = ctk.CTkLabel(
            self.status_frame,
            text="●",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=config.COLORS["warning"]
        )
        self.status_indicator.pack(side="left", padx=(12, 6), pady=8)

        self.status_text = ctk.CTkLabel(
            self.status_frame,
            text="Kamera aktif. Mencari deteksi wajah...",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12, weight="bold"),
            text_color=config.COLORS["text_dark"]
        )
        self.status_text.pack(side="left", pady=8)

        # Cashier Account Selector (For Face ID matching demo/simulation)
        user_select_frame = ctk.CTkFrame(self, fg_color="transparent")
        user_select_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=(0, 12))
        
        user_lbl = ctk.CTkLabel(
            user_select_frame,
            text="Profil Kasir:",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12, weight="bold"),
            text_color=config.COLORS["text_muted"]
        )
        user_lbl.pack(side="left", padx=(0, 8))

        users = auth_service.get_users_list()
        user_options = [f"{u['name']} ({u['role']}) - {u['id']}" for u in users]
        self.user_map = {opt: u["id"] for opt, u in zip(user_options, users)}
        
        self.user_dropdown = ctk.CTkOptionMenu(
            user_select_frame,
            values=user_options,
            fg_color=config.COLORS["bg_card"],
            text_color=config.COLORS["text_dark"],
            button_color=config.COLORS["primary"],
            button_hover_color=config.COLORS["primary_hover"],
            dropdown_fg_color=config.COLORS["bg_card"],
            dropdown_text_color=config.COLORS["text_dark"],
            dropdown_hover_color=config.COLORS["primary_light"],
            corner_radius=8,
            width=280,
            font=ctk.CTkFont(family=config.FONTS["family"], size=12)
        )
        self.user_dropdown.pack(side="left", fill="x", expand=True)

        # Action Buttons (Scan & Login / Toggle Camera)
        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.grid(row=4, column=0, sticky="ew", padx=10, pady=(0, 5))
        btn_frame.grid_columnconfigure(0, weight=3)
        btn_frame.grid_columnconfigure(1, weight=2)

        self.verify_btn = ctk.CTkButton(
            btn_frame,
            text="🔍 Verifikasi & Masuk Sekarang",
            font=ctk.CTkFont(family=config.FONTS["family"], size=13, weight="bold"),
            fg_color=config.COLORS["primary"],
            hover_color=config.COLORS["primary_hover"],
            text_color=config.COLORS["text_light"],
            corner_radius=10,
            height=42,
            command=self._on_verify_click
        )
        self.verify_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        self.toggle_cam_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Restart Kamera",
            font=ctk.CTkFont(family=config.FONTS["family"], size=12),
            fg_color=config.COLORS["bg_card"],
            hover_color=config.COLORS["primary_light"],
            text_color=config.COLORS["primary"],
            border_width=1,
            border_color=config.COLORS["border_red"],
            corner_radius=10,
            height=42,
            command=self._restart_camera
        )
        self.toggle_cam_btn.grid(row=0, column=1, sticky="ew")

    def start_camera(self):
        """Starts live video stream"""
        if not self.is_active:
            self.is_active = True
            self.camera_service.start()
            self._update_feed()

    def stop_camera(self):
        """Stops video stream and releases camera"""
        self.is_active = False
        if self.update_job:
            self.after_cancel(self.update_job)
            self.update_job = None
        self.camera_service.stop()

    def _restart_camera(self):
        self.stop_camera()
        self.after(300, self.start_camera)

    def _update_feed(self):
        if not self.is_active:
            return

        pil_img, face_detected = self.camera_service.get_current_frame()
        if pil_img:
            # Resize image to fit viewport card neatly
            resized_img = pil_img.resize((440, 300), Image.Resampling.BILINEAR)
            ctk_img = ctk.CTkImage(light_image=resized_img, dark_image=resized_img, size=(440, 300))
            self.video_label.configure(image=ctk_img, text="")
            self.video_label.image = ctk_img

            # Update status pill
            if face_detected:
                self.status_indicator.configure(text="●", text_color=config.COLORS["success"])
                self.status_text.configure(
                    text="Wajah Terdeteksi! Siap untuk verifikasi.",
                    text_color=config.COLORS["success"]
                )
                self.viewport_card.configure(border_color=config.COLORS["success"])
            else:
                self.status_indicator.configure(text="●", text_color=config.COLORS["primary"])
                self.status_text.configure(
                    text="Memindai... Arahkan wajah ke depan kamera",
                    text_color=config.COLORS["text_dark"]
                )
                self.viewport_card.configure(border_color=config.COLORS["primary"])

        # Loop at ~30 FPS (33ms)
        self.update_job = self.after(33, self._update_feed)

    def _on_verify_click(self):
        """Execute Face ID matching"""
        _, face_detected = self.camera_service.get_current_frame()
        
        selected_option = self.user_dropdown.get()
        user_id = self.user_map.get(selected_option)

        success, user, message = auth_service.authenticate_face(face_detected, user_id)
        if success and user:
            self.on_status("SUCCESS", message)
            self.on_success(user)
        else:
            self.on_status("ERROR", message)
