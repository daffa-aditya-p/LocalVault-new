"""
LocalVault - Main Window
Main application window with sidebar navigation and vault view.
"""

from PySide6.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QLabel, QPushButton, QFrame, QStackedWidget,
                               QMessageBox)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont
from database import DatabaseManager
from vault import VaultManager
from .vault_view import VaultView


class MainWindow(QMainWindow):
    """Main application window."""
    
    def __init__(self, db_manager: DatabaseManager, user_data: dict, password: str):
        super().__init__()
        self.db_manager = db_manager
        self.user_data = user_data
        self.password = password
        
        # Create vault manager
        self.vault_manager = VaultManager(db_manager, user_data['id'], password)
        
        self.setup_ui()
        self.start_auto_lock_timer()
        
    def setup_ui(self):
        """Setup the main window UI."""
        self.setWindowTitle("LocalVault - Secure Multi-User Vault")
        self.setMinimumSize(1200, 700)
        
        # Central widget
        central = QWidget()
        main_layout = QHBoxLayout()
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)
        
        # Sidebar
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Main content area
        content_area = self.create_content_area()
        main_layout.addWidget(content_area)
        
        central.setLayout(main_layout)
        self.setCentralWidget(central)
    
    def create_sidebar(self) -> QFrame:
        """Create the sidebar navigation."""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(250)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Logo/Title
        logo = QLabel("🔒")
        logo.setStyleSheet("font-size: 36pt;")
        logo.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo)
        
        title = QLabel("LocalVault")
        title.setStyleSheet("font-size: 18pt; font-weight: 700; color: #0d7377;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # User info
        user_frame = QFrame()
        user_frame.setObjectName("statsPanel")
        user_layout = QVBoxLayout()
        user_layout.setContentsMargins(15, 15, 15, 15)
        
        name_label = QLabel(f"👤 {self.user_data['full_name']}")
        name_label.setStyleSheet("font-weight: 600; font-size: 11pt;")
        name_label.setWordWrap(True)
        user_layout.addWidget(name_label)
        
        nickname_label = QLabel(f"@{self.user_data['nickname']}")
        nickname_label.setStyleSheet("color: #b0b0b0; font-size: 9pt;")
        user_layout.addWidget(nickname_label)
        
        user_frame.setLayout(user_layout)
        layout.addWidget(user_frame)
        
        layout.addSpacing(10)
        
        # Navigation buttons
        vault_btn = QPushButton("📁 My Vault / Vault Saya")
        vault_btn.setObjectName("primaryButton")
        vault_btn.clicked.connect(self.show_vault_view)
        layout.addWidget(vault_btn)
        
        stats_btn = QPushButton("📊 Statistics / Statistik")
        stats_btn.clicked.connect(self.show_statistics)
        layout.addWidget(stats_btn)
        
        layout.addSpacing(20)
        
        # Settings section
        settings_label = QLabel("⚙️ Pengaturan / Settings")
        settings_label.setStyleSheet("color: #808080; font-size: 9pt; font-weight: 600;")
        layout.addWidget(settings_label)
        
        change_pwd_btn = QPushButton("🔑 Ganti Password / Change Password")
        change_pwd_btn.clicked.connect(self.change_password)
        layout.addWidget(change_pwd_btn)
        
        layout.addStretch()
        
        # Logout button
        logout_btn = QPushButton("🚪 Keluar / Logout")
        logout_btn.setObjectName("dangerButton")
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        # Version info
        version_label = QLabel("v1.0.0 | 100% Offline")
        version_label.setStyleSheet("color: #606060; font-size: 8pt;")
        version_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(version_label)
        
        sidebar.setLayout(layout)
        return sidebar
    
    def create_content_area(self) -> QWidget:
        """Create the main content area."""
        container = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Header bar
        header = QFrame()
        header.setObjectName("headerBar")
        header.setFixedHeight(60)
        
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(30, 10, 30, 10)
        
        self.header_title = QLabel("📁 My Vault / Vault Saya")
        self.header_title.setStyleSheet("font-size: 16pt; font-weight: 600;")
        header_layout.addWidget(self.header_title)
        
        header_layout.addStretch()
        
        # Auto-lock indicator
        self.lock_indicator = QLabel("🔓 Active")
        self.lock_indicator.setStyleSheet("color: #4ecca3; font-size: 9pt;")
        header_layout.addWidget(self.lock_indicator)
        
        header.setLayout(header_layout)
        layout.addWidget(header)
        
        # Stacked widget for different views
        self.stacked_widget = QStackedWidget()
        
        # Add vault view
        self.vault_view = VaultView(self.vault_manager)
        self.stacked_widget.addWidget(self.vault_view)
        
        # Add statistics view
        stats_view = self.create_statistics_view()
        self.stacked_widget.addWidget(stats_view)
        
        layout.addWidget(self.stacked_widget)
        
        container.setLayout(layout)
        return container
    
    def create_statistics_view(self) -> QWidget:
        """Create the statistics view."""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Title
        title = QLabel("📊 Statistik Vault / Vault Statistics")
        title.setStyleSheet("font-size: 18pt; font-weight: 700;")
        layout.addWidget(title)
        
        # Get stats
        stats = self.vault_manager.get_stats()
        
        # Stats cards
        cards_layout = QHBoxLayout()
        cards_layout.setSpacing(20)
        
        # Files count card
        files_card = self.create_stat_card(
            "📦",
            str(stats['file_count']),
            "Total Files / Total File"
        )
        cards_layout.addWidget(files_card)
        
        # Total size card
        size_str = self.format_size(stats['total_size'])
        size_card = self.create_stat_card(
            "💾",
            size_str,
            "Storage Used / Penyimpanan Terpakai"
        )
        cards_layout.addWidget(size_card)
        
        # Actions card
        actions_card = self.create_stat_card(
            "⚡",
            str(stats['action_count']),
            "Total Actions / Total Aksi"
        )
        cards_layout.addWidget(actions_card)
        
        layout.addLayout(cards_layout)
        
        # User info
        info_frame = QFrame()
        info_frame.setObjectName("statsPanel")
        info_layout = QVBoxLayout()
        info_layout.setContentsMargins(20, 20, 20, 20)
        info_layout.setSpacing(10)
        
        info_title = QLabel("👤 Informasi Akun / Account Information")
        info_title.setStyleSheet("font-weight: 700; font-size: 12pt;")
        info_layout.addWidget(info_title)
        
        info_layout.addSpacing(10)
        
        info_layout.addWidget(QLabel(f"<b>Nama Lengkap / Full Name:</b> {self.user_data['full_name']}"))
        info_layout.addWidget(QLabel(f"<b>Nickname:</b> @{self.user_data['nickname']}"))
        info_layout.addWidget(QLabel(f"<b>User ID:</b> {self.user_data['id']}"))
        
        if 'created_at' in self.user_data:
            info_layout.addWidget(QLabel(f"<b>Bergabung / Joined:</b> {self.user_data['created_at'][:10]}"))
        
        info_frame.setLayout(info_layout)
        layout.addWidget(info_frame)
        
        layout.addStretch()
        
        widget.setLayout(layout)
        return widget
    
    def create_stat_card(self, icon: str, value: str, label: str) -> QFrame:
        """Create a statistics card."""
        card = QFrame()
        card.setObjectName("statsPanel")
        card.setFixedHeight(150)
        
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(10)
        
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 36pt;")
        icon_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(icon_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet("font-size: 24pt; font-weight: 700; color: #0d7377;")
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        
        text_label = QLabel(label)
        text_label.setStyleSheet("font-size: 9pt; color: #b0b0b0;")
        text_label.setAlignment(Qt.AlignCenter)
        text_label.setWordWrap(True)
        layout.addWidget(text_label)
        
        card.setLayout(layout)
        return card
    
    def format_size(self, size: int) -> str:
        """Format file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def show_vault_view(self):
        """Show the vault view."""
        self.header_title.setText("📁 My Vault / Vault Saya")
        self.stacked_widget.setCurrentIndex(0)
        self.vault_view.refresh_files()
    
    def show_statistics(self):
        """Show the statistics view."""
        self.header_title.setText("📊 Statistics / Statistik")
        
        # Recreate stats view with updated data
        old_stats_view = self.stacked_widget.widget(1)
        new_stats_view = self.create_statistics_view()
        self.stacked_widget.removeWidget(old_stats_view)
        old_stats_view.deleteLater()
        self.stacked_widget.insertWidget(1, new_stats_view)
        
        self.stacked_widget.setCurrentIndex(1)
    
    def change_password(self):
        """Change user password (placeholder)."""
        QMessageBox.information(
            self,
            "Info",
            "🔑 Fitur ganti password akan datang!\n"
            "🔑 Change password feature coming soon!\n\n"
            "Gunakan password recovery jika lupa password\n"
            "Use password recovery if you forgot your password"
        )
    
    def logout(self):
        """Logout and return to login screen."""
        reply = QMessageBox.question(
            self,
            "Konfirmasi / Confirm",
            "🚪 Yakin ingin keluar?\n"
            "🚪 Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.close()
    
    def start_auto_lock_timer(self):
        """Start auto-lock timer (30 minutes of inactivity)."""
        self.auto_lock_timer = QTimer()
        self.auto_lock_timer.timeout.connect(self.auto_lock)
        self.auto_lock_timer.start(1800000)  # 30 minutes
        
        # Reset timer on any activity
        self.installEventFilter(self)
    
    def eventFilter(self, obj, event):
        """Reset auto-lock timer on user activity."""
        if event.type() in [1, 2, 3]:  # Mouse/Key events
            self.auto_lock_timer.start(1800000)
        return super().eventFilter(obj, event)
    
    def auto_lock(self):
        """Auto-lock the vault."""
        QMessageBox.information(
            self,
            "Auto-Lock",
            "🔒 Vault dikunci otomatis karena tidak ada aktivitas\n"
            "🔒 Vault locked automatically due to inactivity"
        )
        self.close()
    
    def closeEvent(self, event):
        """Handle window close event."""
        # Clear sensitive data
        self.password = None
        event.accept()
