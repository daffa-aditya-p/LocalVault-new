"""
LocalVault - Cryptography Manager Module
Handles encryption, decryption, and key derivation using AES-256 and PBKDF2.
"""

import os
import hashlib
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from typing import Tuple


class CryptoManager:
    """Manages all cryptographic operations for LocalVault."""
    
    # Constants for security
    SALT_LENGTH = 32
    IV_LENGTH = 16
    KEY_LENGTH = 32  # 256 bits
    PASSWORD_ITERATIONS = 600000  # OWASP recommendation for PBKDF2-SHA256
    RECOVERY_ITERATIONS = 600000
    ENCRYPTION_KEY_ITERATIONS = 480000  # Different for encryption key
    
    @staticmethod
    def generate_salt() -> bytes:
        """Generate a random salt."""
        return os.urandom(CryptoManager.SALT_LENGTH)
    
    @staticmethod
    def derive_key(password: str, salt: bytes, iterations: int) -> bytes:
        """
        Derive a key from password using PBKDF2.
        
        Args:
            password: Password string
            salt: Salt bytes
            iterations: Number of PBKDF2 iterations
            
        Returns:
            Derived key (32 bytes)
        """
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=CryptoManager.KEY_LENGTH,
            salt=salt,
            iterations=iterations,
            backend=default_backend()
        )
        return kdf.derive(password.encode('utf-8'))
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password for storage.
        
        Args:
            password: Plain password string
            
        Returns:
            Salt + Hash as hex string
        """
        salt = CryptoManager.generate_salt()
        key = CryptoManager.derive_key(password, salt, CryptoManager.PASSWORD_ITERATIONS)
        # Store salt + hash together
        return (salt + key).hex()
    
    @staticmethod
    def hash_recovery(favorite_food: str) -> str:
        """
        Hash favorite food for recovery (different from password).
        
        Args:
            favorite_food: Plain favorite food string
            
        Returns:
            Salt + Hash as hex string
        """
        salt = CryptoManager.generate_salt()
        key = CryptoManager.derive_key(favorite_food.lower().strip(), salt, 
                                      CryptoManager.RECOVERY_ITERATIONS)
        return (salt + key).hex()
    
    @staticmethod
    def verify_password(password: str, stored_hash: str) -> bool:
        """
        Verify a password against stored hash.
        
        Args:
            password: Plain password string
            stored_hash: Hex string of salt + hash
            
        Returns:
            True if password matches
        """
        try:
            stored_bytes = bytes.fromhex(stored_hash)
            salt = stored_bytes[:CryptoManager.SALT_LENGTH]
            stored_key = stored_bytes[CryptoManager.SALT_LENGTH:]
            
            derived_key = CryptoManager.derive_key(password, salt, 
                                                   CryptoManager.PASSWORD_ITERATIONS)
            
            return derived_key == stored_key
        except Exception as e:
            print(f"Error verifying password: {e}")
            return False
    
    @staticmethod
    def verify_recovery(favorite_food: str, stored_hash: str) -> bool:
        """
        Verify favorite food against stored hash.
        
        Args:
            favorite_food: Plain favorite food string
            stored_hash: Hex string of salt + hash
            
        Returns:
            True if favorite food matches
        """
        try:
            stored_bytes = bytes.fromhex(stored_hash)
            salt = stored_bytes[:CryptoManager.SALT_LENGTH]
            stored_key = stored_bytes[CryptoManager.SALT_LENGTH:]
            
            derived_key = CryptoManager.derive_key(favorite_food.lower().strip(), 
                                                   salt, CryptoManager.RECOVERY_ITERATIONS)
            
            return derived_key == stored_key
        except Exception as e:
            print(f"Error verifying recovery: {e}")
            return False
    
    @staticmethod
    def get_encryption_key(password: str, user_id: int) -> bytes:
        """
        Derive encryption key for a user.
        User ID ensures each user has unique key even with same password.
        
        Args:
            password: User's password
            user_id: User ID (acts as additional salt)
            
        Returns:
            Encryption key (32 bytes)
        """
        # Use user_id as part of salt for uniqueness
        user_salt = hashlib.sha256(f"localvault_user_{user_id}".encode()).digest()
        return CryptoManager.derive_key(password, user_salt, 
                                       CryptoManager.ENCRYPTION_KEY_ITERATIONS)
    
    @staticmethod
    def encrypt_file(file_path: str, output_path: str, encryption_key: bytes) -> Tuple[bool, str]:
        """
        Encrypt a file using AES-256-CBC.
        
        Args:
            file_path: Path to file to encrypt
            output_path: Path for encrypted output
            encryption_key: 32-byte encryption key
            
        Returns:
            (success: bool, message: str)
        """
        try:
            # Generate random IV
            iv = os.urandom(CryptoManager.IV_LENGTH)
            
            # Create cipher
            cipher = Cipher(
                algorithms.AES(encryption_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            
            # Read file
            with open(file_path, 'rb') as f:
                plaintext = f.read()
            
            # Pad plaintext to block size (16 bytes for AES)
            padding_length = 16 - (len(plaintext) % 16)
            plaintext += bytes([padding_length]) * padding_length
            
            # Encrypt
            ciphertext = encryptor.update(plaintext) + encryptor.finalize()
            
            # Write IV + ciphertext
            with open(output_path, 'wb') as f:
                f.write(iv + ciphertext)
            
            return True, "File encrypted successfully"
            
        except Exception as e:
            return False, f"Encryption error: {str(e)}"
    
    @staticmethod
    def decrypt_file(encrypted_path: str, output_path: str, encryption_key: bytes) -> Tuple[bool, str]:
        """
        Decrypt a file using AES-256-CBC.
        
        Args:
            encrypted_path: Path to encrypted file
            output_path: Path for decrypted output
            encryption_key: 32-byte encryption key
            
        Returns:
            (success: bool, message: str)
        """
        try:
            # Read encrypted file
            with open(encrypted_path, 'rb') as f:
                data = f.read()
            
            # Extract IV and ciphertext
            iv = data[:CryptoManager.IV_LENGTH]
            ciphertext = data[CryptoManager.IV_LENGTH:]
            
            # Create cipher
            cipher = Cipher(
                algorithms.AES(encryption_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            
            # Decrypt
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Remove padding
            padding_length = plaintext[-1]
            plaintext = plaintext[:-padding_length]
            
            # Write decrypted file
            with open(output_path, 'wb') as f:
                f.write(plaintext)
            
            return True, "File decrypted successfully"
            
        except Exception as e:
            return False, f"Decryption error: {str(e)}"
    
    @staticmethod
    def encrypt_data(data: bytes, encryption_key: bytes) -> bytes:
        """
        Encrypt raw data (for small data like metadata).
        
        Args:
            data: Raw bytes to encrypt
            encryption_key: 32-byte encryption key
            
        Returns:
            IV + encrypted data
        """
        try:
            iv = os.urandom(CryptoManager.IV_LENGTH)
            cipher = Cipher(
                algorithms.AES(encryption_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            encryptor = cipher.encryptor()
            
            # Pad data
            padding_length = 16 - (len(data) % 16)
            data += bytes([padding_length]) * padding_length
            
            ciphertext = encryptor.update(data) + encryptor.finalize()
            return iv + ciphertext
            
        except Exception as e:
            print(f"Encryption error: {e}")
            return b""
    
    @staticmethod
    def decrypt_data(encrypted_data: bytes, encryption_key: bytes) -> bytes:
        """
        Decrypt raw data.
        
        Args:
            encrypted_data: IV + ciphertext
            encryption_key: 32-byte encryption key
            
        Returns:
            Decrypted data
        """
        try:
            iv = encrypted_data[:CryptoManager.IV_LENGTH]
            ciphertext = encrypted_data[CryptoManager.IV_LENGTH:]
            
            cipher = Cipher(
                algorithms.AES(encryption_key),
                modes.CBC(iv),
                backend=default_backend()
            )
            decryptor = cipher.decryptor()
            
            plaintext = decryptor.update(ciphertext) + decryptor.finalize()
            
            # Remove padding
            padding_length = plaintext[-1]
            return plaintext[:-padding_length]
            
        except Exception as e:
            print(f"Decryption error: {e}")
            return b""
    
    @staticmethod
    def secure_delete(file_path: str) -> bool:
        """
        Securely delete a file by overwriting before deletion.
        
        Args:
            file_path: Path to file to delete
            
        Returns:
            True if successful
        """
        try:
            if os.path.exists(file_path):
                # Get file size
                file_size = os.path.getsize(file_path)
                
                # Overwrite with random data
                with open(file_path, 'wb') as f:
                    f.write(os.urandom(file_size))
                
                # Delete file
                os.remove(file_path)
            
            return True
            
        except Exception as e:
            print(f"Secure delete error: {e}")
            return False
