from cryptography.fernet import Fernet
import os

KEY_FILE = "secret.key"

def generate_key():
    """Generate and save a new encryption key"""
    key = Fernet.generate_key()
    with open(KEY_FILE, "wb") as key_file:
        key_file.write(key)
    return key

def load_key():
    """Load the encryption key from file"""
    if not os.path.exists(KEY_FILE):
        return generate_key()
    
    with open(KEY_FILE, "rb") as key_file:
        return key_file.read()

def encrypt_password(password):
    """Encrypt a password using Fernet"""
    key = load_key()
    f = Fernet(key)
    encrypted = f.encrypt(password.encode())
    return encrypted.decode()

def decrypt_password(encrypted_password):
    """Decrypt a password using Fernet"""
    try:
        key = load_key()
        f = Fernet(key)
        decrypted = f.decrypt(encrypted_password.encode())
        return decrypted.decode()
    except Exception:
        return "[Decryption Failed]"