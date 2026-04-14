"""
Página de búsqueda de registros.
Filtros por fecha, grupo/asignatura y tema.
"""

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QSizePolicy,
)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QFont

from ui.theme import COLORS
from ui.widgets import get_icon, show_toast
from ui.pages.lista_page import ListaPage
from controllers.registro_controller import RegistroController


class BusquedaPage(QWidget):
    """Página de búsqueda/filtrado de registros."""

    editar_solicitado = Signal(int)

    def __init__(self, controller: RegistroController, parent=None):
        super().__init__(parent)
        self.controller = controller
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(16)

        # ── Filtros ─────────────────────────────────────────
        filtros_card = QFrame()
        filtros_card.setObjectName("card")
        filtros_layout = QHBoxLayout(filtros_card)
        filtros_layout.setContentsMargins(20, 16, 20, 16)
        filtros_layout.setSpacing(14)

        # Fecha
        fecha_col = QVBoxLayout()
        fecha_col.setSpacing(4)
        lbl_fecha = QLabel("Fecha")
        lbl_fecha.setObjectName("label_field")
        fecha_col.addWidget(lbl_fecha)
        self.filtro_fecha = QLineEdit()
        self.filtro_fecha.setPlaceholderText("dd/MM/yyyy o año")
        self.filtro_fecha.setFixedHeight(36)
        fecha_col.addWidget(self.filtro_fecha)
        filtros_layout.addLayout(fecha_col)

        # Grupo / asignatura
        grupo_col = QVBoxLayout()
        grupo_col.setSpacing(4)
        lbl_grupo = QLabel("Grupo / Asignatura")
        lbl_grupo.setObjectName("label_field")
        grupo_col.addWidget(lbl_grupo)
        self.filtro_grupo = QLineEdit()
        self.filtro_grupo.setPlaceholderText("Ej: 3°B, Matemáticas…")
        self.filtro_grupo.setFixedHeight(36)
        grupo_col.addWidget(self.filtro_grupo)
        filtros_layout.addLayout(grupo_col)

        # Tema
        tema_col = QVBoxLayout()
        tema_col.setSpacing(4)
        lbl_tema = QLabel("Tema")
        lbl_tema.setObjectName("label_field")
        tema_col.addWidget(lbl_tema)
        self.filtro_tema = QLineEdit()
        self.filtro_tema.setPlaceholderText("Palabras clave del tema…")
        self.filtro_tema.setFixedHeight(36)
        tema_col.addWidget(self.filtro_tema)
        filtros_layout.addLayout(tema_col)

        # Botones
        btn_col = QVBoxLayout()
        btn_col.setSpacing(6)
        btn_col.addSpacing(18)  # alinear verticalmente

        btn_buscar = QPushButton("  Buscar")
        btn_buscar.setObjectName("btn_primary")
        btn_buscar.setIcon(get_icon("search", 14))
        btn_buscar.setIconSize(QSize(14, 14))
        btn_buscar.setFixedSize(100, 36)
        btn_buscar.setCursor(Qt.PointingHandCursor)
        btn_buscar.clicked.connect(self._buscar)
        btn_col.addWidget(btn_buscar)

        btn_limpiar = QPushButton("Limpiar")
        btn_limpiar.setFixedSize(100, 32)
        btn_limpiar.setCursor(Qt.PointingHandCursor)
        btn_limpiar.clicked.connect(self._limpiar)
        btn_col.addWidget(btn_limpiar)

        filtros_layout.addLayout(btn_col)
        layout.addWidget(filtros_card)

        # Info de resultados
        self.resultados_lbl = QLabel("Ingresa criterios de búsqueda y presiona Buscar")
        self.resultados_lbl.setStyleSheet(f"color: {COLORS['text_secondary']}; font-size: 13px;")
        layout.addWidget(self.resultados_lbl)

        # Reutilizar el widget de tabla de ListaPage
        self.lista_widget = ListaPage(self.controller)
        # Conectar señal de edición
        self.lista_widget.editar_solicitado.connect(self.editar_solicitado)
        self.lista_widget.nuevo_solicitado.connect(lambda: None)  # no-op aquí
        layout.addWidget(self.lista_widget)

        # Vincular Enter en campos para buscar
        for campo in (self.filtro_fecha, self.filtro_grupo, self.filtro_tema):
            campo.returnPressed.connect(self._buscar)

        # Búsqueda en tiempo real (con 300ms de debounce)
        from PySide6.QtCore import QTimer
        self._debounce = QTimer(self)
        self._debounce.setSingleShot(True)
        self._debounce.setInterval(300)
        self._debounce.timeout.connect(self._buscar)
        for campo in (self.filtro_fecha, self.filtro_grupo, self.filtro_tema):
            campo.textChanged.connect(lambda _: self._debounce.start())

        # Carga inicial
        self._buscar()

    def _buscar(self):
        fecha = self.filtro_fecha.text().strip()
        grupo = self.filtro_grupo.text().strip()
        tema  = self.filtro_tema.text().strip()

        registros = self.controller.listar_registros(
            fecha=fecha, grupo=grupo, tema=tema
        )
        self.lista_widget.refrescar(registros)

        n = len(registros)
        if fecha or grupo or tema:
            self.resultados_lbl.setText(
                f"Se encontraron {n} resultado{'s' if n != 1 else ''}"
            )
        else:
            self.resultados_lbl.setText(f"Mostrando todos los registros ({n})")

    def _limpiar(self):
        self.filtro_fecha.clear()
        self.filtro_grupo.clear()
        self.filtro_tema.clear()
        self._buscar()
