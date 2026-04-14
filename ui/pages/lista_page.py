"""
Página de lista de registros docentes.
Tabla estilizada con acciones de editar, eliminar y exportar.
"""

from datetime import datetime
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QAbstractItemView, QFileDialog, QMessageBox, QSizePolicy,
    QMenu,
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont, QColor

from ui.theme import COLORS
from ui.widgets import get_icon, show_toast
from controllers.registro_controller import RegistroController


class ListaPage(QWidget):
    """Página principal: lista todos los registros con opciones de gestión."""

    editar_solicitado = Signal(int)
    nuevo_solicitado = Signal()

    COLUMNAS = ["ID", "Fecha", "Grupo", "Asignatura", "Tema", "Actividad", "Evidencias", "Acciones"]

    def __init__(self, controller: RegistroController, parent=None):
        super().__init__(parent)
        self.controller = controller
        self._build_ui()
        self.refrescar()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # ── Barra superior ──────────────────────────────────
        top_bar = QHBoxLayout()
        top_bar.setSpacing(10)

        self.total_lbl = QLabel("0 registros")
        self.total_lbl.setStyleSheet(f"""
            color: {COLORS['text_secondary']};
            font-size: 13px;
        """)
        top_bar.addWidget(self.total_lbl)
        top_bar.addStretch()

        btn_nuevo = QPushButton("  + Nuevo Registro")
        btn_nuevo.setObjectName("btn_primary")
        btn_nuevo.setIcon(get_icon("plus", 14))
        btn_nuevo.setIconSize(QSize(14, 14))
        btn_nuevo.setFixedHeight(36)
        btn_nuevo.setCursor(Qt.PointingHandCursor)
        btn_nuevo.clicked.connect(self.nuevo_solicitado.emit)
        top_bar.addWidget(btn_nuevo)

        btn_csv = QPushButton("  Exportar CSV")
        btn_csv.setIcon(get_icon("export", 14))
        btn_csv.setIconSize(QSize(14, 14))
        btn_csv.setFixedHeight(36)
        btn_csv.setCursor(Qt.PointingHandCursor)
        btn_csv.clicked.connect(self._exportar_csv)
        top_bar.addWidget(btn_csv)

        btn_excel = QPushButton("  Exportar Excel")
        btn_excel.setIcon(get_icon("export", 14))
        btn_excel.setIconSize(QSize(14, 14))
        btn_excel.setFixedHeight(36)
        btn_excel.setCursor(Qt.PointingHandCursor)
        btn_excel.clicked.connect(self._exportar_excel)
        top_bar.addWidget(btn_excel)

        layout.addLayout(top_bar)

        # ── Tabla ────────────────────────────────────────────
        self.tabla = QTableWidget()
        self.tabla.setColumnCount(len(self.COLUMNAS))
        self.tabla.setHorizontalHeaderLabels(self.COLUMNAS)
        self.tabla.setAlternatingRowColors(True)
        self.tabla.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.tabla.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.tabla.setShowGrid(True)
        self.tabla.verticalHeader().setVisible(False)
        self.tabla.setWordWrap(False)

        # Anchos de columna
        header = self.tabla.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed); self.tabla.setColumnWidth(0, 50)
        header.setSectionResizeMode(1, QHeaderView.Fixed); self.tabla.setColumnWidth(1, 100)
        header.setSectionResizeMode(2, QHeaderView.Fixed); self.tabla.setColumnWidth(2, 100)
        header.setSectionResizeMode(3, QHeaderView.Fixed); self.tabla.setColumnWidth(3, 130)
        header.setSectionResizeMode(4, QHeaderView.Stretch)
        header.setSectionResizeMode(5, QHeaderView.Stretch)
        header.setSectionResizeMode(6, QHeaderView.Fixed); self.tabla.setColumnWidth(6, 90)
        header.setSectionResizeMode(7, QHeaderView.Fixed); self.tabla.setColumnWidth(7, 110)

        self.tabla.setStyleSheet(f"""
            QTableWidget {{
                border-radius: 10px;
                font-size: 13px;
            }}
            QTableWidget::item {{
                padding: 0 12px;
            }}
        """)

        layout.addWidget(self.tabla)

    def refrescar(self, registros=None):
        """Recarga la tabla con los registros actuales."""
        if registros is None:
            registros = self.controller.listar_registros()

        self.tabla.setRowCount(0)
        self.tabla.setRowCount(len(registros))

        for fila, reg in enumerate(registros):
            # Contar evidencias
            ev_count = len(self.controller.obtener_evidencias(reg.id))

            datos = [
                str(reg.id),
                reg.fecha,
                reg.grupo,
                reg.asignatura,
                reg.tema,
                reg.actividad[:60] + ("…" if len(reg.actividad) > 60 else ""),
                f"📎 {ev_count}" if ev_count else "—",
            ]

            for col, valor in enumerate(datos):
                item = QTableWidgetItem(valor)
                item.setTextAlignment(Qt.AlignVCenter | Qt.AlignLeft)
                if col == 6:
                    item.setTextAlignment(Qt.AlignVCenter | Qt.AlignCenter)
                    if ev_count:
                        item.setForeground(QColor(COLORS["accent_cyan"]))
                self.tabla.setItem(fila, col, item)

            # Celda de acciones con botones
            self._agregar_acciones(fila, reg.id)
            self.tabla.setRowHeight(fila, 46)

        total = len(registros)
        self.total_lbl.setText(
            f"{total} registro{'s' if total != 1 else ''}"
        )

    def _agregar_acciones(self, fila: int, registro_id: int):
        """Agrega botones de acción en la columna de acciones."""
        container = QWidget()
        container.setStyleSheet("background: transparent;")
        layout = QHBoxLayout(container)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        btn_editar = QPushButton()
        btn_editar.setObjectName("btn_icon")
        btn_editar.setIcon(get_icon("edit", 15))
        btn_editar.setIconSize(QSize(15, 15))
        btn_editar.setFixedSize(30, 30)
        btn_editar.setToolTip("Editar registro")
        btn_editar.clicked.connect(lambda _, rid=registro_id: self.editar_solicitado.emit(rid))
        layout.addWidget(btn_editar)

        btn_eliminar = QPushButton()
        btn_eliminar.setObjectName("btn_icon")
        btn_eliminar.setIcon(get_icon("trash", 15))
        btn_eliminar.setIconSize(QSize(15, 15))
        btn_eliminar.setFixedSize(30, 30)
        btn_eliminar.setToolTip("Eliminar registro")
        btn_eliminar.clicked.connect(lambda _, rid=registro_id: self._eliminar(rid))
        layout.addWidget(btn_eliminar)

        self.tabla.setCellWidget(fila, 7, container)

    def _eliminar(self, registro_id: int):
        resp = QMessageBox.question(
            self, "Eliminar registro",
            "¿Está seguro de eliminar este registro y todas sus evidencias?\n"
            "Esta acción no se puede deshacer.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No,
        )
        if resp == QMessageBox.Yes:
            ok, msg = self.controller.eliminar_registro(registro_id)
            if ok:
                show_toast(self.window(), msg, "success")
                self.refrescar()
            else:
                show_toast(self.window(), msg, "error")

    def _exportar_csv(self):
        registros = self.controller.listar_registros()
        if not registros:
            show_toast(self.window(), "No hay registros para exportar", "warning")
            return
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Exportar a CSV",
            f"bitacora_{datetime.now().strftime('%Y%m%d')}.csv",
            "CSV (*.csv)"
        )
        if ruta:
            ok, msg = self.controller.exportar_csv(ruta, registros)
            show_toast(self.window(), msg, "success" if ok else "error")

    def _exportar_excel(self):
        registros = self.controller.listar_registros()
        if not registros:
            show_toast(self.window(), "No hay registros para exportar", "warning")
            return
        ruta, _ = QFileDialog.getSaveFileName(
            self, "Exportar a Excel",
            f"bitacora_{datetime.now().strftime('%Y%m%d')}.xlsx",
            "Excel (*.xlsx)"
        )
        if ruta:
            ok, msg = self.controller.exportar_excel(ruta, registros)
            show_toast(self.window(), msg, "success" if ok else "error")
