"""
LocalVault - Registration Screen
User registration with security validation.
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                               QLineEdit, QPushButton, QFrame, QMessageBox)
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
        # Main layout
        main_layout = QVBoxLayout()
        main_layout.setAlignment(Qt.AlignCenter)
        main_layout.setContentsMargins(50, 50, 50, 50)
        
        # Container frame
        container = QFrame()
        container.setObjectName("loginContainer")
        container.setFixedWidth(600)
        
        container_layout = QVBoxLayout()
        container_layout.setSpacing(12)
        container_layout.setContentsMargins(40, 30, 40, 30)
        
        # Title
        title = QLabel("✨ Buat Akun Baru")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-size: 20pt; font-weight: 700;")
        container_layout.addWidget(title)
        
        subtitle = QLabel("Daftar untuk membuat vault terenkripsi\nRegister to create your encrypted vault")
        subtitle.setObjectName("subtitleLabel")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setStyleSheet("font-size: 9pt; color: #b0b0b0;")
        container_layout.addWidget(subtitle)
        
        container_layout.addSpacing(10)
        
        # Full name input
        fullname_label = QLabel("Nama Lengkap / Full Name: *")
        fullname_label.setStyleSheet("font-size: 9pt;")
        container_layout.addWidget(fullname_label)
        
        self.fullname_input = QLineEdit()
        self.fullname_input.setPlaceholderText("Contoh: John Doe")
        container_layout.addWidget(self.fullname_input)
        
        # Nickname input
        nickname_label = QLabel("Nickname / Username: *")
        nickname_label.setStyleSheet("font-size: 9pt;")
        container_layout.addWidget(nickname_label)
        
        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("Unik, untuk login / Unique, for login")
        container_layout.addWidget(self.nickname_input)
        
        # Password input
        password_label = QLabel("Password: *")
        password_label.setStyleSheet("font-size: 9pt;")
        container_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setPlaceholderText("Minimal 8 karakter / Min 8 characters")
        container_layout.addWidget(self.password_input)
        
        # Confirm password input
        confirm_label = QLabel("Konfirmasi Password / Confirm: *")
        confirm_label.setStyleSheet("font-size: 9pt;")
        container_layout.addWidget(confirm_label)
        
        self.confirm_input = QLineEdit()
        self.confirm_input.setEchoMode(QLineEdit.Password)
        self.confirm_input.setPlaceholderText("Ketik ulang password / Re-type password")
        container_layout.addWidget(self.confirm_input)
        
        # Favorite food input (for recovery)
        food_label = QLabel("Makanan Favorit / Favorite Food: *")
        food_label.setStyleSheet("font-size: 9pt;")
        container_layout.addWidget(food_label)
        
        food_sublabel = QLabel("⚠️ Untuk pemulihan password / For password recovery")
        food_sublabel.setObjectName("infoLabel")
        food_sublabel.setStyleSheet("font-size: 8pt; color: #ffa726; margin-bottom: 2px;")
        container_layout.addWidget(food_sublabel)
        
        self.food_input = QLineEdit()
        self.food_input.setPlaceholderText("Contoh: Pizza, Rendang, etc.")
        container_layout.addWidget(self.food_input)
        
        # Warning message
        warning = QLabel(
            "⚠️ PENTING: Ingat makanan favorit Anda!\n"
            "Ini satu-satunya cara untuk reset password"
        )
        warning.setObjectName("infoLabel")
        warning.setAlignment(Qt.AlignCenter)
        warning.setWordWrap(True)
        warning.setStyleSheet("background-color: #3a2400; padding: 8px; border-radius: 6px; color: #ffa726; font-size: 8pt;")
        container_layout.addWidget(warning)
        
        # Error message label
        self.error_label = QLabel("")
        self.error_label.setObjectName("errorLabel")
        self.error_label.setAlignment(Qt.AlignCenter)
        self.error_label.setWordWrap(True)
        container_layout.addWidget(self.error_label)
        
        # Register button
        self.register_button = QPushButton("🔐 Daftar / Register")
        self.register_button.setObjectName("primaryButton")
        self.register_button.clicked.connect(self.register)
        container_layout.addWidget(self.register_button)
        
        # Back to login button
        back_button = QPushButton("⬅️ Kembali ke Login / Back to Login")
        back_button.clicked.connect(self.switch_to_login.emit)
        container_layout.addWidget(back_button)
        
        container.setLayout(container_layout)
        main_layout.addWidget(container)
        
        self.setLayout(main_layout)
    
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
