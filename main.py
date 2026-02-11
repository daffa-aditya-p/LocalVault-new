"""
LocalVault - Main Entry Point
Secure Multi-User Encrypted File Vault Application

Author: LocalVault Team
Version: 1.0.0
License: MIT
"""

import sys
import os
from PySide6.QtWidgets import QApplication, QStackedWidget, QMessageBox
from PySide6.QtCore import Qt
from PySide6.QtGui import QIcon

# Import modules
from database import DatabaseManager
from ui import LoginScreen, RegisterScreen, MainWindow
from utils import get_resource_path, get_app_info, log_error


class LocalVaultApp(QApplication):
    """Main application class."""
    
    def __init__(self, argv):
        super().__init__(argv)
        
        # Set application info
        app_info = get_app_info()
        self.setApplicationName(app_info['name'])
        self.setApplicationVersion(app_info['version'])
        self.setOrganizationName("LocalVault")
        
        # Set dark theme attribute
        self.setStyle("Fusion")
        
        # Initialize database
        self.db_manager = DatabaseManager()
        
        # Load stylesheet
        self.load_stylesheet()
        
        # Create main stacked widget (for screen switching)
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setWindowTitle("LocalVault - Secure Multi-User Vault")
        self.stacked_widget.setMinimumSize(900, 600)
        
        # Create screens
        self.login_screen = LoginScreen(self.db_manager)
        self.register_screen = RegisterScreen(self.db_manager)
        
        # Add screens to stack
        self.stacked_widget.addWidget(self.login_screen)
        self.stacked_widget.addWidget(self.register_screen)
        
        # Connect signals
        self.login_screen.login_successful.connect(self.on_login_success)
        self.login_screen.switch_to_register.connect(self.show_register)
        
        self.register_screen.switch_to_login.connect(self.show_login)
        
        # Show login screen
        self.stacked_widget.setCurrentWidget(self.login_screen)
        self.stacked_widget.show()
        
        # Store reference to main window
        self.main_window = None
        self.current_password = None
    
    def load_stylesheet(self):
        """Load QSS stylesheet."""
        try:
            qss_path = get_resource_path("ui/styles.qss")
            
            if os.path.exists(qss_path):
                with open(qss_path, "r", encoding="utf-8") as f:
                    stylesheet = f.read()
                    self.setStyleSheet(stylesheet)
            else:
                print("Warning: Stylesheet not found")
        except Exception as e:
            log_error(f"Failed to load stylesheet: {e}")
    
    def show_login(self):
        """Show login screen."""
        self.login_screen.clear_form()
        self.stacked_widget.setCurrentWidget(self.login_screen)
    
    def show_register(self):
        """Show register screen."""
        self.register_screen.clear_form()
        self.stacked_widget.setCurrentWidget(self.register_screen)
    
    def on_login_success(self, user_data: dict):
        """Handle successful login."""
        try:
            # Get password from login screen
            password = self.login_screen.password_input.text()
            
            # Close stacked widget
            self.stacked_widget.hide()
            
            # Create and show main window
            self.main_window = MainWindow(self.db_manager, user_data, password)
            self.main_window.show()
            
            # Connect close event to return to login
            self.main_window.destroyed.connect(self.on_main_window_closed)
            
            # Store password temporarily (cleared on logout)
            self.current_password = password
            
        except Exception as e:
            log_error(f"Error opening main window: {e}")
            QMessageBox.critical(
                None,
                "Error",
                f"❌ Gagal membuka aplikasi / Failed to open application\n\n{str(e)}"
            )
            self.show_login()
    
    def on_main_window_closed(self):
        """Handle main window close."""
        # Clear sensitive data
        self.current_password = None
        
        # Show login screen again
        self.stacked_widget.show()
        self.show_login()
        
        # Clear main window reference
        self.main_window = None


def main():
    """Main entry point."""
    try:
        # Enable high DPI scaling (compatible with PySide6 >= 6.5)
        try:
            QApplication.setHighDpiScaleFactorRoundingPolicy(
                Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
            )
        except AttributeError:
            pass  # Already default on newer Qt versions
        
        # Create application
        app = LocalVaultApp(sys.argv)
        
        # Show welcome message in console
        print("=" * 60)
        print("🔒 LocalVault - Secure Multi-User Encrypted Vault")
        print("=" * 60)
        print("Version: 1.0.0")
        print("Status: 100% Offline | End-to-End Encrypted")
        print("=" * 60)
        print()
        
        # Run application
        sys.exit(app.exec())
        
    except Exception as e:
        log_error(f"Fatal error: {e}")
        print(f"❌ Fatal Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
