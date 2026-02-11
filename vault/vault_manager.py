"""
LocalVault - Vault Manager Module
Handles file/folder encryption, storage, and export operations.
"""

import os
import shutil
from typing import Tuple, List
from pathlib import Path
from crypto import CryptoManager
from database import DatabaseManager


class VaultManager:
    """Manages vault file operations."""
    
    def __init__(self, db_manager: DatabaseManager, user_id: int, password: str):
        """
        Initialize vault manager for a user.
        
        Args:
            db_manager: Database manager instance
            user_id: Current user ID
            password: User's password (for encryption key)
        """
        self.db_manager = db_manager
        self.user_id = user_id
        self.vault_dir = f"vaults/user_{user_id}"
        
        # Derive encryption key
        self.encryption_key = CryptoManager.get_encryption_key(password, user_id)
        
        # Ensure vault directory exists
        os.makedirs(self.vault_dir, exist_ok=True)
    
    def add_file(self, file_path: str) -> Tuple[bool, str]:
        """
        Add a file to the vault (encrypt and store).
        
        Args:
            file_path: Path to file to add
            
        Returns:
            (success: bool, message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, "File not found"
            
            # Get file info
            original_name = os.path.basename(file_path)
            file_size = os.path.getsize(file_path)
            file_type = os.path.splitext(original_name)[1].lower()
            
            # Generate unique encrypted filename
            import uuid
            encrypted_name = f"{uuid.uuid4().hex}{file_type}.enc"
            encrypted_path = os.path.join(self.vault_dir, encrypted_name)
            
            # Encrypt file
            success, message = CryptoManager.encrypt_file(
                file_path, encrypted_path, self.encryption_key
            )
            
            if not success:
                return False, message
            
            # Add to database
            success, message, file_id = self.db_manager.add_vault_file(
                self.user_id, original_name, encrypted_path, file_size, file_type
            )
            
            if not success:
                # Cleanup encrypted file if database insert fails
                CryptoManager.secure_delete(encrypted_path)
                return False, message
            
            return True, f"File '{original_name}' added to vault"
            
        except Exception as e:
            return False, f"Error adding file: {str(e)}"
    
    def add_folder(self, folder_path: str) -> Tuple[bool, str, int, int]:
        """
        Add a folder to the vault (encrypt all files recursively).
        
        Args:
            folder_path: Path to folder to add
            
        Returns:
            (success: bool, message: str, files_added: int, files_failed: int)
        """
        try:
            if not os.path.isdir(folder_path):
                return False, "Folder not found", 0, 0
            
            files_added = 0
            files_failed = 0
            
            # Walk through folder
            for root, dirs, files in os.walk(folder_path):
                for filename in files:
                    file_path = os.path.join(root, filename)
                    
                    # Get relative path for preserving structure
                    rel_path = os.path.relpath(file_path, folder_path)
                    
                    # Add file with relative path in name
                    success, message = self.add_file_with_path(file_path, rel_path)
                    
                    if success:
                        files_added += 1
                    else:
                        files_failed += 1
                        print(f"Failed to add {rel_path}: {message}")
            
            if files_added > 0:
                folder_name = os.path.basename(folder_path)
                return True, f"Folder '{folder_name}' added", files_added, files_failed
            else:
                return False, "No files were added", 0, files_failed
                
        except Exception as e:
            return False, f"Error adding folder: {str(e)}", 0, 0
    
    def add_file_with_path(self, file_path: str, relative_path: str) -> Tuple[bool, str]:
        """
        Add a file with its relative path preserved (for folder structure).
        
        Args:
            file_path: Actual file path
            relative_path: Relative path to preserve structure
            
        Returns:
            (success: bool, message: str)
        """
        try:
            if not os.path.exists(file_path):
                return False, "File not found"
            
            file_size = os.path.getsize(file_path)
            file_type = os.path.splitext(relative_path)[1].lower()
            
            # Generate unique encrypted filename
            import uuid
            encrypted_name = f"{uuid.uuid4().hex}.enc"
            encrypted_path = os.path.join(self.vault_dir, encrypted_name)
            
            # Encrypt file
            success, message = CryptoManager.encrypt_file(
                file_path, encrypted_path, self.encryption_key
            )
            
            if not success:
                return False, message
            
            # Add to database with relative path as original name
            success, message, file_id = self.db_manager.add_vault_file(
                self.user_id, relative_path, encrypted_path, file_size, file_type
            )
            
            if not success:
                CryptoManager.secure_delete(encrypted_path)
                return False, message
            
            return True, "File added"
            
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def export_file(self, file_id: int, output_dir: str) -> Tuple[bool, str]:
        """
        Export (decrypt) a file from the vault.
        
        Args:
            file_id: Database ID of file
            output_dir: Directory to export to
            
        Returns:
            (success: bool, message: str)
        """
        try:
            # Get file info from database
            files = self.db_manager.get_vault_files(self.user_id)
            file_info = next((f for f in files if f['id'] == file_id), None)
            
            if not file_info:
                return False, "File not found in vault"
            
            encrypted_path = file_info['encrypted_path']
            original_name = file_info['original_name']
            
            if not os.path.exists(encrypted_path):
                return False, "Encrypted file not found on disk"
            
            # Create output path
            output_path = os.path.join(output_dir, original_name)
            
            # If file exists, add number suffix
            if os.path.exists(output_path):
                base, ext = os.path.splitext(original_name)
                counter = 1
                while os.path.exists(output_path):
                    output_path = os.path.join(output_dir, f"{base}_{counter}{ext}")
                    counter += 1
            
            # Create subdirectories if needed (for folder exports)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # Decrypt file
            success, message = CryptoManager.decrypt_file(
                encrypted_path, output_path, self.encryption_key
            )
            
            if success:
                # Log export
                self.db_manager.add_audit_log(
                    self.user_id, f"FILE_EXPORTED: {original_name}"
                )
                return True, f"File exported to {output_path}"
            else:
                return False, message
                
        except Exception as e:
            return False, f"Error exporting file: {str(e)}"
    
    def delete_file(self, file_id: int) -> Tuple[bool, str]:
        """
        Delete a file from the vault.
        
        Args:
            file_id: Database ID of file
            
        Returns:
            (success: bool, message: str)
        """
        try:
            # Delete from database
            success, message, encrypted_path = self.db_manager.delete_vault_file(
                file_id, self.user_id
            )
            
            if not success:
                return False, message
            
            # Securely delete encrypted file
            if encrypted_path and os.path.exists(encrypted_path):
                CryptoManager.secure_delete(encrypted_path)
            
            return True, "File deleted from vault"
            
        except Exception as e:
            return False, f"Error deleting file: {str(e)}"
    
    def get_files(self) -> List[dict]:
        """
        Get all files in the vault.
        
        Returns:
            List of file dictionaries
        """
        return self.db_manager.get_vault_files(self.user_id)
    
    def get_stats(self) -> dict:
        """
        Get vault statistics.
        
        Returns:
            Dictionary with stats
        """
        return self.db_manager.get_user_stats(self.user_id)
    
    def search_files(self, query: str) -> List[dict]:
        """
        Search files by name.
        
        Args:
            query: Search query
            
        Returns:
            List of matching files
        """
        all_files = self.get_files()
        query_lower = query.lower()
        
        return [
            f for f in all_files 
            if query_lower in f['original_name'].lower()
        ]
