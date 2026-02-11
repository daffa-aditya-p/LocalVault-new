"""
LocalVault - Vault View
Modern grid-based file card view with thumbnails.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QPushButton, QFrame, QScrollArea, QGridLayout,
                               QMenu, QMessageBox, QFileDialog, QLineEdit)
from PySide6.QtCore import Qt, Signal, QSize, QTimer
from PySide6.QtGui import QPixmap, QIcon, QCursor, QFont
from vault import VaultManager
from datetime import datetime
import os


class FileCard(QFrame):
    """A card widget representing a single file in the vault."""
    
    export_requested = Signal(int)  # file_id
    delete_requested = Signal(int)  # file_id
    
    def __init__(self, file_info: dict, parent=None):
        super().__init__(parent)
        self.file_info = file_info
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the file card UI."""
        self.setObjectName("vaultCard")
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(200, 240)
        
        layout = QVBoxLayout()
        layout.setSpacing(10)
        layout.setContentsMargins(15, 15, 15, 15)
        
        # File icon/thumbnail
        icon_label = QLabel()
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setFixedSize(170, 120)
        icon_label.setStyleSheet("background-color: #1a1a1a; border-radius: 8px;")
        
        # Set icon based on file type
        file_type = self.file_info['file_type'].lower()
        icon_text = self.get_file_icon(file_type)
        
        icon_display = QLabel(icon_text)
        icon_display.setAlignment(Qt.AlignCenter)
        icon_display.setStyleSheet("font-size: 48pt; background: transparent;")
        
        icon_layout = QVBoxLayout()
        icon_layout.addWidget(icon_display)
        icon_label.setLayout(icon_layout)
        
        layout.addWidget(icon_label)
        
        # File name
        name = self.file_info['original_name']
        if len(name) > 25:
            name = name[:22] + "..."
        
        name_label = QLabel(name)
        name_label.setAlignment(Qt.AlignCenter)
        name_label.setWordWrap(True)
        name_label.setStyleSheet("font-weight: 600; color: #ffffff;")
        layout.addWidget(name_label)
        
        # File size
        size_str = self.format_size(self.file_info['size'])
        size_label = QLabel(size_str)
        size_label.setAlignment(Qt.AlignCenter)
        size_label.setStyleSheet("font-size: 9pt; color: #b0b0b0;")
        layout.addWidget(size_label)
        
        # Date
        date_str = self.format_date(self.file_info['created_at'])
        date_label = QLabel(date_str)
        date_label.setAlignment(Qt.AlignCenter)
        date_label.setStyleSheet("font-size: 8pt; color: #808080;")
        layout.addWidget(date_label)
        
        layout.addStretch()
        self.setLayout(layout)
    
    def get_file_icon(self, file_type: str) -> str:
        """Get emoji icon for file type."""
        icons = {
            '.pdf': '📄',
            '.doc': '📝', '.docx': '📝',
            '.xls': '📊', '.xlsx': '📊',
            '.ppt': '📊', '.pptx': '📊',
            '.txt': '📃',
            '.jpg': '🖼️', '.jpeg': '🖼️', '.png': '🖼️', '.gif': '🖼️',
            '.mp4': '🎬', '.avi': '🎬', '.mkv': '🎬',
            '.mp3': '🎵', '.wav': '🎵', '.flac': '🎵',
            '.zip': '📦', '.rar': '📦', '.7z': '📦',
            '.py': '🐍', '.java': '☕', '.cpp': '⚙️', '.js': '📜',
        }
        return icons.get(file_type, '📄')
    
    def format_size(self, size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def format_date(self, date_str: str) -> str:
        """Format date string."""
        try:
            dt = datetime.fromisoformat(date_str.replace(' ', 'T') if ' ' in date_str else date_str)
            return dt.strftime("%d %b %Y")
        except:
            return date_str[:10]
    
    def mousePressEvent(self, event):
        """Handle mouse press for context menu."""
        if event.button() == Qt.RightButton:
            self.show_context_menu(event.globalPos())
        else:
            super().mousePressEvent(event)
    
    def show_context_menu(self, pos):
        """Show context menu for file actions."""
        menu = QMenu(self)
        
        export_action = menu.addAction("📤 Export / Ekspor")
        delete_action = menu.addAction("🗑️ Delete / Hapus")
        
        action = menu.exec(pos)
        
        if action == export_action:
            self.export_requested.emit(self.file_info['id'])
        elif action == delete_action:
            self.delete_requested.emit(self.file_info['id'])


class VaultView(QWidget):
    """Main vault view with file grid."""
    
    def __init__(self, vault_manager: VaultManager):
        super().__init__()
        self.vault_manager = vault_manager
        self.file_cards = []
        self.setup_ui()
        self.refresh_files()
        
    def setup_ui(self):
        """Setup the vault view UI."""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header with search and actions
        header_layout = QHBoxLayout()
        
        # Search bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("🔍 Cari file / Search files...")
        self.search_input.textChanged.connect(self.search_files)
        self.search_input.setFixedWidth(300)
        header_layout.addWidget(self.search_input)
        
        header_layout.addStretch()
        
        # Add file button
        add_file_btn = QPushButton("📄 + Tambah File / Add File")
        add_file_btn.setObjectName("successButton")
        add_file_btn.clicked.connect(self.add_file)
        header_layout.addWidget(add_file_btn)
        
        # Add folder button
        add_folder_btn = QPushButton("📁 + Tambah Folder / Add Folder")
        add_folder_btn.setObjectName("primaryButton")
        add_folder_btn.clicked.connect(self.add_folder)
        header_layout.addWidget(add_folder_btn)
        
        # Refresh button
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.clicked.connect(self.refresh_files)
        header_layout.addWidget(refresh_btn)
        
        layout.addLayout(header_layout)
        
        # Stats panel
        stats_frame = QFrame()
        stats_frame.setObjectName("statsPanel")
        stats_layout = QHBoxLayout()
        stats_layout.setContentsMargins(15, 10, 15, 10)
        
        self.file_count_label = QLabel("📦 0 files")
        self.file_count_label.setStyleSheet("font-weight: 600; font-size: 11pt;")
        stats_layout.addWidget(self.file_count_label)
        
        stats_layout.addSpacing(20)
        
        self.total_size_label = QLabel("💾 0 B")
        self.total_size_label.setStyleSheet("font-weight: 600; font-size: 11pt;")
        stats_layout.addWidget(self.total_size_label)
        
        stats_layout.addStretch()
        
        stats_frame.setLayout(stats_layout)
        layout.addWidget(stats_frame)
        
        # Scroll area for file cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        
        # Container for grid
        self.grid_container = QWidget()
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(15)
        self.grid_layout.setAlignment(Qt.AlignTop | Qt.AlignLeft)
        self.grid_container.setLayout(self.grid_layout)
        
        scroll.setWidget(self.grid_container)
        layout.addWidget(scroll)
        
        # Empty state label
        self.empty_label = QLabel(
            "📭\n\nVault Kosong / Vault Empty\n\n"
            "Tambahkan file atau folder untuk memulai\n"
            "Add files or folders to get started"
        )
        self.empty_label.setAlignment(Qt.AlignCenter)
        self.empty_label.setStyleSheet("font-size: 12pt; color: #808080;")
        self.empty_label.hide()
        
        layout.addWidget(self.empty_label)
        
        self.setLayout(layout)
    
    def refresh_files(self):
        """Refresh the file grid."""
        # Clear existing cards
        for card in self.file_cards:
            card.deleteLater()
        self.file_cards.clear()
        
        # Get files from vault
        files = self.vault_manager.get_files()
        
        if not files:
            self.empty_label.show()
            self.grid_container.hide()
        else:
            self.empty_label.hide()
            self.grid_container.show()
            
            # Create cards
            columns = 4
            for i, file_info in enumerate(files):
                card = FileCard(file_info)
                card.export_requested.connect(self.export_file)
                card.delete_requested.connect(self.delete_file)
                
                row = i // columns
                col = i % columns
                self.grid_layout.addWidget(card, row, col)
                self.file_cards.append(card)
        
        # Update stats
        self.update_stats()
    
    def update_stats(self):
        """Update statistics display."""
        stats = self.vault_manager.get_stats()
        
        file_count = stats['file_count']
        total_size = stats['total_size']
        
        self.file_count_label.setText(f"📦 {file_count} file{'s' if file_count != 1 else ''}")
        
        # Format size
        size_str = self.format_size(total_size)
        self.total_size_label.setText(f"💾 {size_str}")
    
    def format_size(self, size: int) -> str:
        """Format file size."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"
    
    def add_file(self):
        """Add file to vault."""
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Pilih File / Select Files",
            "",
            "All Files (*.*)"
        )
        
        if files:
            success_count = 0
            failed_count = 0
            
            for file_path in files:
                success, message = self.vault_manager.add_file(file_path)
                if success:
                    success_count += 1
                else:
                    failed_count += 1
            
            if success_count > 0:
                QMessageBox.information(
                    self,
                    "Sukses / Success",
                    f"✅ {success_count} file(s) ditambahkan / added\n"
                    f"{'❌ ' + str(failed_count) + ' file(s) gagal / failed' if failed_count > 0 else ''}"
                )
                self.refresh_files()
    
    def add_folder(self):
        """Add folder to vault."""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Pilih Folder / Select Folder"
        )
        
        if folder:
            # Show processing message
            QMessageBox.information(
                self,
                "Processing",
                "Menambahkan folder... Harap tunggu\n"
                "Adding folder... Please wait"
            )
            
            success, message, added, failed = self.vault_manager.add_folder(folder)
            
            if success:
                QMessageBox.information(
                    self,
                    "Sukses / Success",
                    f"✅ {message}\n\n"
                    f"File ditambahkan / Files added: {added}\n"
                    f"{'File gagal / Files failed: ' + str(failed) if failed > 0 else ''}"
                )
                self.refresh_files()
            else:
                QMessageBox.warning(
                    self,
                    "Error",
                    f"❌ {message}"
                )
    
    def export_file(self, file_id: int):
        """Export file from vault."""
        output_dir = QFileDialog.getExistingDirectory(
            self,
            "Pilih Folder Tujuan / Select Destination Folder"
        )
        
        if output_dir:
            success, message = self.vault_manager.export_file(file_id, output_dir)
            
            if success:
                QMessageBox.information(
                    self,
                    "Sukses / Success",
                    f"✅ {message}"
                )
            else:
                QMessageBox.warning(
                    self,
                    "Error",
                    f"❌ {message}"
                )
    
    def delete_file(self, file_id: int):
        """Delete file from vault."""
        reply = QMessageBox.question(
            self,
            "Konfirmasi / Confirm",
            "⚠️ Yakin ingin menghapus file ini?\n"
            "⚠️ Are you sure you want to delete this file?\n\n"
            "File akan dihapus permanen / File will be deleted permanently",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            success, message = self.vault_manager.delete_file(file_id)
            
            if success:
                QMessageBox.information(
                    self,
                    "Sukses / Success",
                    f"✅ {message}"
                )
                self.refresh_files()
            else:
                QMessageBox.warning(
                    self,
                    "Error",
                    f"❌ {message}"
                )
    
    def search_files(self):
        """Search and filter files."""
        query = self.search_input.text().strip()
        
        if not query:
            self.refresh_files()
            return
        
        # Clear existing cards
        for card in self.file_cards:
            card.deleteLater()
        self.file_cards.clear()
        
        # Search files
        files = self.vault_manager.search_files(query)
        
        if not files:
            self.empty_label.setText(
                f"🔍\n\nTidak ditemukan / No results\n\n"
                f"Tidak ada file yang cocok dengan '{query}'\n"
                f"No files match '{query}'"
            )
            self.empty_label.show()
            self.grid_container.hide()
        else:
            self.empty_label.hide()
            self.grid_container.show()
            
            # Create cards for search results
            columns = 4
            for i, file_info in enumerate(files):
                card = FileCard(file_info)
                card.export_requested.connect(self.export_file)
                card.delete_requested.connect(self.delete_file)
                
                row = i // columns
                col = i % columns
                self.grid_layout.addWidget(card, row, col)
                self.file_cards.append(card)
