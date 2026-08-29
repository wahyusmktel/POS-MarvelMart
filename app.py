"""
RedPOS Pro - Main Application Entry Point
Modern Cashier POS Desktop Application with Red & White Theme and Face ID.
"""

import sys
from ui.login_window import ModernLoginWindow

def main():
    try:
        app = ModernLoginWindow()
        app.mainloop()
    except KeyboardInterrupt:
        sys.exit(0)

if __name__ == "__main__":
    main()
