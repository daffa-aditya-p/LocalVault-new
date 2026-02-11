"""
LocalVault - Database Manager Module
Handles all SQLite database operations for users, vault files, and audit logs.
"""

import sqlite3
import hashlib
import os
from datetime import datetime
from typing import Optional, List, Dict, Tuple


class DatabaseManager:
    """Manages SQLite database operations for LocalVault."""
    
    def __init__(self, db_path: str = "localvault.db"):
        """
        Initialize database manager.
        
        Args:
            db_path: Path to SQLite database file
        """
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Create and return a database connection."""
        conn = sqlite3.connect(self.db_path, timeout=10.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row  # Enable column access by name
        # Enable WAL mode for better concurrency
        conn.execute("PRAGMA journal_mode=WAL")
        return conn
    
    def init_database(self):
        """Initialize database with required tables."""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Create users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                nickname TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                recovery_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # Create vault_files table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS vault_files (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                original_name TEXT NOT NULL,
                encrypted_path TEXT NOT NULL,
                size INTEGER NOT NULL,
                file_type TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Create audit_logs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)
        
        # Create indexes for better performance
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_vault_files_user_id 
            ON vault_files(user_id)
        """)
        
        cursor.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id 
            ON audit_logs(user_id)
        """)
        
        conn.commit()
        conn.close()
    
    def create_user(self, full_name: str, nickname: str, 
                   password_hash: str, recovery_hash: str) -> Tuple[bool, str, Optional[int]]:
        """
        Create a new user account.
        
        Args:
            full_name: User's full name
            nickname: Unique username
            password_hash: PBKDF2 hash of password
            recovery_hash: PBKDF2 hash of favorite food
            
        Returns:
            (success: bool, message: str, user_id: Optional[int])
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO users (full_name, nickname, password_hash, recovery_hash)
                VALUES (?, ?, ?, ?)
            """, (full_name, nickname, password_hash, recovery_hash))
            
            user_id = cursor.lastrowid
            
            # Log registration
            self.add_audit_log(user_id, "USER_REGISTERED")
            
            conn.commit()
            conn.close()
            
            return True, "User created successfully", user_id
            
        except sqlite3.IntegrityError:
            return False, "Nickname already exists", None
        except Exception as e:
            return False, f"Database error: {str(e)}", None
    
    def authenticate_user(self, nickname: str, password: str) -> Tuple[bool, str, Optional[Dict]]:
        """
        Authenticate user login.
        
        Args:
            nickname: User's nickname
            password: Plain password to verify
            
        Returns:
            (success: bool, message: str, user_data: Optional[Dict])
        """
        try:
            from crypto import CryptoManager
            
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, full_name, nickname, password_hash, created_at
                FROM users
                WHERE nickname = ?
            """, (nickname,))
            
            user = cursor.fetchone()
            
            if not user:
                conn.close()
                return False, "User not found", None
            
            # Verify password using CryptoManager
            if not CryptoManager.verify_password(password, user['password_hash']):
                conn.close()
                return False, "Invalid password", None
            
            # Log successful login
            self.add_audit_log(user['id'], "USER_LOGIN")
            
            conn.close()
            
            user_data = {
                'id': user['id'],
                'full_name': user['full_name'],
                'nickname': user['nickname'],
                'created_at': user['created_at']
            }
            
            return True, "Login successful", user_data
            
        except Exception as e:
            return False, f"Database error: {str(e)}", None
    
    def verify_recovery(self, nickname: str, favorite_food: str) -> Tuple[bool, str, Optional[int]]:
        """
        Verify favorite food for password recovery.
        
        Args:
            nickname: User's nickname
            favorite_food: Plain favorite food to verify
            
        Returns:
            (success: bool, message: str, user_id: Optional[int])
        """
        try:
            from crypto import CryptoManager
            
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, recovery_hash
                FROM users
                WHERE nickname = ?
            """, (nickname,))
            
            user = cursor.fetchone()
            conn.close()
            
            if not user:
                return False, "User not found", None
            
            # Verify using CryptoManager
            if not CryptoManager.verify_recovery(favorite_food, user['recovery_hash']):
                return False, "Incorrect favorite food", None
            
            return True, "Recovery verified", user['id']
            
        except Exception as e:
            return False, f"Database error: {str(e)}", None
    
    def update_password(self, user_id: int, new_password_hash: str) -> Tuple[bool, str]:
        """
        Update user's password.
        
        Args:
            user_id: User ID
            new_password_hash: New PBKDF2 hash of password
            
        Returns:
            (success: bool, message: str)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                UPDATE users
                SET password_hash = ?
                WHERE id = ?
            """, (new_password_hash, user_id))
            
            # Log password change
            self.add_audit_log(user_id, "PASSWORD_CHANGED")
            
            conn.commit()
            conn.close()
            
            return True, "Password updated successfully"
            
        except Exception as e:
            return False, f"Database error: {str(e)}"
    
    def add_vault_file(self, user_id: int, original_name: str, 
                       encrypted_path: str, size: int, file_type: str) -> Tuple[bool, str, Optional[int]]:
        """
        Add a file to user's vault.
        
        Args:
            user_id: User ID
            original_name: Original filename
            encrypted_path: Path to encrypted file
            size: File size in bytes
            file_type: File extension/type
            
        Returns:
            (success: bool, message: str, file_id: Optional[int])
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO vault_files (user_id, original_name, encrypted_path, size, file_type)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, original_name, encrypted_path, size, file_type))
            
            file_id = cursor.lastrowid
            
            # Log file addition
            self.add_audit_log(user_id, f"FILE_ADDED: {original_name}")
            
            conn.commit()
            conn.close()
            
            return True, "File added to vault", file_id
            
        except Exception as e:
            return False, f"Database error: {str(e)}", None
    
    def get_vault_files(self, user_id: int) -> List[Dict]:
        """
        Get all vault files for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            List of file dictionaries
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT id, original_name, encrypted_path, size, file_type, created_at
                FROM vault_files
                WHERE user_id = ?
                ORDER BY created_at DESC
            """, (user_id,))
            
            files = []
            for row in cursor.fetchall():
                files.append({
                    'id': row['id'],
                    'original_name': row['original_name'],
                    'encrypted_path': row['encrypted_path'],
                    'size': row['size'],
                    'file_type': row['file_type'],
                    'created_at': row['created_at']
                })
            
            conn.close()
            return files
            
        except Exception as e:
            print(f"Error getting vault files: {e}")
            return []
    
    def delete_vault_file(self, file_id: int, user_id: int) -> Tuple[bool, str, Optional[str]]:
        """
        Delete a file from user's vault.
        
        Args:
            file_id: File ID
            user_id: User ID (for verification)
            
        Returns:
            (success: bool, message: str, encrypted_path: Optional[str])
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get file info first
            cursor.execute("""
                SELECT encrypted_path, original_name
                FROM vault_files
                WHERE id = ? AND user_id = ?
            """, (file_id, user_id))
            
            file = cursor.fetchone()
            
            if not file:
                conn.close()
                return False, "File not found", None
            
            encrypted_path = file['encrypted_path']
            original_name = file['original_name']
            
            # Delete from database
            cursor.execute("""
                DELETE FROM vault_files
                WHERE id = ? AND user_id = ?
            """, (file_id, user_id))
            
            # Log deletion
            self.add_audit_log(user_id, f"FILE_DELETED: {original_name}")
            
            conn.commit()
            conn.close()
            
            return True, "File deleted from vault", encrypted_path
            
        except Exception as e:
            return False, f"Database error: {str(e)}", None
    
    def add_audit_log(self, user_id: int, action: str):
        """
        Add an audit log entry.
        
        Args:
            user_id: User ID
            action: Action description
        """
        conn = None
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute("""
                INSERT INTO audit_logs (user_id, action)
                VALUES (?, ?)
            """, (user_id, action))
            
            conn.commit()
            
        except sqlite3.OperationalError as e:
            if "locked" in str(e):
                # Retry once after short delay
                import time
                time.sleep(0.1)
                try:
                    if conn:
                        conn.close()
                    conn = self.get_connection()
                    cursor = conn.cursor()
                    cursor.execute("INSERT INTO audit_logs (user_id, action) VALUES (?, ?)", (user_id, action))
                    conn.commit()
                except:
                    pass  # Silent fail for audit logs
            
        except Exception as e:
            pass  # Silent fail for audit logs - not critical
            
        finally:
            if conn:
                try:
                    conn.close()
                except:
                    pass
    
    def get_user_stats(self, user_id: int) -> Dict:
        """
        Get statistics for a user.
        
        Args:
            user_id: User ID
            
        Returns:
            Dictionary with user statistics
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Count files
            cursor.execute("""
                SELECT COUNT(*) as file_count, COALESCE(SUM(size), 0) as total_size
                FROM vault_files
                WHERE user_id = ?
            """, (user_id,))
            
            stats = cursor.fetchone()
            
            # Count actions
            cursor.execute("""
                SELECT COUNT(*) as action_count
                FROM audit_logs
                WHERE user_id = ?
            """, (user_id,))
            
            actions = cursor.fetchone()
            
            conn.close()
            
            return {
                'file_count': stats['file_count'],
                'total_size': stats['total_size'],
                'action_count': actions['action_count']
            }
            
        except Exception as e:
            print(f"Error getting user stats: {e}")
            return {'file_count': 0, 'total_size': 0, 'action_count': 0}
    
    def wipe_user_data(self, user_id: int) -> Tuple[bool, str]:
        """
        Completely wipe a user's data (for forgotten credentials).
        
        Args:
            user_id: User ID
            
        Returns:
            (success: bool, message: str)
        """
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Delete vault files (cascade will handle it, but we do explicitly)
            cursor.execute("DELETE FROM vault_files WHERE user_id = ?", (user_id,))
            
            # Delete audit logs
            cursor.execute("DELETE FROM audit_logs WHERE user_id = ?", (user_id,))
            
            # Delete user
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            
            conn.commit()
            conn.close()
            
            return True, "User data wiped successfully"
            
        except Exception as e:
            return False, f"Database error: {str(e)}"
