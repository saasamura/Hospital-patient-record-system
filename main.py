"""Entry point: py main.py"""
import sys

from PyQt6.QtWidgets import QApplication, QDialog

from gui.login_dialog import LoginDialog
from gui.main_window import MainWindow
from gui.styles import APP_STYLE


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(APP_STYLE)
    while True:                                   # loop so "Log out" returns to the login screen
        login = LoginDialog()
        if login.exec() != QDialog.DialogCode.Accepted:
            break
        window = MainWindow(login.session)
        window.show()
        app.exec()
        if not window.logged_out:
            break
    sys.exit(0)


if __name__ == "__main__":
    main()
