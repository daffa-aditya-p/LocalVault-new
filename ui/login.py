"""
LocalVault - Login Screen
Modern, secure login interface with password recovery.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QFrame, QMessageBox,
                               QDialog, QDialogButtonBox, QScrollArea, QSizePolicy)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont
from database import DatabaseManager
from crypto import CryptoManager


class PasswordRecoveryDialog(QDialog):
    """Dialog for password recovery using favorite food."""
    
    def __init__(self, db_manager: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user_id = None
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the recovery dialog UI."""
        self.setWindowTitle("Password Recovery / Pemulihan Password")
        self.setMinimumSize(450, 350)
        self.setModal(True)
        
        layout = QVBoxLayout()
        layout.setSpacing(8)
        layout.setContentsMargins(30, 25, 30, 25)
        
        # Title
        title = QLabel("🔑 Pemulihan Password / Password Recovery")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Instructions
        instructions = QLabel(
            "Masukkan nickname dan makanan favorit Anda\n"
            "Enter your nickname and favorite food"
        )
        instructions.setObjectName("infoLabel")
        instructions.setAlignment(Qt.AlignCenter)
        instructions.setWordWrap(True)
        layout.addWidget(instructions)
        
        layout.addSpacing(10)
        
        # Nickname input
        nickname_label = QLabel("Nickname / Username:")
        layout.addWidget(nickname_label)
        
        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("Masukkan nickname / Enter nickname")
        layout.addWidget(self.nickname_input)
        
        # Favorite food input
        food_label = QLabel("Makanan Favorit / Favorite Food:")
        layout.addWidget(food_label)
        
        self.food_input = QLineEdit()
        self.food_input.setPlaceholderText("Masukkan makanan favorit / Enter favorite food")
        layout.addWidget(self.food_input)
        
        # New password input
        password_label = QLabel("Password Baru / New Password:")
        layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Min 8 karakter / Min 8 characters")
        layout.addWidget(self.password_input)
        
        # Error label
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        layout.addWidget(self.error_label)
        
        layout.addStretch()
        
        # Buttons
        button_box = QDialogButtonBox(
            QDialogButtonBox.Ok | QDialogButtonBox.Cancel
        )
        button_box.button(QDialogButtonBox.Ok).setText("Reset Password")
        button_box.button(QDialogButtonBox.Cancel).setText("Batal / Cancel")
        button_box.accepted.connect(self.recover_password)
        button_box.rejected.connect(self.reject)
        layout.addWidget(button_box)
        
        self.setLayout(layout)
    
    def recover_password(self):
        """Handle password recovery."""
        nickname = self.nickname_input.text().strip()
        favorite_food = self.food_input.text().strip()
        new_password = self.password_input.text()
        
        # Validation
        if not nickname or not favorite_food or not new_password:
            self.error_label.setText("❌ Semua field harus diisi / All fields required")
            return
        
        if len(new_password) < 8:
            self.error_label.setText("❌ Password minimal 8 karakter / Min 8 characters")
            return
        
        # Hash the favorite food and verify
        success, message, user_id = self.db_manager.verify_recovery(nickname, favorite_food)
        
        if not success:
            self.error_label.setText(f"❌ {message}")
            return
        
        # Update password
        new_password_hash = CryptoManager.hash_password(new_password)
        success, message = self.db_manager.update_password(user_id, new_password_hash)
        
        if success:
            QMessageBox.information(
                self,
                "Sukses / Success",
                "✅ Password berhasil direset!\n✅ Password reset successful!"
            )
            self.accept()
        else:
            self.error_label.setText(f"❌ {message}")


