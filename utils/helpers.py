"""
LocalVault - Utility Helper Functions
Common utility functions used throughout the application.
"""

import os
import sys
from datetime import datetime
from typing import Optional


def get_resource_path(relative_path: str) -> str:
    """
    Get absolute path to resource, works for dev and for PyInstaller.
    
    Args:
        relative_path: Relative path to resource
        
    Returns:
        Absolute path to resource
    """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    
    return os.path.join(base_path, relative_path)


def format_file_size(size: int) -> str:
    """
    Format file size in human-readable format.
    
    Args:
        size: Size in bytes
        
    Returns:
        Formatted size string
    """
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.2f} {unit}"
        size /= 1024.0
    return f"{size:.2f} PB"


def format_datetime(dt_string: str) -> str:
    """
    Format datetime string to readable format.
    
    Args:
        dt_string: ISO format datetime string
        
    Returns:
        Formatted datetime string
    """
    try:
        if ' ' in dt_string:
            dt = datetime.strptime(dt_string, "%Y-%m-%d %H:%M:%S")
        else:
            dt = datetime.fromisoformat(dt_string)
        return dt.strftime("%d %b %Y, %H:%M")
    except Exception:
        return dt_string


def validate_password_strength(password: str) -> tuple[bool, str]:
    """
    Validate password strength.
    
    Args:
        password: Password to validate
        
    Returns:
        (is_valid: bool, message: str)
    """
    if len(password) < 8:
        return False, "Password minimal 8 karakter / Min 8 characters"
    
    if len(password) > 128:
        return False, "Password terlalu panjang / Too long"
    
    has_digit = any(c.isdigit() for c in password)
    has_alpha = any(c.isalpha() for c in password)
    
    if not (has_digit and has_alpha):
        return False, "Password harus mengandung huruf dan angka / Must contain letters and numbers"
    
    return True, "Password kuat / Strong password"


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename by removing invalid characters.
    
    Args:
        filename: Original filename
        
    Returns:
        Sanitized filename
    """
    # Remove invalid characters
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    
    # Limit length
    max_length = 255
    if len(filename) > max_length:
        name, ext = os.path.splitext(filename)
        name = name[:max_length - len(ext)]
        filename = name + ext
    
    return filename


def get_file_type_category(file_extension: str) -> str:
    """
    Get file type category from extension.
    
    Args:
        file_extension: File extension (e.g., '.pdf')
        
    Returns:
        Category name
    """
    ext = file_extension.lower()
    
    categories = {
        'document': ['.pdf', '.doc', '.docx', '.txt', '.rtf', '.odt'],
        'spreadsheet': ['.xls', '.xlsx', '.csv', '.ods'],
        'presentation': ['.ppt', '.pptx', '.odp'],
        'image': ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.svg', '.ico'],
        'video': ['.mp4', '.avi', '.mkv', '.mov', '.wmv', '.flv'],
        'audio': ['.mp3', '.wav', '.flac', '.aac', '.ogg', '.m4a'],
        'archive': ['.zip', '.rar', '.7z', '.tar', '.gz'],
        'code': ['.py', '.java', '.cpp', '.c', '.js', '.html', '.css', '.php'],
    }
    
    for category, extensions in categories.items():
        if ext in extensions:
            return category
    
    return 'other'


def ensure_directory(directory: str) -> bool:
    """
    Ensure directory exists, create if it doesn't.
    
    Args:
        directory: Directory path
        
    Returns:
        True if successful
    """
    try:
        os.makedirs(directory, exist_ok=True)
        return True
    except Exception as e:
        print(f"Error creating directory: {e}")
        return False


def get_app_version() -> str:
    """Get application version."""
    return "1.0.0"


def get_app_info() -> dict:
    """Get application information."""
    return {
        'name': 'LocalVault',
        'version': get_app_version(),
        'description': 'Secure Multi-User Encrypted Vault',
        'author': 'LocalVault Team',
        'license': 'MIT',
    }


def log_error(error_message: str, context: Optional[str] = None):
    """
    Log error to console and optionally to file.
    
    Args:
        error_message: Error message
        context: Optional context information
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_msg = f"[{timestamp}] ERROR: {error_message}"
    
    if context:
        log_msg += f" | Context: {context}"
    
    print(log_msg, file=sys.stderr)
    
    # Optionally write to log file
    try:
        with open("localvault_errors.log", "a", encoding="utf-8") as f:
            f.write(log_msg + "\n")
    except Exception:
        pass


def is_low_spec_system() -> bool:
    """
    Check if running on low-spec system.
    
    Returns:
        True if low-spec detected
    """
    try:
        import psutil
        
        # Check RAM
        ram_gb = psutil.virtual_memory().total / (1024 ** 3)
        
        # Check CPU count
        cpu_count = psutil.cpu_count()
        
        # Low spec: < 4GB RAM or < 2 CPU cores
        return ram_gb < 4 or cpu_count < 2
    except ImportError:
        # If psutil not available, assume not low-spec
        return False
    except Exception:
        return False


def optimize_for_low_spec():
    """Apply optimizations for low-spec systems."""
    # Disable certain animations or features
    # This can be implemented based on specific needs
    pass
