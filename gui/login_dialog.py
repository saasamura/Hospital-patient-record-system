"""Login screen: choose a department, enter username and password."""
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (QCheckBox, QComboBox, QDialog, QFormLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QVBoxLayout)

from services.auth import AuthService


class LoginDialog(QDialog):
    DEPARTMENTS = ("Doctor", "Nurse", "Patient", "Admin")

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hospital Patient Record System - Sign in")
        self.setMinimumWidth(440)
        self.session = None      # filled in after a successful login
        self._auth = None

        title = QLabel("Hospital Patient Record System")
        title.setStyleSheet("font-size: 17pt; font-weight: bold; color: #0b5cad;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle = QLabel("Choose your department and sign in")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.department = QComboBox()
        self.department.addItems(self.DEPARTMENTS)
        self.department.setAccessibleName("Department")
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.username.setAccessibleName("Username")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.EchoMode.Password)
        self.password.setAccessibleName("Password")
        self.show_password = QCheckBox("Show password")
        self.show_password.toggled.connect(self._toggle_password)

        form = QFormLayout()
        form.addRow("Department", self.department)
        form.addRow("Username", self.username)
        form.addRow("Password", self.password)
        form.addRow("", self.show_password)

        self.error = QLabel("")
        self.error.setWordWrap(True)
        self.error.setStyleSheet("color: #b00020; font-weight: bold;")

        self.btn_login = QPushButton("Sign in")
        self.btn_login.setDefault(True)
        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("secondary")
        buttons = QHBoxLayout()
        buttons.addStretch()
        buttons.addWidget(self.btn_cancel)
        buttons.addWidget(self.btn_login)

        layout = QVBoxLayout(self)
        layout.addWidget(title)
        layout.addWidget(subtitle)
        layout.addSpacing(8)
        layout.addLayout(form)
        layout.addWidget(self.error)
        layout.addLayout(buttons)

        self.btn_login.clicked.connect(self._try_login)
        self.password.returnPressed.connect(self._try_login)
        self.username.returnPressed.connect(self.password.setFocus)
        self.btn_cancel.clicked.connect(self.reject)
        self.username.setFocus()

    def _toggle_password(self, visible):
        self.password.setEchoMode(QLineEdit.EchoMode.Normal if visible
                                  else QLineEdit.EchoMode.Password)

    def _try_login(self):
        self.error.setText("")
        try:
            if self._auth is None:
                self._auth = AuthService()
            self.session = self._auth.login(self.username.text(), self.password.text(),
                                            self.department.currentText())
            self.accept()
        except ValueError as exc:                 # wrong details, locked account, empty fields
            self.error.setText(str(exc))
            self.password.clear()
            self.password.setFocus()
        except Exception as exc:  # noqa: BLE001 - shown to the user
            self.error.setText(f"Cannot reach the database: {exc}\n"
                               "Check PostgreSQL and .env, then run: py -m database.init_db")
