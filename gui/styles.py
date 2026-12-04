"""Accessible, high-contrast Qt stylesheet (DPG: accessibility)."""

APP_STYLE = """
* { font-family: 'Segoe UI', 'Tahoma', 'Arial', sans-serif; font-size: 11pt; }
QMainWindow, QWidget { background: #f7f9fc; color: #1b1f24; }
QGroupBox { font-weight: bold; border: 1px solid #b8c2cc; border-radius: 6px;
            margin-top: 12px; padding: 12px 8px 8px 8px; }
QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 4px; }
QLineEdit, QPlainTextEdit, QComboBox, QDateEdit, QDateTimeEdit, QDoubleSpinBox {
    background: white; border: 1px solid #8795a1; border-radius: 4px; padding: 4px; }
QLineEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QDateEdit:focus,
QDateTimeEdit:focus, QDoubleSpinBox:focus { border: 2px solid #0b5cad; }
QPushButton { background: #0b5cad; color: white; border: 2px solid transparent;
              border-radius: 4px; padding: 6px 14px; font-weight: bold; }
QPushButton:hover { background: #084a8c; }
QPushButton:focus { border: 2px solid #ffb703; }
QPushButton#danger { background: #b00020; }
QPushButton#danger:hover { background: #8a0019; }
QPushButton#secondary { background: #52606d; }
QTableWidget { background: white; alternate-background-color: #eef3f8;
               gridline-color: #d3dae1; selection-background-color: #0b5cad;
               selection-color: white; }
QHeaderView::section { background: #1f2d3d; color: white; padding: 6px; border: none; }
QTabBar::tab { padding: 8px 18px; background: #dfe6ee; }
QTabBar::tab:selected { background: #0b5cad; color: white; }
QLabel#ok { color: #0a6b2d; font-weight: bold; }
"""