class LoginScreen(QWidget):
    """Modern login screen with recovery option."""
    
    login_successful = Signal(dict)  # Emits user data on successful login
    switch_to_register = Signal()   # Signal to switch to registration
    
    def __init__(self, db_manager: DatabaseManager):
        super().__init__()
        self.db_manager = db_manager
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the login UI."""
        # Root layout — no margins, scroll area fills entire widget
        root_layout = QVBoxLayout()
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # Scroll area ensures content is accessible at ANY window size
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)

        # Scroll content widget
        scroll_content = QWidget()
        main_layout = QVBoxLayout(scroll_content)
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setContentsMargins(20, 30, 20, 30)

        # Container frame — responsive width
        container = QFrame()
        container.setObjectName("loginContainer")
        container.setMaximumWidth(480)
        container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        # Form layout with MANUAL spacing (no auto spacing between all widgets)
        form = QVBoxLayout()
        form.setSpacing(0)
        form.setContentsMargins(40, 35, 40, 35)

        # Logo / Title
        title = QLabel("🔒 LocalVault")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 22pt; font-weight: 700;")
        form.addWidget(title)
        form.addSpacing(4)

        subtitle = QLabel("Vault Terenkripsi Multi-User\nSecure Multi-User Vault")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 9pt; color: #b0b0b0;")
        form.addWidget(subtitle)
        form.addSpacing(24)

        # --- Nickname group (label tightly above input) ---
        nickname_label = QLabel("Nickname / Username:")
        nickname_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(nickname_label)
        form.addSpacing(4)

        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("Masukkan nickname / Enter nickname")
        self.nickname_input.returnPressed.connect(self.login)
        form.addWidget(self.nickname_input)
        form.addSpacing(16)

        # --- Password group (label tightly above input) ---
        password_label = QLabel("Password:")
        password_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(password_label)
        form.addSpacing(4)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Masukkan password / Enter password")
        self.password_input.returnPressed.connect(self.login)
        form.addWidget(self.password_input)
        form.addSpacing(16)

        # Error message label
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        form.addWidget(self.error_label)
        form.addSpacing(6)

        # Login button
        self.login_button = QPushButton("🔓 Masuk / Login")
        self.login_button.setObjectName("primaryButton")
        self.login_button.clicked.connect(self.login)
        form.addWidget(self.login_button)
        form.addSpacing(8)

        # Forgot password link
        forgot_button = QPushButton("Lupa Password? / Forgot Password?")
        forgot_button.setObjectName("iconButton")
        forgot_button.setCursor(Qt.PointingHandCursor)
        forgot_button.clicked.connect(self.show_recovery_dialog)
        form.addWidget(forgot_button)
        form.addSpacing(10)

        # Separator
        separator_layout = QHBoxLayout()
        line1 = QFrame()
        line1.setFrameShape(QFrame.HLine)
        line1.setStyleSheet("background-color: #3a3a3a;")
        separator_layout.addWidget(line1)

        or_label = QLabel("atau / or")
        or_label.setAlignment(Qt.AlignCenter)
        or_label.setStyleSheet("color: #808080; padding: 0;")
        separator_layout.addWidget(or_label)

        line2 = QFrame()
        line2.setFrameShape(QFrame.HLine)
        line2.setStyleSheet("background-color: #3a3a3a;")
        separator_layout.addWidget(line2)

        form.addLayout(separator_layout)
        form.addSpacing(10)

        # Register button
        register_button = QPushButton("✨ Buat Akun Baru / Create Account")
        register_button.clicked.connect(self.switch_to_register.emit)
        form.addWidget(register_button)
        form.addSpacing(12)

        # Footer info
        footer = QLabel("🔐 100% Offline | 🔒 End-to-End Encrypted")
        footer.setObjectName("infoLabel")
        footer.setAlignment(Qt.AlignCenter)
        form.addWidget(footer)

        container.setLayout(form)
        main_layout.addWidget(container, alignment=Qt.AlignCenter)

        scroll_area.setWidget(scroll_content)
        root_layout.addWidget(scroll_area)
        self.setLayout(root_layout)
    
    def login(self):
        """Handle login attempt."""
        nickname = self.nickname_input.text().strip()
        password = self.password_input.text()
        
        # Clear previous error
        self.error_label.clear()
        
        # Validation
        if not nickname or not password:
            self.error_label.setText("❌ Nickname dan password harus diisi\n❌ Nickname and password required")
            return
        
        # Disable button during login
        self.login_button.setEnabled(False)
        self.login_button.setText("⏳ Memverifikasi / Verifying...")
        
        # Authenticate with plain password (hashing done in db_manager)
        success, message, user_data = self.db_manager.authenticate_user(nickname, password)
        
        if success:
            self.error_label.setObjectName("successLabel")
            self.error_label.setText("✅ Login berhasil! / Login successful!")
            self.login_successful.emit(user_data)
        else:
            self.error_label.setObjectName("errorLabel")
            self.error_label.setText(f"❌ {message}")
            self.login_button.setEnabled(True)
            self.login_button.setText("🔓 Masuk / Login")
    
    def show_recovery_dialog(self):
        """Show password recovery dialog."""
        dialog = PasswordRecoveryDialog(self.db_manager, self)
        dialog.exec()
    
    def clear_form(self):
        """Clear all input fields."""
        self.nickname_input.clear()
        self.password_input.clear()
        self.error_label.clear()
        self.login_button.setEnabled(True)
        self.login_button.setText("🔓 Masuk / Login")
