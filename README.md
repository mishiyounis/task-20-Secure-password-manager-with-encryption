                              Secure Password Manager with Encryption

## About
A Python-based password manager that securely stores and manages account passwords using Fernet encryption.

## Features
- Master password protection
- Add, view, update, delete passwords
- Search credentials by website or username
- Password generator (6-24 characters)
- Copy password to clipboard (auto-clear after 2 seconds)
- Fernet encryption (no plain text storage)
- SQLite database for storage
- Light theme GUI using CustomTkinter

## Security
- All passwords encrypted using Fernet
- Master password required to access the app
- Encryption key stored as `secret.key` (keep it safe!)
- No plain text passwords anywhere

## How to Run
1. Install dependencies: `pip install customtkinter cryptography`
2. Run: `python password_manager.py`
3. Set master password on first run
