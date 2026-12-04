"""A reusable CRUD tab: form + buttons + table, linked to a repository (Task 1)."""
import csv

from PyQt6.QtCore import QDate, QDateTime, QTime, Qt
from PyQt6.QtWidgets import (QAbstractItemView, QComboBox, QDateEdit, QDateTimeEdit,
                             QDoubleSpinBox, QFileDialog, QFormLayout, QGridLayout,
                             QGroupBox, QHBoxLayout, QHeaderView, QLabel, QLineEdit,
                             QMessageBox, QPlainTextEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QVBoxLayout, QWidget)

from services.registry import Registry


class FieldSpec:
    """Describes one form field.

    kind: text | multiline | combo | ref | date | datetime | money
    choices: list of strings (combo) or a function returning [(id, label), ...] (ref)
    """

    def __init__(self, key, label, kind="text", choices=None, required=True,
                 default=None, tooltip=""):
        self.key = key
        self.label = label
        self.kind = kind
        self.choices = choices
        self.required = required
        self.default = default
        self.tooltip = tooltip or label


class EntityTab(QWidget):
    def __init__(self, title, repository, fields, columns, build_model,
                 permissions="CRUD", loader=None, parent=None):
        super().__init__(parent)
        self.title = title
        self.repo = repository
        self.fields = fields
        self.columns = columns          # [(header, attribute_name | function(model, ref_label))]
        self.build_model = build_model  # function(values: dict, existing_id) -> model
        self.registry = Registry(title)  # in-memory dictionary of the loaded objects
        self.permissions = permissions   # letters from C, R, U, D (role-based access)
        self._loader = loader or repository.get_all   # patients pass a loader that returns only their own rows
        self._widgets = {}
        self._ref_labels = {}
        self._selected_id = None
        self._build_ui()

    # ------------------------------------------------------------------ UI
    def _build_ui(self):
        root = QHBoxLayout(self)

        form_box = QGroupBox(f"{self.title} details")
        form_box.setFixedWidth(380)
        form_layout = QVBoxLayout(form_box)
        form = QFormLayout()
        for spec in self.fields:
            widget = self._make_widget(spec)
            self._widgets[spec.key] = widget
            star = " *" if spec.required else ""
            form.addRow(QLabel(spec.label + star), widget)
        form_layout.addLayout(form)

        buttons = QGridLayout()
        self.btn_add = QPushButton("Add")
        self.btn_update = QPushButton("Update")
        self.btn_delete = QPushButton("Delete")
        self.btn_delete.setObjectName("danger")
        self.btn_clear = QPushButton("Clear form")
        self.btn_clear.setObjectName("secondary")
        buttons.addWidget(self.btn_add, 0, 0)
        buttons.addWidget(self.btn_update, 0, 1)
        buttons.addWidget(self.btn_delete, 1, 0)
        buttons.addWidget(self.btn_clear, 1, 1)
        form_layout.addLayout(buttons)
        form_layout.addWidget(QLabel("* required field"))
        form_layout.addStretch()
        root.addWidget(form_box)
        can_edit = "C" in self.permissions or "U" in self.permissions
        form_box.setVisible(can_edit)                 # read-only roles only see the table
        self.btn_add.setVisible("C" in self.permissions)
        self.btn_update.setVisible("U" in self.permissions)
        self.btn_delete.setVisible("D" in self.permissions)

        right = QVBoxLayout()
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(f"Search {self.title.lower()}...")
        self.search.setAccessibleName("Search")
        self.btn_refresh = QPushButton("Refresh")
        self.btn_refresh.setObjectName("secondary")
        self.btn_export = QPushButton("Export CSV")
        self.btn_export.setObjectName("secondary")
        top.addWidget(self.search, 1)
        top.addWidget(self.btn_refresh)
        top.addWidget(self.btn_export)
        right.addLayout(top)

        self.table = QTableWidget(0, len(self.columns))
        self.table.setHorizontalHeaderLabels([c[0] for c in self.columns])
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.verticalHeader().setVisible(False)
        right.addWidget(self.table, 1)

        self.count_label = QLabel("")
        self.status_label = QLabel("")
        self.status_label.setObjectName("ok")
        right.addWidget(self.count_label)
        right.addWidget(self.status_label)
        root.addLayout(right, 1)

        self.btn_add.clicked.connect(self._add)
        self.btn_update.clicked.connect(self._update)
        self.btn_delete.clicked.connect(self._delete)
        self.btn_clear.clicked.connect(self._clear_form)
        self.btn_refresh.clicked.connect(self.refresh)
        self.btn_export.clicked.connect(self._export_csv)
        self.search.textChanged.connect(self._fill_table)
        self.table.itemSelectionChanged.connect(self._on_select)
        self._clear_form()

    @staticmethod
    def _make_widget(spec):
        kind = spec.kind
        if kind == "multiline":
            widget = QPlainTextEdit()
            widget.setFixedHeight(70)
        elif kind == "combo":
            widget = QComboBox()
            widget.addItems(list(spec.choices))
        elif kind == "ref":
            widget = QComboBox()
        elif kind == "date":
            widget = QDateEdit()
            widget.setCalendarPopup(True)
            widget.setDisplayFormat("yyyy-MM-dd")
        elif kind == "datetime":
            widget = QDateTimeEdit(QDateTime.currentDateTime())
            widget.setCalendarPopup(True)
            widget.setDisplayFormat("yyyy-MM-dd HH:mm")
        elif kind == "money":
            widget = QDoubleSpinBox()
            widget.setRange(0, 1_000_000)
            widget.setDecimals(2)
            widget.setSingleStep(5)
        else:
            widget = QLineEdit()
        widget.setToolTip(spec.tooltip)
        widget.setAccessibleName(spec.label)
        return widget

    # --------------------------------------------------------- form <-> values
    def _read(self, spec):
        widget = self._widgets[spec.key]
        kind = spec.kind
        if kind == "text":
            value = widget.text().strip()
        elif kind == "multiline":
            value = widget.toPlainText().strip()
        elif kind == "combo":
            value = widget.currentText()
        elif kind == "ref":
            value = widget.currentData()
        elif kind == "date":
            value = widget.date().toPyDate()
        elif kind == "datetime":
            value = widget.dateTime().toPyDateTime()
        else:
            value = widget.value()
        if spec.required and value in ("", None):
            raise ValueError(f"'{spec.label}' is required.")
        return value

    def _write(self, spec, value):
        widget = self._widgets[spec.key]
        kind = spec.kind
        if value is None:
            value = ""
        if kind == "text":
            widget.setText(str(value))
        elif kind == "multiline":
            widget.setPlainText(str(value))
        elif kind == "combo":
            widget.setCurrentIndex(max(widget.findText(str(value)), 0))
        elif kind == "ref":
            widget.setCurrentIndex(widget.findData(value))
        elif kind == "date":
            widget.setDate(QDate(value.year, value.month, value.day))
        elif kind == "datetime":
            widget.setDateTime(QDateTime(QDate(value.year, value.month, value.day),
                                         QTime(value.hour, value.minute)))
        else:
            widget.setValue(float(value))

    def _read_all(self):
        return {spec.key: self._read(spec) for spec in self.fields}

    def _clear_form(self):
        self._selected_id = None
        self.table.clearSelection()
        for spec in self.fields:
            widget = self._widgets[spec.key]
            kind = spec.kind
            if kind in ("text",):
                widget.clear()
            elif kind == "multiline":
                widget.clear()
            elif kind in ("combo", "ref"):
                widget.setCurrentIndex(0 if widget.count() else -1)
            elif kind == "date":
                d = spec.default
                widget.setDate(QDate(d.year, d.month, d.day) if d else QDate.currentDate())
            elif kind == "datetime":
                widget.setDateTime(QDateTime.currentDateTime())
            else:
                widget.setValue(0)

    # ----------------------------------------------------------------- data
    def ref_label(self, key, value):
        return self._ref_labels.get(key, {}).get(value, f"#{value}")

    def _reload_choices(self):
        for spec in self.fields:
            if spec.kind != "ref":
                continue
            combo = self._widgets[spec.key]
            current = combo.currentData()
            combo.clear()
            labels = {}
            for value, label in spec.choices():
                combo.addItem(label, value)
                labels[value] = label
            self._ref_labels[spec.key] = labels
            idx = combo.findData(current)
            combo.setCurrentIndex(idx if idx >= 0 else (0 if combo.count() else -1))

    def refresh(self):
        self._guard(self._refresh)

    def _refresh(self):
        self._reload_choices()
        items = self._loader()
        self.registry.clear()
        for item in items:
            self.registry.add(item)
        self._fill_table()

    def _cell(self, model, getter):
        return getattr(model, getter) if isinstance(getter, str) else getter(model, self.ref_label)

    def _fill_table(self):
        rows = self.registry.search(self.search.text())
        self.table.blockSignals(True)
        self.table.setRowCount(len(rows))
        for r, model in enumerate(rows):
            for c, (_, getter) in enumerate(self.columns):
                value = self._cell(model, getter)
                item = QTableWidgetItem("" if value is None else str(value))
                if c == 0:
                    item.setData(Qt.ItemDataRole.UserRole, model.id)
                self.table.setItem(r, c, item)
        self.table.blockSignals(False)
        self.count_label.setText(f"{len(rows)} record(s) shown, {len(self.registry)} in total")

    def _on_select(self):
        selected = self.table.selectionModel().selectedRows()
        if not selected:
            return
        item_id = self.table.item(selected[0].row(), 0).data(Qt.ItemDataRole.UserRole)
        model = self.registry.get(item_id)
        if model is None:
            return
        self._selected_id = item_id
        values = model.to_dict()
        for spec in self.fields:
            self._write(spec, values.get(spec.key))

    # -------------------------------------------------------------- actions
    def _require(self, letter, text):
        if letter not in self.permissions:
            raise ValueError(f"Your account is not allowed to {text} here.")

    def _say(self, message):
        self.status_label.setText(message)

    def _guard(self, action):
        try:
            action()
        except ValueError as exc:
            QMessageBox.warning(self, "Please check your input", str(exc))
        except Exception as exc:  # noqa: BLE001 - shown to the user
            QMessageBox.critical(
                self, "Database problem",
                f"{exc}\n\nCheck that PostgreSQL is running and that your .env settings are correct.")

    def _add(self):
        def action():
            self._require("C", "add records")
            model = self.build_model(self._read_all(), None)
            self.repo.add(model)
            self._refresh()
            self._clear_form()
            self._say(f"Added: {model}")
        self._guard(action)

    def _update(self):
        def action():
            self._require("U", "change records")
            if self._selected_id is None:
                raise ValueError("Select a record in the table first.")
            model = self.build_model(self._read_all(), self._selected_id)
            self.repo.update(model)
            self._refresh()
            self._say(f"Updated: {model}")
        self._guard(action)

    def _delete(self):
        def action():
            self._require("D", "delete records")
            if self._selected_id is None:
                raise ValueError("Select a record in the table first.")
            answer = QMessageBox.question(
                self, "Confirm delete",
                "Delete the selected record? This cannot be undone.")
            if answer != QMessageBox.StandardButton.Yes:
                return
            self.repo.delete(self._selected_id)
            self._selected_id = None
            self._refresh()
            self._clear_form()
            self._say("Record deleted.")
        self._guard(action)

    def _export_csv(self):
        """Data portability (DPG): export what is on screen to an open CSV file."""
        def action():
            path, _ = QFileDialog.getSaveFileName(
                self, "Export to CSV", f"{self.title.lower().replace(' ', '_')}.csv",
                "CSV files (*.csv)")
            if not path:
                return
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow([c[0] for c in self.columns])
                for model in self.registry.search(self.search.text()):
                    writer.writerow([self._cell(model, c[1]) for c in self.columns])
            self._say(f"Exported to {path}")
        self._guard(action)
