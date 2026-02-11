"""
LocalVault - Registration Screen
User registration with security validation.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QFrame, QMessageBox,
                               QScrollArea, QSizePolicy)
from PySide6.QtCore import Qt, Signal
from database import DatabaseManager
from crypto import CryptoManager
import os


class RegisterScreen(QWidget):
    """Modern registration screen for new users."""
    
    registration_successful = Signal(dict)  # Emits user data on successful registration
    switch_to_login = Signal()              # Signal to switch back to login
    
    def __init__(self, db_manager: DatabaseManager):
        super().__init__()
        self.db_manager = db_manager
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the registration UI."""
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
        main_layout.setContentsMargins(20, 20, 20, 20)

        # Container frame — responsive width
        container = QFrame()
        container.setObjectName("loginContainer")
        container.setMaximumWidth(520)
        container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)

        # Form layout with MANUAL spacing (no auto spacing)
        form = QVBoxLayout()
        form.setSpacing(0)
        form.setContentsMargins(36, 28, 36, 28)

        # Title
        title = QLabel("✨ Buat Akun Baru")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20pt; font-weight: 700;")
        form.addWidget(title)
        form.addSpacing(4)

        subtitle = QLabel("Daftar untuk membuat vault terenkripsi\nRegister to create your encrypted vault")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 9pt; color: #b0b0b0;")
        form.addWidget(subtitle)
        form.addSpacing(18)

        # --- Full name group ---
        fullname_label = QLabel("Nama Lengkap / Full Name: *")
        fullname_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(fullname_label)
        form.addSpacing(3)

        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Contoh: John Doe")
        form.addWidget(self.fullname_input)
        form.addSpacing(12)

        # --- Nickname group ---
        nickname_label = QLabel("Nickname / Username: *")
        nickname_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(nickname_label)
        form.addSpacing(3)

        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("Unik, untuk login / Unique, for login")
        form.addWidget(self.nickname_input)
        form.addSpacing(12)

        # --- Password group ---
        password_label = QLabel("Password: *")
        password_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(password_label)
        form.addSpacing(3)

        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Minimal 8 karakter / Min 8 characters")
        form.addWidget(self.password_input)
        form.addSpacing(12)

        # --- Confirm password group ---
        confirm_label = QLabel("Konfirmasi Password / Confirm: *")
        confirm_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(confirm_label)
        form.addSpacing(3)

        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Ketik ulang password / Re-type password")
        form.addWidget(self.confirm_input)
        form.addSpacing(12)

        # --- Favorite food group ---
        food_label = QLabel("Makanan Favorit / Favorite Food: *")
        food_label.setStyleSheet("font-size: 9pt; padding: 0; margin: 0;")
        form.addWidget(food_label)
        form.addSpacing(2)

        food_sublabel = QLabel("⚠️ Untuk pemulihan password / For password recovery")
        food_sublabel.setObjectName("infoLabel")
        food_sublabel.setStyleSheet("font-size: 8pt; color: #ffa726; padding: 0; margin: 0;")
        form.addWidget(food_sublabel)
        form.addSpacing(3)

        self.food_input = QLineEdit()
        self.food_input.setPlaceholderText("Contoh: Pizza, Rendang, etc.")
        form.addWidget(self.food_input)
        form.addSpacing(14)

        # Warning message
        warning = QLabel(
            "⚠️ PENTING: Ingat makanan favorit Anda!\n"
            "Ini satu-satunya cara untuk reset password"
        )
        warning.setObjectName("infoLabel")
        warning.setAlignment(Qt.AlignCenter)
        warning.setWordWrap(True)
        warning.setStyleSheet("background-color: #3a2400; padding: 8px; border-radius: 6px; color: #ffa726; font-size: 8pt;")
        form.addWidget(warning)
        form.addSpacing(10)

        # Error message label
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        form.addWidget(self.error_label)
        form.addSpacing(6)

        # Register button
        self.register_button = QPushButton("🔐 Daftar / Register")
        self.register_button.setObjectName("primaryButton")
        self.register_button.clicked.connect(self.register)
        form.addWidget(self.register_button)
        form.addSpacing(6)

        # Back to login button
        back_button = QPushButton("⬅️ Kembali ke Login / Back to Login")
        back_button.clicked.connect(self.switch_to_login.emit)
        form.addWidget(back_button)

        container.setLayout(form)
        main_layout.addWidget(container, alignment=Qt.AlignCenter)

        scroll_area.setWidget(scroll_content)
        root_layout.addWidget(scroll_area)
        self.setLayout(root_layout)
    
    def register(self):
        """Handle registration attempt."""
        full_name = self.fullname_input.text().strip()
        nickname = self.nickname_input.text().strip()
        password = self.password_input.text()
        confirm = self.confirm_input.text()
        favorite_food = self.food_input.text().strip()
        
        # Clear previous error
        self.error_label.clear()
        
        # Validation
        if not all([full_name, nickname, password, confirm, favorite_food]):
            self.error_label.setText("❌ Semua field harus diisi / All fields required")
            return
        
        if len(password) < 8:
            self.error_label.setText("❌ Password minimal 8 karakter / Min 8 characters")
            return
        
        if password != confirm:
            self.error_label.setText("❌ Password tidak cocok / Passwords don't match")
            return
        
        if len(nickname) < 3:
            self.error_label.setText("❌ Nickname minimal 3 karakter / Min 3 characters")
            return
        
        # Disable button during registration
        self.register_button.setEnabled(False)
        self.register_button.setText("⏳ Mendaftar / Registering...")
        
        # Hash password and recovery
        password_hash = CryptoManager.hash_password(password)
        recovery_hash = CryptoManager.hash_recovery(favorite_food)
        
        # Create user
        success, message, user_id = self.db_manager.create_user(
            full_name, nickname, password_hash, recovery_hash
        )
        
        if success:
            # Create user vault directory
            vault_dir = f"vaults/user_{user_id}"
            os.makedirs(vault_dir, exist_ok=True)
            
            # Show success message
            QMessageBox.information(
                self,
                "Sukses / Success",
                f"✅ Akun berhasil dibuat!\n✅ Account created successfully!\n\n"
                f"Nama: {full_name}\nNickname: {nickname}\n\n"
                f"Vault Anda siap digunakan / Your vault is ready to use"
            )
            
            # Emit user data and switch to login
            user_data = {
                'id': user_id,
                'full_name': full_name,
                'nickname': nickname
            }
            
            self.clear_form()
            self.switch_to_login.emit()
        else:
            self.error_label.setText(f"❌ {message}")
            self.register_button.setEnabled(True)
            self.register_button.setText("🔐 Daftar / Register")
    
    def clear_form(self):
        """Clear all input fields."""
        self.fullname_input.clear()
        self.nickname_input.clear()
        self.password_input.clear()
        self.confirm_input.clear()
        self.food_input.clear()
        self.error_label.clear()
        self.register_button.setEnabled(True)
        self.register_button.setText("🔐 Daftar / Register")
