"""
Configuration and Theme Design System
Modern Red & White Theme for Windows POS Application
"""

# App Information
APP_NAME = "RedPOS Pro"
APP_VERSION = "v1.0.0"
APP_TAGLINE = "Sistem Kasir Modern & Terintegrasi"
STORE_NAME = "INDOMARVEL MART"
TERMINAL_ID = "POS-TERMINAL-01"

# Window Geometry
WINDOW_WIDTH = 1100
WINDOW_HEIGHT = 720
MIN_WIDTH = 980
MIN_HEIGHT = 650

# Modern Red & White Color Palette
COLORS = {
    # Primary Red Variations
    "primary": "#DC2626",          # Vibrant Crimson Red
    "primary_hover": "#B91C1C",    # Darker Crimson on hover
    "primary_active": "#991B1B",   # Deep Red on click
    "primary_light": "#FEE2E2",    # Soft Red Tint (Badges / Highlights)
    "primary_subtle": "#FFF1F2",   # Subtle Rose background

    # White & Backgrounds
    "bg_main": "#F8FAFC",          # Soft Slate/Off-white (Clean modern look)
    "bg_card": "#FFFFFF",          # Pure Crisp White for Cards
    "bg_sidebar": "#991B1B",       # Deep Elegant Red for Brand Banner
    "bg_sidebar_gradient": "#DC2626",

    # Accents & Borders
    "border_light": "#E2E8F0",     # Subtle gray border
    "border_red": "#FCA5A5",       # Soft red border
    "border_focus": "#DC2626",     # Red border on input focus

    # Text Colors
    "text_dark": "#0F172A",        # Deep Charcoal/Slate for high readability
    "text_muted": "#64748B",       # Slate Gray for subtitles/hints
    "text_light": "#FFFFFF",       # Crisp White text on dark/red backgrounds
    "text_red": "#DC2626",         # Primary Red accent text

    # Status & Feedback
    "success": "#16A34A",          # Green for verified/success
    "success_light": "#DCFCE7",
    "warning": "#F59E0B",          # Amber for warnings
    "error": "#EF4444",            # Error Red
    "error_light": "#FEE2E2",

    # Scanner Specific
    "scanner_hud": "#DC2626",      # HUD Red lines
    "scanner_glow": "#FF4D4D",     # Scanner glow effect
    "scanner_active": "#22C55E",   # Green when face matched
}

# Typography
FONTS = {
    "family": "Segoe UI",
    "family_heading": "Segoe UI Variable Display",
    "title": ("Segoe UI", 24, "bold"),
    "subtitle": ("Segoe UI", 13),
    "header": ("Segoe UI", 18, "bold"),
    "sub_header": ("Segoe UI", 15, "bold"),
    "body": ("Segoe UI", 13),
    "body_bold": ("Segoe UI", 13, "bold"),
    "caption": ("Segoe UI", 11),
    "caption_bold": ("Segoe UI", 11, "bold"),
    "clock": ("Segoe UI", 28, "bold"),
    "date": ("Segoe UI", 12),
    "button": ("Segoe UI", 13, "bold"),
    "numpad": ("Segoe UI", 16, "bold"),
    "scanner_hud": ("Consolas", 11, "bold"),
}
